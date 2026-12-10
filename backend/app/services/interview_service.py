from typing import List, Optional, Dict, Any
import json
from app.db.session import get_db_connection, get_db_cursor
from app.services.skill_service import SkillService

class InterviewService:
    @staticmethod
    def get_stories() -> List[dict]:
        conn = get_db_connection()
        try:
            with get_db_cursor(conn) as cur:
                cur.execute("SELECT * FROM public.interview_stories ORDER BY updated_at DESC")
                return [dict(row) for row in cur.fetchall()]
        finally:
            conn.close()

    @staticmethod
    def save_story(title: str, situation: str, task: str, action: str, result: str, tags: List[str] = None) -> bool:
        conn = get_db_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("""
                    INSERT INTO public.interview_stories (title, situation, task, action, result, tags, updated_at)
                    VALUES (%s, %s, %s, %s, %s, %s, NOW())
                """, (title, situation, task, action, result, tags or []))
            conn.commit()
            return True
        except Exception:
            return False
        finally:
            conn.close()

    @staticmethod
    async def generate_star_case(experience_description: str) -> Dict[str, str]:
        """Uses AI to generate a STAR case from a raw experience description."""
        result = await SkillService.run_skill(
            "interview/stories.md",
            {
                "count": 1,
                "profile_summary": experience_description,
                "job_title": "N/A"
            }
        )
        # Extract the single story from the list
        stories = result if isinstance(result, list) else result.get("stories", [])
        return stories[0] if stories else {}

    @staticmethod
    async def generate_interview_stories(job_id: int) -> List[int]:
        """
        Generate STAR+R interview stories based on job description and candidate profile.
        """
        from app.services.job_service import JobService
        from app.services.profile_service import ProfileService

        job = JobService.get_job_by_id(job_id)
        if not job: return []
        
        from app.api.actions import get_job_lang
        lang_name = get_job_lang(job)
        profile = ProfileService.get_profile()
        
        # Flatten profile in the job's language
        p = ProfileService._get_flattened_profile(profile, "pt" if lang_name == "Portuguese" else "en")
        profile_summary = f"Summary: {p.get('about','')}\nExperience: {json.dumps(p.get('experience',[]))}\nSkills: {', '.join(p.get('skills',[]))}"

        try:
            result = await SkillService.run_skill(
                "interview/stories.md",
                {
                    "count": 5,
                    "lang_name": lang_name,
                    "job_title": job.get('job_title', 'Unknown'),
                    "job_description": (job.get('description') or '')[:6000],
                    "profile_summary": profile_summary
                }
            )
            stories = result if isinstance(result, list) else result.get("stories", [])

            created_ids = []
            conn = get_db_connection()
            try:
                with conn.cursor() as cur:
                    for story in stories:
                        cur.execute("""
                            INSERT INTO public.interview_stories (title, situation, task, action, result, reflection, tags, archetypes, updated_at)
                            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, NOW())
                            RETURNING id
                        """, (
                            story.get("title", ""),
                            story.get("situation", ""),
                            story.get("task", ""),
                            story.get("action", ""),
                            story.get("result", ""),
                            story.get("reflection", "") or story.get("relevance", ""),
                            story.get("tags", []),
                            story.get("archetypes", [])
                        ))
                        row = cur.fetchone()
                        if row:
                            created_ids.append(row[0])
                conn.commit()
            finally:
                conn.close()

            return created_ids

        except Exception as e:
            print(f"Error generating interview stories: {e}")
            return []

    @staticmethod
    def delete_story(story_id: int) -> bool:
        conn = get_db_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("DELETE FROM public.interview_stories WHERE id = %s", (story_id,))
            conn.commit()
            return True
        except Exception:
            return False
        finally:
            conn.close()

    @staticmethod
    async def generate_questions(job_id: Optional[int] = None, job_title: str = "", job_description: str = "", count: int = 8, round_type: str = "general") -> List[dict]:
        """Generate enterprise-scale interview questions calibrated to a job, domain, and interview round."""
        from app.api.actions import get_job_lang
        from app.services.job_service import JobService
        from app.services.profile_service import ProfileService
        job = JobService.get_job_by_id(job_id) if job_id else None
        lang_name = get_job_lang(job) if job else "English"
        title = (job.get("job_title") if job else "") or job_title or "Senior AI Systems & Platform Engineer"
        desc = (job.get("description") if job else "") or job_description or title
        profile = ProfileService.get_profile()
        p = ProfileService._get_flattened_profile(profile, "pt" if lang_name == "Portuguese" else "en")
        profile_summary = f"Summary: {p.get('about','')}\nExperience: {json.dumps(p.get('experience',[]))}\nSkills: {', '.join(p.get('skills',[]))}"
        result = await SkillService.run_skill(
            "interview/questions.md",
            {
                "count": max(3, min(int(count or 8), 15)),
                "lang_name": lang_name,
                "job_title": title,
                "job_description": desc[:6000],
                "profile_summary": profile_summary,
                "round_type": (round_type or "general").strip() or "general",
            },
        )
        return result.get("questions", []) if isinstance(result, dict) else []

    @staticmethod
    async def evaluate_answer(question: str, answer: str, job_title: str = "", round_type: str = "general") -> Dict[str, Any]:
        """Score a practice answer against senior enterprise engineering, top-down precision, and leadership criteria."""
        result = await SkillService.run_skill(
            "interview/evaluate_answer.md",
            {
                "question": question,
                "answer": answer,
                "job_title": job_title,
                "round_type": (round_type or "general").strip() or "general",
            },
        )
        return result if isinstance(result, dict) else {}

    @staticmethod
    async def simulate_interaction(job_id: int, answer: str, history: List[dict], round_type: str = "general") -> Dict[str, Any]:
        """Interactive interview simulation."""
        from app.api.actions import get_job_lang
        from app.services.job_service import JobService
        from app.services.profile_service import ProfileService
        
        job = JobService.get_job_by_id(job_id)
        lang_name = get_job_lang(job) if job else "English"
        profile = ProfileService.get_profile()
        p = ProfileService._get_flattened_profile(profile, "pt" if lang_name == "Portuguese" else "en")
        profile_summary = f"Summary: {p.get('about','')}\nExperience: {json.dumps(p.get('experience',[]))}\nSkills: {', '.join(p.get('skills',[]))}"
        
        return await SkillService.run_skill(
            "interview/simulate.md",
            {
                "lang_name": lang_name,
                "job_title": job['job_title'],
                "company": job['company'],
                "job_description": (job.get('description') or '')[:4000],
                "profile_summary": profile_summary,
                "history": history,
                "answer": answer,
                "round_type": (round_type or "general").strip() or "general",
            }
        )
