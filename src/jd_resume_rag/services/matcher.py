class Matcher:
    def match(self, *, jd_data: dict, resume_data: dict) -> dict:
        requirements = jd_data.get("requirements", [])
        resume_skills = set(resume_data.get("skills", []))
        matches = [item for item in requirements if item in resume_skills]
        gaps = [item for item in requirements if item not in resume_skills]

        if not gaps:
            level = "high"
            reason = "Strong overlap found."
        elif matches:
            level = "medium"
            reason = "Some overlap found."
        else:
            level = "low"
            reason = "Core requirements are mostly missing."

        return {
            "summary": {
                "level": level,
                "reason": reason,
            },
            "job_requirements": requirements,
            "resume_evidence": resume_data.get("evidence", []),
            "matches": matches,
            "gaps": gaps,
            "risks": ["Resume wording is generic"] if gaps else [],
            "rewrite_suggestions": [f"Add stronger evidence for {gap}" for gap in gaps] or ["Keep current project framing"],
            "interview_questions": [f"How would you demonstrate {item} in a project?" for item in requirements[:3]],
        }
