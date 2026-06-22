import json
from fastapi import APIRouter, UploadFile, File, HTTPException
from groq_service import chat
import PyPDF2
import docx
import io

router = APIRouter(prefix="/profile", tags=["Profile"])

def extract_text_from_pdf(file_bytes: bytes) -> str:
    reader = PyPDF2.PdfReader(io.BytesIO(file_bytes))
    text = ""
    for page in reader.pages:
        text += page.extract_text() + "\n"
    return text

def extract_text_from_docx(file_bytes: bytes) -> str:
    doc = docx.Document(io.BytesIO(file_bytes))
    text = ""
    for para in doc.paragraphs:
        text += para.text + "\n"
    return text

@router.post("/parse-resume")
async def parse_resume(file: UploadFile = File(...)):
    file_bytes = await file.read()
    filename = file.filename.lower()

    if filename.endswith(".pdf"):
        text = extract_text_from_pdf(file_bytes)
    elif filename.endswith(".docx"):
        text = extract_text_from_docx(file_bytes)
    else:
        raise HTTPException(status_code=400, detail="Only PDF or DOCX supported")

    if not text.strip():
        raise HTTPException(status_code=400, detail="Could not extract text from file")

    system_prompt = """You are an expert resume parser. Resumes have different formats and section names.

SECTION MAPPING RULES - these sections mean the same thing:
- "Experience", "Work Experience", "Experience & Leadership", "Professional Experience", 
  "Internships", "Leadership", "Positions of Responsibility" → all go into "experience"
- "Education", "Academic Background", "Qualifications" → all go into education fields
- "Skills", "Technical Skills", "Core Competencies", "Key Skills" → all go into "skills"
- "Projects", "Academic Projects", "Personal Projects", "Key Projects" → all go into "projects"
- "Certifications", "Courses", "Licenses", "Achievements & Certifications" → all go into "certifications"

EDUCATION RULES:
- graduation_year = the LATEST degree end year only (B.Tech/B.E end year)
- college = the LATEST/highest degree institution only
- degree = the LATEST/highest degree name only
- If multiple education entries exist (10th, 12th, B.Tech), take only the highest degree for main fields
- Put ALL education entries (10th, inter, diploma, btech) in education_history array

STRICT RULES:
- linkedin: ONLY if full URL contains 'linkedin.com', else empty string
- github: ONLY if full URL contains 'github.com', else empty string
- phone: digits only, no spaces or symbols
- graduation_year: end year only, "2023-2027" → "2027"
- skills: individual keyword list only, no full sentences
- If any field not found in resume, use empty string "" or empty array []

Return ONLY this raw JSON, no markdown, no explanation:
{
  "name": "full name",
  "email": "email",
  "phone": "digits only",
  "linkedin": "linkedin.com URL or empty string",
  "github": "github.com URL or empty string",
  "college": "latest college name",
  "degree": "latest degree",
  "graduation_year": "end year",
  "education_history": [
    {
      "level": "10th/Inter/Diploma/B.Tech",
      "institution": "school or college name",
      "board_or_university": "board name",
      "year": "passing year",
      "score": "percentage or CGPA"
    }
  ],
  "skills": ["skill1", "skill2"],
  "certifications": ["cert1", "cert2"],
  "summary": "2-3 line summary",
  "projects": [
    {
      "name": "project name",
      "description": "one line description",
      "tech_stack": ["tech1", "tech2"],
      "github_link": "",
      "live_link": ""
    }
  ],
  "experience": [
    {
      "role": "role title",
      "company": "company or org name",
      "duration": "date range",
      "description": "one line summary"
    }
  ]
}"""

    user_message = f"Parse this resume and extract all information:\n\n{text[:4000]}"

    response = chat(system_prompt, user_message)

    try:
        clean = response.strip()
        start = clean.find("{")
        end = clean.rfind("}") + 1
        clean = clean[start:end]
        result = json.loads(clean)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Parsing failed: {str(e)}")

    return result