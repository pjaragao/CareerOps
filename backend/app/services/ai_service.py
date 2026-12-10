import logging
import os
import json
import re
from abc import ABC, abstractmethod
from typing import Optional, List, Dict, Any
from app.core.config import settings

class AIProvider(ABC):
    @abstractmethod
    def generate_text(self, prompt: str, model: Optional[str] = None, temperature: float = 0.7) -> str:
        pass

    @abstractmethod
    def list_models(self) -> List[Dict[str, Any]]:
        pass

class GeminiProvider(AIProvider):
    def __init__(self, api_key: str, default_model: str, fallback_model: str = "gemini-1.5-flash"):
        import google.generativeai as genai
        self.genai = genai
        self.api_key = api_key
        self.default_model = default_model
        self.fallback_model = fallback_model
        self.genai.configure(api_key=self.api_key)

    def list_models(self) -> List[Dict[str, Any]]:
        try:
            models = self.genai.list_models()
            return [{"id": m.name.replace("models/", ""), "name": m.display_name} for m in models if "generateContent" in m.supported_generation_methods]
        except Exception as e:
            return [{"id": self.default_model, "name": f"Default ({self.default_model})"}]

    def generate_text(self, prompt: str, model: Optional[str] = None, temperature: float = 0.7) -> str:
        model_name = model if model else self.default_model
        # Ensure model name has 'models/' prefix if needed by the SDK
        if not model_name.startswith("models/"):
            full_model_name = f"models/{model_name}"
        else:
            full_model_name = model_name
            
        try:
            gen_model = self.genai.GenerativeModel(full_model_name)
            response = gen_model.generate_content(
                prompt,
                generation_config=self.genai.types.GenerationConfig(temperature=temperature),
            )
            return response.text.strip() if response.text else ""
        except Exception as e:
            return f"Error: {str(e)}"

    def generate_json(self, prompt: str, model: Optional[str] = None, temperature: float = 0.7) -> Dict[str, Any]:
        model_name = model if model else self.default_model
        if not model_name.startswith("models/"):
            full_model_name = f"models/{model_name}"
        else:
            full_model_name = model_name
            
        try:
            gen_model = self.genai.GenerativeModel(full_model_name)
            response = gen_model.generate_content(
                prompt,
                generation_config=self.genai.types.GenerationConfig(
                    response_mime_type="application/json",
                    temperature=temperature,
                ),
            )
            text = response.text.strip() if response.text else "{}"
            return json.loads(text)
        except Exception as e:
            error_msg = str(e)
            print(f"DEBUG: JSON generation failed for {model_name}: {error_msg}. Trying stable fallback...")
            
            # If it's a 404 or unsupported, try a known stable model
            if "404" in error_msg or "not supported" in error_msg.lower() or "not found" in error_msg.lower():
                stable_model = self.fallback_model
                try:
                    print(f"DEBUG: Falling back to {stable_model}")
                    gen_model = self.genai.GenerativeModel(f"models/{stable_model}")
                    response = gen_model.generate_content(
                        prompt,
                        generation_config=self.genai.types.GenerationConfig(
                            response_mime_type="application/json",
                            temperature=temperature,
                        ),
                    )
                    text = response.text.strip() if response.text else "{}"
                    return json.loads(text)
                except Exception as e2:
                    error_msg += f" | Fallback {stable_model} failed: {str(e2)}"
            
            try:
                # Last resort: normal text generation and manual extraction
                raw = self.generate_text(prompt, model=model, temperature=temperature)
                json_match = re.search(r'\{.*\}', raw, re.DOTALL)
                if json_match:
                    return json.loads(json_match.group(0))
                return {"error": error_msg, "raw_text": raw}
            except Exception as e3:
                return {"error": f"{error_msg} | Manual extraction failed: {str(e3)}"}

class OpenAICompatibleProvider(AIProvider):
    def __init__(self, api_key: str, base_url: str, default_model: str):
        from openai import OpenAI
        self.client = OpenAI(api_key=api_key, base_url=base_url)
        self.default_model = default_model

    def list_models(self) -> List[Dict[str, Any]]:
        try:
            models = self.client.models.list()
            return [{"id": m.id, "name": m.id} for m in models]
        except:
            return [{"id": self.default_model, "name": self.default_model}]

    def generate_text(self, prompt: str, model: Optional[str] = None, temperature: float = 0.7) -> str:
        model_name = model or self.default_model
        try:
            response = self.client.chat.completions.create(
                model=model_name,
                messages=[{"role": "user", "content": prompt}],
                temperature=temperature,
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            return f"Error: {str(e)}"

    def generate_json(self, prompt: str, model: Optional[str] = None, temperature: float = 0.7) -> Dict[str, Any]:
        model_name = model or self.default_model
        try:
            response = self.client.chat.completions.create(
                model=model_name,
                messages=[{"role": "user", "content": prompt}],
                temperature=temperature,
                response_format={"type": "json_object"},
            )
            return json.loads(response.choices[0].message.content)
        except Exception as e:
            return {"error": str(e)}

class AgyShimProvider(OpenAICompatibleProvider):
    """Antigravity CLI (`agy`) behind the OpenAI-compatible shim (mr-irrelevant/ops/agy_shim.py).

    The shim only knows agy model ids (e.g. `gemini-flash-latest`, `gemini-3.8-flash-low`); model names saved in
    settings for the Gemini API (e.g. `gemini-3.1-pro-preview`) fall back to the default. It has no JSON mode, so
    JSON is pulled out of the text answer.
    """
    _models_cache: Dict[str, Any] = {"ids": None, "at": 0.0}

    def _available(self) -> List[str]:
        import time
        cache = AgyShimProvider._models_cache
        if cache["ids"] is None or time.time() - cache["at"] > 3600:
            try:
                cache["ids"] = [m.id for m in self.client.models.list()]
            except Exception:
                cache["ids"] = []
            cache["at"] = time.time()
        return cache["ids"]

    def _model(self, model: Optional[str]) -> str:
        available = self._available()
        if model and model in available:
            return model
        if not available or self.default_model in available:
            return self.default_model
        return "gemini-flash-latest"

    # When the chosen model fails (quota used up, upstream error), the next one is tried
    FALLBACKS = (
        "gemini-4-hydrogen-low",
        "gemini-4-argon-low",
        "claude-sonnet-5-5-low",
        "gemini-3.8-flash-high",
        "gemini-4-argon-medium",
        "gemini-flash-latest",
    )

    def generate_text(self, prompt: str, model: Optional[str] = None, temperature: float = 0.7) -> str:
        chain = [self._model(model)] + [m for m in self.FALLBACKS if m != self._model(model)]
        text = ""
        for name in chain:
            text = super().generate_text(prompt, model=name, temperature=temperature)
            if not text.startswith("Error:"):
                return text
            logging.getLogger("ai").warning("AGY model %s failed, trying the next one: %s", name, text[:160])
        return text

    def generate_json(self, prompt: str, model: Optional[str] = None, temperature: float = 0.7) -> Dict[str, Any]:
        raw = self.generate_text(prompt + "\n\nReturn ONLY the JSON object, with no text before or after it.",
                                 model=model, temperature=temperature)
        if raw.startswith("Error:"):
            return {"error": raw}
        cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw.strip())
        try:
            return json.loads(cleaned)
        except json.JSONDecodeError:
            match = re.search(r"\{.*\}", cleaned, re.DOTALL)
            if match:
                try:
                    return json.loads(match.group(0))
                except json.JSONDecodeError:
                    pass
        return {"error": "AGY answer was not valid JSON", "raw_text": raw[:500]}

class ClaudeShimProvider(AgyShimProvider):
    """Documents (CV, cover letter, CV review) on Claude Sonnet 5.5 medium through the Claude CLI shim
    (automation/claude_shim/claude_shim.py on the host). If the shim fails, the document waits (no other model writes it)."""
    MODEL = "claude-sonnet-5-5-medium"

    def __init__(self, token: str, base_url: str, agy_provider: "AgyShimProvider", model: Optional[str] = None):
        if model:
            self.MODEL = model
        super().__init__(token, base_url, self.MODEL)
        self.agy = agy_provider

    def _model(self, model: Optional[str]) -> str:
        return self.MODEL

    def generate_text(self, prompt: str, model: Optional[str] = None, temperature: float = 0.7) -> str:
        text = OpenAICompatibleProvider.generate_text(self, prompt, model=self.MODEL, temperature=temperature)
        if not text.startswith("Error:"):
            return text
        auth_expired = bool(re.search(r"oauth|failed to authenticate|not logged in|authentication_error|\b401\b", text, re.I))
        # Fall back to AGY automatically when explicitly requested OR when Claude CLI OAuth expired
        if os.getenv("CLAUDE_SHIM_FALLBACK", "").lower() == "agy" or auth_expired:
            why = "OAuth expired (run 'claude auth login' on host)" if auth_expired else "shim failed"
            logging.getLogger("ai").warning("Claude %s, falling back to AGY: %s", why, text[:160])
            return self.agy.generate_text(prompt, temperature=temperature)
        logging.getLogger("ai").warning("Claude shim failed, the document waits for Sonnet: %s", text[:160])
        return text


class HermesProvider(AgyShimProvider):
    """CareerOps's own text Hermes (careerops-ai, Nous models; linkedin_resume/hermes) through the host shim (claude_shim.py
    forwards model "hermes" to CAREEROPS_AI_URL; it was Lolo's API until 2026-12-09):
    one call, no model chain. Chosen per kind of work in the Automation dashboard (automation_state.ai_engine)."""
    MODEL = "hermes"

    def __init__(self):
        OpenAICompatibleProvider.__init__(self, os.getenv("CLAUDE_SHIM_TOKEN") or os.getenv("AGY_SHIM_TOKEN") or "no-token",
                                          os.getenv("CLAUDE_SHIM_URL", "http://172.26.0.1:8788/v1"), self.MODEL)

    def list_models(self) -> List[Dict[str, Any]]:
        return [{"id": self.MODEL, "name": "Hermes (CareerOps)"}]

    def generate_text(self, prompt: str, model: Optional[str] = None, temperature: float = 0.7) -> str:
        return OpenAICompatibleProvider.generate_text(self, prompt, model=self.MODEL, temperature=temperature)


def _engine(kind: str) -> str:
    try:
        from app.services.automation_service import AutomationService
        return AutomationService.ai_engine().get(kind, "")
    except Exception:
        return ""


class AIService:
    @staticmethod
    def get_document_provider(model_key: Optional[str] = None, model: Optional[str] = None) -> AIProvider:
        """Provider for the skills that write documents: Claude CLI (Sonnet medium) unless CLAUDE_SHIM_URL=off, or Hermes
        when the dashboard says so (documents, or forms for the small form-answer calls that pass a model)."""
        if _engine("forms" if model else "documents") == "hermes":
            return HermesProvider()
        base = AIService.get_provider(model_key, raw=True)
        url = os.getenv("CLAUDE_SHIM_URL", "http://172.26.0.1:8788/v1")   # "off" turns it off
        if not url or url.lower() == "off" or not isinstance(base, AgyShimProvider):
            return base
        return ClaudeShimProvider(os.getenv("CLAUDE_SHIM_TOKEN") or os.getenv("AGY_SHIM_TOKEN", ""), url, base, model=model)

    @staticmethod
    def get_provider(model_key: Optional[str] = None, raw: bool = False) -> AIProvider:
        """The provider for texts and analyses (triage, scores, comments, messages, inbox, e-mails...): Hermes when the
        dashboard says so (the default since 2026-11-17, AGY being out of quota), else the configured one.
        raw=True skips that choice (the document provider's own fallback)."""
        if not raw and _engine("texts") == "hermes":
            return HermesProvider()
        from app.services.settings_service import SettingsService
        # Load dynamic settings
        live_settings = SettingsService.get_settings()
        
        provider_type = os.getenv("AI_PROVIDER", "gemini").lower()
        api_key = live_settings.get("gemini_api_key") or settings.AI_API_KEY
        
        if provider_type == "gemini":
            # Using selectable models from settings based on model_key
            # Priority: 1. Exact model_key, 2. ai_model_chat, 3. hardcoded default
            model = "gemini-1.5-flash"
            if model_key and live_settings.get(model_key):
                model = live_settings.get(model_key)
            elif live_settings.get("ai_model_chat"):
                model = live_settings.get("ai_model_chat")
                
            fallback = live_settings.get("ai_model_fallback") or "gemini-1.5-pro"
            return GeminiProvider(api_key, model, fallback_model=fallback)
        elif provider_type == "agy":
            # model per task (Configurações → Estilo e modelos): posts, style adjust, writing, default
            from app.services.ai_settings_service import AISettingsService
            task = AISettingsService.task_for_model_key(model_key)
            model = AISettingsService.get_models().get(task) or os.getenv("AGY_MODEL", "gemini-flash-latest")
            return AgyShimProvider(
                os.getenv("AGY_SHIM_TOKEN", ""),
                os.getenv("AGY_BASE_URL", "http://172.26.0.1:8787/v1"),
                model,
            )
        elif provider_type in ["nvidia", "alibaba", "ollama", "openai"]:
            base_url = live_settings.get("openai_base_url") or settings.AI_BASE_URL
            api_key = live_settings.get("openai_api_key") or api_key
            
            # Use same logic for default model
            model = "gpt-4o" # or whatever is default for these providers
            if model_key and live_settings.get(model_key):
                model = live_settings.get(model_key)
            
            if not base_url:
                if provider_type == "nvidia": base_url = "https://integrate.api.nvidia.com/v1"
                elif provider_type == "alibaba": base_url = "https://dashscope.aliyuncs.com/compatible-mode/v1"
                elif provider_type == "ollama": base_url = "http://localhost:11434/v1"
                elif provider_type == "openai": base_url = "https://api.openai.com/v1"
            return OpenAICompatibleProvider(api_key, base_url, model)
        else:
            raise ValueError(f"Unsupported AI provider: {provider_type}")

    @staticmethod
    def list_models() -> List[Dict[str, Any]]:
        return AIService.get_provider().list_models()
