from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routes.profile import router as profile_router
from routes.analyzer import router as analyzer_router
from routes.generator import router as generator_router
from routes.parser import router as parser_router


app = FastAPI(title="CareerCraft AI")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(profile_router)
app.include_router(analyzer_router)
app.include_router(generator_router)
app.include_router(parser_router)

@app.get("/")
def root():
    return {"message": "CareerCraft AI is running 🚀"}