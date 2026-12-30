"""Job matching score for the AI job agent demo.

Sources are pluggable: Gupy/LinkedIn-style listings and remote job boards.
Always respect each site's terms, robots and rate limits; never auto-apply.
"""
from dataclasses import dataclass

PROFILE_SKILLS = {"python","typescript","javascript","react","node","postgresql","fastapi","playwright","docker","sql"}

@dataclass
class Job:
    title: str
    company: str
    url: str
    description: str = ""
    remote: bool = False
    location: str = ""
    hours_per_week: int | None = None

def score_job(job: Job) -> dict:
    text = f"{job.title} {job.description}".lower()
    matched = sorted(s for s in PROFILE_SKILLS if s in text)
    score = len(matched) * 10
    reasons = [f"skill:{s}" for s in matched]
    if job.remote:
        score += 20; reasons.append("remote")
    elif "vitória" in job.location.lower() or "vitoria" in job.location.lower():
        score += 10; reasons.append("hybrid-vitoria")
    else:
        score -= 20; reasons.append("location-mismatch")
    if job.hours_per_week and job.hours_per_week <= 30:
        score += 10; reasons.append("hours-ok")
    return {"score": score, "matched_skills": matched, "reasons": reasons}
