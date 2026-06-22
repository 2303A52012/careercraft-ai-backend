from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from groq_service import chat
import json
import os

router = APIRouter(prefix="/generate", tags=["Generator"])

PROFILE_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), "profile_data.json")

class GenerateRequest(BaseModel):
    job_description: str

def load_profile():
    if os.path.exists(PROFILE_FILE):
        with open(PROFILE_FILE, "r") as f:
            return json.load(f)
    return None

@router.post("/resume")
def generate_resume(request: GenerateRequest):
    profile = load_profile()
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")

    system_prompt = """You are an expert resume writer. Create a tailored, ATS-optimized resume based on the user profile and job description.
Return ONLY a valid JSON object with this structure:
{
  "resume_text": "full resume in markdown format",
  "ats_score": 85,
  "ats_tips": ["tip1", "tip2"],
  "highlighted_skills": ["skills that match JD"]
}"""

    user_message = f"""
Profile:
{json.dumps(profile, indent=2)}

Job Description:
{request.job_description}

Create a tailored resume that highlights relevant skills and projects for this specific JD.
"""

    response = chat(system_prompt, user_message)

    try:
        clean = response.strip().replace("```json", "").replace("```", "").strip()
        result = json.loads(clean)
    except:
        raise HTTPException(status_code=500, detail="AI response parsing failed")

    return result
@router.post("/cover-letter")
def generate_cover_letter(request: GenerateRequest):
    profile = load_profile()
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")

    system_prompt = """You are an expert cover letter writer. Write a compelling, personalized cover letter.
You MUST return ONLY a raw JSON object. No markdown, no backticks, no explanation. Just the JSON.
Exact format:
{"cover_letter": "full cover letter text here", "key_points": ["point1", "point2", "point3"]}"""

    user_message = f"""
Profile:
{json.dumps(profile, indent=2)}

Job Description:
{request.job_description}

Return only raw JSON, nothing else.
"""

    response = chat(system_prompt, user_message)

    try:
        # aggressive cleaning
        clean = response.strip()
        # find first { and last }
        start = clean.find("{")
        end = clean.rfind("}") + 1
        clean = clean[start:end]
        result = json.loads(clean)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Parsing failed: {str(e)} | Raw: {response[:200]}")

    return result