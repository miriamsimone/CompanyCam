# CompanyCam Content Detection - Backend API

AI-powered construction photo analysis API using Claude Vision for damage detection and material counting.

## Features

- **Photo Analysis**: Detect roof damage (hail, wind, missing shingles) and count materials
- **Grid-based Detection**: 3x3 grid system with bounding box coordinates
- **Feedback System**: Store corrections for model retraining
- **Report Generation**: Generate insurance, delivery, and estimate reports
- **Claude Vision Integration**: Powered by Anthropic's Claude 3.5 Sonnet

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
    └── feedback_store.py  # Feedback persistence
```

## Setup

### 1. Install Dependencies

```bash
cd backend
pip install -r requirements.txt
```

### 2. Configure Environment

Copy `.env.example` to `.env` and add your Anthropic API key:

```bash
cp .env.example .env
```

Edit `.env`:
```
ANTHROPIC_API_KEY=your_api_key_here
UPLOAD_DIR=./uploads
FEEDBACK_DIR=./storage/feedback
```

### 3. Run the Server

```bash
# From the backend directory
uvicorn main:app --reload --port 8000
```

Or:

```bash
python main.py
```

The API will be available at `http://localhost:8000`

## API Endpoints

### 1. Analyze Photo
**POST** `/api/analyze-photo`

Upload and analyze a construction photo for damage and materials.

**Request:**
- Content-Type: `multipart/form-data`
- Body: `file` (image/jpeg or image/png, max 10MB)

**Response:**
```json
{
  "photo_id": "uuid",
  "timestamp": "ISO timestamp",
  "image_dimensions": {"width": 1920, "height": 1080},
  "detections": [
    {
      "damage_type": "hail_damage",
      "severity": "moderate",
      "grid_location": {"row": 1, "col": 2},
      "bounding_box": {"x": 33.3, "y": 0, "width": 33.3, "height": 33.3},
      "confidence": 0.87,
      "description": "Multiple impact points..."
    }
  ],
  "materials": [
    {
      "material_type": "asphalt_shingles",
      "quantity": 45,
      "unit": "pieces",
      "grid_location": {"row": 1, "col": 1},
      "bounding_box": {"x": 0, "y": 0, "width": 33.3, "height": 33.3}
    }
  ],
  "summary": "Overall findings summary"
}
```

### 2. Submit Feedback
**POST** `/api/feedback`

Submit corrections to improve analysis accuracy.

**Request:**
```json
{
  "photo_id": "uuid",
  "corrections": [
    {
      "detection_index": 0,
      "corrected_damage_type": "hail_damage",
      "corrected_severity": "severe",
      "notes": "More severe than assessed"
    }
  ],
  "additional_detections": [
    {
      "damage_type": "cracked_shingles",
      "severity": "moderate",
      "grid_location": {"row": 2, "col": 2},
      "notes": "Missed detection"
    }
  ]
}
```

**Response:**
```json
{
  "feedback_id": "fb-uuid",
  "photo_id": "uuid",
  "timestamp": "ISO timestamp",
  "corrections_count": 1,
  "additional_detections_count": 1,
  "status": "stored",
  "message": "Thank you for your feedback..."
}
```

### 3. Generate Report
**POST** `/api/generate-report`

Generate a formatted report based on photo analysis.

**Request:**
```json
{
  "photo_id": "uuid",
  "report_type": "insurance"  // or "delivery" or "estimate"
}
```

**Response:**
```json
{
  "report_id": "rpt-uuid",
  "photo_id": "uuid",
  "report_type": "insurance",
  "generated_at": "ISO timestamp",
  "format": "markdown",
  "content": "# Insurance Claim Report\n\n..."
}
```

## Testing

### Using cURL

**Analyze a photo:**
```bash
curl -X POST http://localhost:8000/api/analyze-photo \
  -F "file=@path/to/roof_photo.jpg"
```

**Submit feedback:**
```bash
curl -X POST http://localhost:8000/api/feedback \
  -H "Content-Type: application/json" \
  -d '{
    "photo_id": "your-photo-id",
    "corrections": [],
    "additional_detections": []
  }'
```

**Generate report:**
```bash
curl -X POST http://localhost:8000/api/generate-report \
  -H "Content-Type: application/json" \
  -d '{
    "photo_id": "your-photo-id",
    "report_type": "insurance"
  }'
```

### Interactive API Documentation

Visit `http://localhost:8000/docs` for Swagger UI documentation where you can test all endpoints interactively.

## Grid System

The API uses a 3x3 grid system for location detection:

```
+-------+-------+-------+
| (1,1) | (1,2) | (1,3) |
+-------+-------+-------+
| (2,1) | (2,2) | (2,3) |
+-------+-------+-------+
| (3,1) | (3,2) | (3,3) |
+-------+-------+-------+
```

Each grid cell is converted to percentage-based bounding boxes for frontend rendering.

## Error Handling

All endpoints return detailed error responses:

```json
{
  "detail": {
    "error": "error_code",
    "message": "Human-readable error message",
    "details": "Additional context"
  }
}
```

Common errors:
- `invalid_file_type`: Unsupported file format
- `file_too_large`: File exceeds 10MB limit
- `photo_not_found`: Analysis not found for given photo_id
- `api_error`: Claude API unavailable
- `analysis_failed`: Failed to parse Claude response

## Development

### Adding New Damage Types

Edit the prompt in `services/claude_vision.py` to include new damage types in the analysis instructions.

### Custom Report Templates

Modify the prompts in `services/report_generator.py` to customize report formats and content.

### Feedback Data Access

Feedback is stored as individual JSON files in `storage/feedback/`. Each file contains:
- Original photo_id
- Corrections with detection indices
- Additional detections
- Timestamps

This structure makes it easy to batch process feedback for model retraining.

## Production Considerations

For production deployment:

1. **Replace in-memory cache** with a database (PostgreSQL, MongoDB)
2. **Add authentication** and rate limiting
3. **Use cloud storage** for uploaded images (S3, GCS)
4. **Implement proper logging** and monitoring
5. **Add retry logic** for Claude API calls
6. **Set up health checks** for orchestration
7. **Enable HTTPS** and proper CORS configuration
8. **Add input validation** and sanitization
9. **Implement request timeouts**
10. **Set up error tracking** (Sentry, etc.)
