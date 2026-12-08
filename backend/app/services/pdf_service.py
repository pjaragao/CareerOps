import html
import re
import requests
from typing import Tuple
from app.core.config import settings

# Adaptive typography presets for resumes: crisp executive layout first, tightening progressively
# only when a dense 2-page resume would otherwise spill onto page 3.
_RESUME_PRESETS: Tuple[Tuple[float, float, str], ...] = (
    (9.4, 1.32, "0.42in 0.48in"),
    (9.0, 1.26, "0.36in 0.44in"),
    (8.6, 1.21, "0.32in 0.40in"),
)


class PDFService:
    @staticmethod
    def _markdown_to_html(md: str) -> str:
        """Convert markdown resume or cover letter into clean semantic HTML with safe escaping."""
        md = re.sub(r'^```(?:markdown)?\n?', '', md or '', flags=re.MULTILINE)
        md = re.sub(r'```$', '', md, flags=re.MULTILINE).strip()

        lines = md.split('\n')
        html_lines = []
        in_list = False

        def inline(text: str) -> str:
            text = html.escape(text, quote=False)
            text = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', text)
            text = re.sub(r'\*(.+?)\*', r'<em>\1</em>', text)
            text = re.sub(r'`([^`]+?)`', r'<code>\1</code>', text)
            text = re.sub(r'\[(.+?)\]\((.+?)\)', r'<a href="\2">\1</a>', text)
            return text

        for line in lines:
            stripped = line.strip()
            if not stripped:
                if in_list:
                    html_lines.append('</ul>')
                    in_list = False
                continue

            if stripped in ['---', '***', '___']:
                if in_list:
                    html_lines.append('</ul>')
                    in_list = False
                html_lines.append('<hr>')
                continue

            if stripped.startswith('# '):
                if in_list:
                    html_lines.append('</ul>')
                    in_list = False
                html_lines.append(f'<h1>{inline(stripped[2:])}</h1>')
            elif stripped.startswith('## '):
                if in_list:
                    html_lines.append('</ul>')
                    in_list = False
                html_lines.append(f'<h2>{inline(stripped[3:])}</h2>')
            elif stripped.startswith('### '):
                if in_list:
                    html_lines.append('</ul>')
                    in_list = False
                html_lines.append(f'<h3>{inline(stripped[4:])}</h3>')
            elif re.match(r'^[-*+] ', stripped):
                if not in_list:
                    html_lines.append('<ul>')
                    in_list = True
                html_lines.append(f'<li>{inline(stripped[2:])}</li>')
            else:
                if in_list:
                    html_lines.append('</ul>')
                    in_list = False
                html_lines.append(f'<p>{inline(stripped)}</p>')

        if in_list:
            html_lines.append('</ul>')
        return '\n'.join(html_lines)

    @staticmethod
    def _build_html(markdown_content: str, filename: str, font_pt: float, line_height: float, page_margin: str) -> str:
        from app.services import cv_format
        html_content = PDFService._markdown_to_html(markdown_content)
        name_match = re.search(r"^#\s+(.+)$", markdown_content or "", re.M)
        who = (name_match.group(1).strip() if name_match else "Paulo José Aragão Jr.").title().replace(" Jr.", " Jr.")
        pt = cv_format.is_portuguese(markdown_content or "")
        low_name = (filename or "").lower()
        is_cover = ("cover" in low_name or "carta" in low_name) or not bool(name_match)
        doc_title = f"{who} - {'Carta de Apresentação' if (pt and is_cover) else 'Cover Letter' if is_cover else 'Currículo' if pt else 'Resume'}"

        if is_cover:
            css = f"""
  @page {{ size: letter; margin: 0.72in 0.78in; }}
  * {{ margin: 0; padding: 0; box-sizing: border-box; }}
  body {{
    font-family: "Liberation Sans", "DejaVu Sans", Arial, sans-serif;
    font-size: 10.2pt;
    line-height: 1.48;
    color: #1f2937;
    margin: 0;
    padding: 0;
  }}
  p {{ margin: 8px 0; text-align: left; orphans: 3; widows: 3; }}
  ul {{ margin: 6px 0 8px 18px; padding: 0; }}
  li {{ margin: 3px 0; break-inside: avoid; }}
  strong {{ font-weight: 700; color: #111827; }}
  a {{ color: #1e40af; text-decoration: underline; }}
"""
        else:
            css = f"""
  @page {{
    size: letter;
    margin: {page_margin};
    @bottom-right {{
      content: counter(page) " / " counter(pages);
      font-family: "Liberation Sans", "DejaVu Sans", Arial, sans-serif;
      font-size: 7.5pt;
      color: #6b7280;
    }}
  }}
  @page :first {{ @bottom-right {{ content: none; }} }}
  * {{ margin: 0; padding: 0; box-sizing: border-box; }}
  body {{
    font-family: "Liberation Sans", "DejaVu Sans", Arial, sans-serif;
    font-size: {font_pt}pt;
    line-height: {line_height};
    color: #1f2937;
    margin: 0;
    padding: 0;
  }}
  h1 {{
    font-size: 17.5pt;
    font-weight: 700;
    text-align: center;
    color: #0f172a;
    letter-spacing: 0.3px;
    margin-bottom: 3px;
  }}
  h1 + p, h1 + p + p {{
    text-align: center;
    font-size: 8.8pt;
    color: #334155;
    margin: 2px 0;
  }}
  h2 {{
    font-size: 10pt;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.65px;
    color: #1e3a5f;
    border-bottom: 1.4px solid #1e3a5f;
    padding-bottom: 2px;
    margin: 9px 0 4px 0;
    break-after: avoid;
    page-break-after: avoid;
  }}
  h3 {{
    font-size: 9.6pt;
    font-weight: 700;
    color: #0f172a;
    margin: 6px 0 2px 0;
    break-after: avoid;
    page-break-after: avoid;
  }}
  p {{ margin: 2.5px 0; text-align: left; orphans: 3; widows: 3; }}
  ul {{ margin: 2px 0 4px 15px; padding: 0; }}
  li {{ margin: 1.6px 0; padding-left: 2px; break-inside: avoid; }}
  hr {{ border: none; border-top: 1px solid #cbd5e1; margin: 5px 0; }}
  strong {{ font-weight: 700; color: #0f172a; }}
  code {{ font-family: "DejaVu Sans Mono", monospace; font-size: 8.5pt; }}
  a {{ color: #1d4ed8; text-decoration: underline; }}
"""

        return f'''<!DOCTYPE html>
<html lang="{'pt-BR' if pt else 'en'}">
<head>
<meta charset="UTF-8">
<title>{html.escape(doc_title)}</title>
<meta name="author" content="{html.escape(who)}">
<style>{css}</style>
</head>
<body>
{html_content}
</body>
</html>'''

    @staticmethod
    def generate_pdf(markdown_content: str, filename: str) -> bytes:
        """Render clean ATS-ready PDF in-process via WeasyPrint with adaptive 2-page auto-fit for resumes.
        Falls back to GOTENBERG_URL only if WeasyPrint is not installed in the environment."""
        low_name = (filename or "").lower()
        is_cover = ("cover" in low_name or "carta" in low_name) or not bool(re.search(r"^#\s+", markdown_content or "", re.M))

        try:
            import weasyprint
        except ImportError:
            # Optional external fallback only when weasyprint isn't installed
            f, lh, margin = _RESUME_PRESETS[0]
            styled_html = PDFService._build_html(markdown_content, filename, f, lh, margin)
            url = f"{settings.GOTENBERG_URL}/forms/chromium/convert/html"
            response = requests.post(url, files={"index.html": ("index.html", styled_html.encode("utf-8"), "text/html")}, timeout=30)
            if response.status_code == 200:
                return response.content
            raise Exception(f"Gotenberg error: {response.status_code}")

        if is_cover:
            styled_html = PDFService._build_html(markdown_content, filename, 10.2, 1.48, "0.72in 0.78in")
            return weasyprint.HTML(string=styled_html).write_pdf()

        # Adaptive 2-page fit: pick the crispest readable preset that stays within 2 pages
        last_doc = None
        for f, lh, margin in _RESUME_PRESETS:
            styled_html = PDFService._build_html(markdown_content, filename, f, lh, margin)
            doc = weasyprint.HTML(string=styled_html).render()
            last_doc = doc
            if len(doc.pages) <= 2:
                return doc.write_pdf()
        return last_doc.write_pdf()
