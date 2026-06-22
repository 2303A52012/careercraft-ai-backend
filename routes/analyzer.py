from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from groq_service import chat
import json
import os

router = APIRouter(prefix="/analyze", tags=["Analyzer"])

PROFILE_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), "profile_data.json")

class JDRequest(BaseModel):
    job_description: str

def load_profile():
    if os.path.exists(PROFILE_FILE):
        with open(PROFILE_FILE, "r") as f:
            return json.load(f)
    return None

@router.post("/jd")
def analyze_jd(request: JDRequest):
    profile = load_profile()
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found. Create profile first.")

    system_prompt = """You are a career advisor AI. Analyze the job description against the user's profile.
Return ONLY a valid JSON object with this exact structure:
{
  "job_title": "extracted job title",
  "company": "extracted company name if present",
  "required_skills": ["skill1", "skill2"],
  "matched_skills": ["skills user already has"],
  "missing_skills": ["skills user doesn't have but JD needs"],
  "match_percentage": 75,
  "skill_gaps": [
    {
      "skill": "skill name",
      "importance": "high/medium/low",
      "learn_resource": "brief suggestion on how to learn"
    }
  ],
  "summary": "2-3 line summary of fit"
}"""

    user_message = f"""
User Profile:
Name: {profile['name']}
Skills: {', '.join(profile['skills'])}
Projects: {', '.join([p['name'] for p in profile['projects']])}
Experience: {', '.join([e['role'] + ' at ' + e['company'] for e in profile['experience']]) if profile['experience'] else 'Fresher'}
Certifications: {', '.join(profile['certifications'])}

Job Description:
{request.job_description}
"""

    response = chat(system_prompt, user_message)

    try:
        clean = response.strip().replace("```json", "").replace("```", "").strip()
        result = json.loads(clean)
    except:
        raise HTTPException(status_code=500, detail="AI response parsing failed")

    return result