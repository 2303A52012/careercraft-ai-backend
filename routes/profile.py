import json
import os
from fastapi import APIRouter, HTTPException
from models.schemas import UserProfile

router = APIRouter(prefix="/profile", tags=["Profile"])

PROFILE_FILE = "profile_data.json"

def load_profile():
    if os.path.exists(PROFILE_FILE):
        with open(PROFILE_FILE, "r") as f:
            return json.load(f)
    return None

def save_profile(data: dict):
    with open(PROFILE_FILE, "w") as f:
        json.dump(data, f, indent=2)

@router.post("/")
def create_profile(profile: UserProfile):
    save_profile(profile.model_dump())
    return {"message": "Profile saved!", "profile": profile}

@router.get("/")
def get_profile():
    profile = load_profile()
    if not profile:
        raise HTTPException(status_code=404, detail="No profile found")
    return profile

@router.put("/")
def update_profile(profile: UserProfile):
    save_profile(profile.model_dump())
    return {"message": "Profile updated!", "profile": profile}