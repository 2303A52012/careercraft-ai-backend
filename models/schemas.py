from pydantic import BaseModel
from typing import List, Optional

class Project(BaseModel):
    name: str
    description: str
    tech_stack: List[str]
    github_link: Optional[str] = None
    live_link: Optional[str] = None

class Experience(BaseModel):
    role: str
    company: str
    duration: str
    description: str

class EducationHistory(BaseModel):
    level: str
    institution: str
    board_or_university: Optional[str] = ""
    year: Optional[str] = ""
    score: Optional[str] = ""

class UserProfile(BaseModel):
    name: str
    email: str
    phone: Optional[str] = None
    linkedin: Optional[str] = None
    github: Optional[str] = None
    college: Optional[str] = None
    degree: Optional[str] = None
    graduation_year: Optional[str] = None
    education_history: Optional[List[EducationHistory]] = []
    skills: List[str]
    projects: List[Project]
    experience: List[Experience] = []
    certifications: List[str] = []
    summary: Optional[str] = None