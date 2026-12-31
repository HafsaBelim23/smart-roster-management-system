from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routes.validation import router as validation_router
from app.routes.generation import router as generation_router
from app.routes.roster import router as roster_router

app = FastAPI(
    title = "Smart Roster Management System",
    description = "An intelligent workforce roster management application",
    version="1.0.0"
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "https://smart-roster-system-ecru.vercel.app",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(validation_router)
app.include_router(generation_router)
app.include_router(roster_router)

@app.get("/")
def home():
    return {
         "message": "Smart Roster Management System API is running!",
         "status": "success"
    }

@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }