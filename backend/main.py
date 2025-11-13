from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import os

from routers import analysis

# Load environment variables
load_dotenv()

# Initialize FastAPI app
app = FastAPI(
    title="CompanyCam Content Detection API",
    description="AI-powered construction photo analysis for damage detection and material counting",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",  # Vite default
        "http://localhost:3000",  # Common React dev server
        "http://127.0.0.1:5173",
        "http://127.0.0.1:3000",
        "https://companycam-demo.web.app",  # Firebase Hosting
        "https://companycam-demo.firebaseapp.com"  # Alternative Firebase domain
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(analysis.router)


@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "name": "CompanyCam Content Detection API",
        "version": "1.0.0",
        "status": "running",
        "endpoints": {
            "analyze_photo": "POST /api/analyze-photo",
            "submit_feedback": "POST /api/feedback",
            "generate_report": "POST /api/generate-report",
            "docs": "/docs"
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    anthropic_key_set = bool(os.getenv("ANTHROPIC_API_KEY"))
    return {
        "status": "healthy",
        "anthropic_api_key_configured": anthropic_key_set
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
