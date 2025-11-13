# Backend Tasks - CompanyCam Content Detection

## Project Structure
```
backend/
├── main.py                 # FastAPI app entry point
├── requirements.txt        # Dependencies
├── .env.example           # Environment template
├── routers/
│   └── analysis.py        # Photo analysis endpoints
├── services/
│   ├── claude_vision.py   # Claude API integration
│   └── report_generator.py # Report generation service
├── models/
│   └── schemas.py         # Pydantic models
└── storage/
    └── feedback_store.py  # Simple feedback persistence
```

## API Endpoints Specification
- POST /api/analyze-photo (multipart/form-data: file)
  → Returns: PhotoAnalysisResponse
- POST /api/feedback (JSON: photo_id, corrections)
  → Returns: FeedbackConfirmation
- POST /api/generate-report (JSON: photo_id, report_type)
  → Returns: GeneratedReport

## Setup
1. Initialize FastAPI project with dependencies:
   - fastapi, anthropic, uvicorn, python-multipart, python-dotenv, pydantic
2. Set up .env file with ANTHROPIC_API_KEY
3. Create project structure as specified above

## Core API Development (routers/analysis.py)
4. Create photo upload endpoint (POST /api/analyze-photo)
   - Accept image file (jpg, png, max 10MB)
   - Return immediately with analysis_id for tracking
5. Implement Claude Vision API service (services/claude_vision.py)
   - Initialize Anthropic client
   - Create prompt template for grid-based detection (3x3 grid)
   - Prompt should request JSON with: damage types, severity, grid coordinates (format: "row,col" like "2,3"), material types/counts
   - Return structured response

## Response Models (models/schemas.py)
6. Define Pydantic models:
   - GridLocation: row (1-3), col (1-3)
   - DetectionResult: damage_type, severity, grid_location, confidence
   - MaterialCount: material_type, quantity, grid_location
   - PhotoAnalysisResponse: photo_id, detections[], materials[], timestamp

## Prompt Engineering (services/claude_vision.py)
7. Design Claude Vision prompt with:
   - System role: "You are an expert at analyzing construction site photos"
   - Instructions for roof damage detection (hail, wind, missing shingles)
   - Instructions for material counting (shingles, plywood)
   - Grid system: "Divide the image into a 3x3 grid. Top-left is 1,1. Bottom-right is 3,3."
   - Required JSON format specification with example

## P2 Features - Feedback & Report Generation
8. Create feedback endpoint (routers/analysis.py POST /api/feedback)
   - Accept corrections: photo_id, detection_corrections[]
   - Store in storage/feedback_store.py (simple JSON file for demo)
9. Implement report generator (services/report_generator.py)
   - Method: generate_insurance_report(analysis_data)
   - Method: generate_delivery_report(analysis_data)
   - Method: generate_estimate_report(analysis_data)
   - Use Claude API (text completion) to generate formatted reports
10. Create report endpoint (POST /api/generate-report)
    - Accept: photo_id, report_type (insurance/delivery/estimate)
    - Return formatted markdown/text report

## Testing & Deployment
11. Add CORS middleware in main.py (allow http://localhost:5173 for Vite)
12. Create simple test script with sample image
13. Run with: uvicorn main:app --reload --port 8000
