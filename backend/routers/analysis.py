from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse, Response
import os
import uuid
from datetime import datetime
from typing import Dict, Any
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

from models.schemas import (
    PhotoAnalysisResponse,
    FeedbackRequest,
    FeedbackConfirmation,
    ReportRequest,
    GeneratedReport,
    DeliveryDiscrepancyRequest
)
from services.claude_vision import ClaudeVisionService
from services.report_generator import ReportGenerator
from storage.feedback_store import FeedbackStore


router = APIRouter(prefix="/api", tags=["analysis"])

# Initialize services
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
UPLOAD_DIR = os.getenv("UPLOAD_DIR", "./uploads")
FEEDBACK_DIR = os.getenv("FEEDBACK_DIR", "./storage/feedback")

if not ANTHROPIC_API_KEY:
    raise ValueError("ANTHROPIC_API_KEY environment variable is not set")

# Ensure upload directory exists
os.makedirs(UPLOAD_DIR, exist_ok=True)

vision_service = ClaudeVisionService(api_key=ANTHROPIC_API_KEY)
report_service = ReportGenerator(api_key=ANTHROPIC_API_KEY)
feedback_store = FeedbackStore(storage_dir=FEEDBACK_DIR)

# In-memory storage for analysis results (in production, use a database)
analysis_cache: Dict[str, Dict[str, Any]] = {}


@router.post("/analyze-photo", response_model=PhotoAnalysisResponse)
async def analyze_photo(file: UploadFile = File(...)):
    """
    Analyze a construction photo for damage and materials.

    Args:
        file: Image file (JPG or PNG, max 10MB)

    Returns:
        PhotoAnalysisResponse with detections, materials, and metadata
    """
    # Validate file type
    allowed_types = ["image/jpeg", "image/jpg", "image/png"]
    if file.content_type not in allowed_types:
        raise HTTPException(
            status_code=400,
            detail={
                "error": "invalid_file_type",
                "message": "Only JPG and PNG files are supported",
                "supported_types": allowed_types,
                "max_size_mb": 10
            }
        )

    # Read file content
    file_content = await file.read()

    # Validate file size (10MB max)
    max_size = 10 * 1024 * 1024  # 10MB in bytes
    if len(file_content) > max_size:
        raise HTTPException(
            status_code=400,
            detail={
                "error": "file_too_large",
                "message": f"File size exceeds {max_size / 1024 / 1024}MB limit",
                "max_size_mb": 10
            }
        )

    try:
        # Generate photo ID
        photo_id = str(uuid.uuid4())

        # Save uploaded file for later use in report generation
        file_extension = file.filename.split(".")[-1] if file.filename else "jpg"
        file_path = os.path.join(UPLOAD_DIR, f"{photo_id}.{file_extension}")
        with open(file_path, "wb") as f:
            f.write(file_content)

        # Analyze photo with Claude Vision
        analysis_result = vision_service.analyze_photo(file_content, file.content_type)

        # Add metadata
        timestamp = datetime.utcnow().isoformat() + "Z"

        response = {
            "photo_id": photo_id,
            "timestamp": timestamp,
            "image_dimensions": analysis_result["image_dimensions"],
            "detections": analysis_result.get("detections", []),
            "materials": analysis_result.get("materials", []),
            "summary": analysis_result.get("summary", "Analysis completed")
        }

        # Cache the analysis result for report generation
        analysis_cache[photo_id] = response

        return response

    except Exception as e:
        # Handle various errors
        if "invalid" in str(e).lower() or "json" in str(e).lower():
            raise HTTPException(
                status_code=500,
                detail={
                    "error": "analysis_failed",
                    "message": "Failed to parse analysis results from Claude API",
                    "details": str(e)
                }
            )
        elif "api" in str(e).lower():
            raise HTTPException(
                status_code=503,
                detail={
                    "error": "api_error",
                    "message": "Claude API is currently unavailable",
                    "details": str(e)
                }
            )
        else:
            raise HTTPException(
                status_code=500,
                detail={
                    "error": "internal_error",
                    "message": "An unexpected error occurred during analysis",
                    "details": str(e)
                }
            )


@router.post("/feedback", response_model=FeedbackConfirmation)
async def submit_feedback(feedback: FeedbackRequest):
    """
    Submit feedback on photo analysis for model improvement.

    Args:
        feedback: Corrections and additional detections

    Returns:
        FeedbackConfirmation with feedback ID and metadata
    """
    try:
        # Convert Pydantic models to dicts for storage
        corrections = [c.model_dump() for c in feedback.corrections]
        additional_detections = [d.model_dump() for d in feedback.additional_detections]

        # Store feedback
        confirmation = feedback_store.store_feedback(
            photo_id=feedback.photo_id,
            corrections=corrections,
            additional_detections=additional_detections
        )

        return confirmation

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail={
                "error": "feedback_storage_failed",
                "message": "Failed to store feedback",
                "details": str(e)
            }
        )


@router.post("/generate-report", response_model=GeneratedReport)
async def generate_report(request: ReportRequest):
    """
    Generate a formatted report based on photo analysis.

    Args:
        request: Photo ID and report type (insurance, delivery, estimate)

    Returns:
        GeneratedReport with formatted content
    """
    # Get cached analysis data
    if request.photo_id not in analysis_cache:
        raise HTTPException(
            status_code=404,
            detail={
                "error": "photo_not_found",
                "message": f"No analysis found for photo_id: {request.photo_id}",
                "hint": "Make sure to analyze the photo first using /api/analyze-photo"
            }
        )

    try:
        analysis_data = analysis_cache[request.photo_id]

        # Generate report
        report = report_service.generate_report(
            analysis_data=analysis_data,
            report_type=request.report_type.value,
            photo_id=request.photo_id
        )

        return report

    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail={
                "error": "invalid_report_type",
                "message": str(e),
                "valid_types": ["insurance", "delivery", "estimate"]
            }
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail={
                "error": "report_generation_failed",
                "message": "Failed to generate report",
                "details": str(e)
            }
        )


@router.post("/generate-report-pdf")
async def generate_report_pdf(request: ReportRequest):
    """
    Generate a PDF report with the analyzed photo included.

    Args:
        request: Photo ID and report type (insurance, delivery, estimate)

    Returns:
        PDF file as bytes
    """
    # Get cached analysis data
    if request.photo_id not in analysis_cache:
        raise HTTPException(
            status_code=404,
            detail={
                "error": "photo_not_found",
                "message": f"No analysis found for photo_id: {request.photo_id}",
                "hint": "Make sure to analyze the photo first using /api/analyze-photo"
            }
        )

    try:
        analysis_data = analysis_cache[request.photo_id]

        # Find the photo file
        photo_path = None
        for ext in ['jpg', 'jpeg', 'png']:
            potential_path = os.path.join(UPLOAD_DIR, f"{request.photo_id}.{ext}")
            if os.path.exists(potential_path):
                photo_path = potential_path
                break

        if not photo_path:
            raise HTTPException(
                status_code=404,
                detail={
                    "error": "photo_file_not_found",
                    "message": "Photo file not found on server"
                }
            )

        # Only insurance reports support PDF for now
        if request.report_type.value != "insurance":
            raise HTTPException(
                status_code=400,
                detail={
                    "error": "unsupported_report_type",
                    "message": "PDF generation currently only supported for insurance reports",
                    "supported_types": ["insurance"]
                }
            )

        # Generate PDF
        pdf_bytes = report_service.generate_insurance_pdf(
            analysis_data=analysis_data,
            photo_id=request.photo_id,
            photo_path=photo_path
        )

        # Return PDF as downloadable file
        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={
                "Content-Disposition": f"attachment; filename=insurance_report_{request.photo_id}.pdf"
            }
        )

    except HTTPException:
        raise
    except Exception as e:
        import traceback
        print(f"PDF generation error: {e}")
        print(traceback.format_exc())
        raise HTTPException(
            status_code=500,
            detail={
                "error": "pdf_generation_failed",
                "message": "Failed to generate PDF report",
                "details": str(e)
            }
        )


@router.post("/generate-delivery-discrepancy-pdf")
async def generate_delivery_discrepancy_pdf(request: DeliveryDiscrepancyRequest):
    """
    Generate a PDF delivery discrepancy report comparing expected vs actual materials.

    Args:
        request: Photo ID and list of expected materials with quantities

    Returns:
        PDF file as bytes
    """
    # Get cached analysis data
    if request.photo_id not in analysis_cache:
        raise HTTPException(
            status_code=404,
            detail={
                "error": "photo_not_found",
                "message": f"No analysis found for photo_id: {request.photo_id}",
                "hint": "Make sure to analyze the photo first using /api/analyze-photo"
            }
        )

    try:
        analysis_data = analysis_cache[request.photo_id]

        # Find the photo file
        photo_path = None
        for ext in ['jpg', 'jpeg', 'png']:
            potential_path = os.path.join(UPLOAD_DIR, f"{request.photo_id}.{ext}")
            if os.path.exists(potential_path):
                photo_path = potential_path
                break

        if not photo_path:
            raise HTTPException(
                status_code=404,
                detail={
                    "error": "photo_file_not_found",
                    "message": "Photo file not found on server"
                }
            )

        # Convert expected materials to dict format
        expected_materials = {}
        for material in request.expected_materials:
            expected_materials[material.material_type] = {
                'quantity': material.quantity,
                'unit': material.unit
            }

        # Generate PDF
        pdf_bytes = report_service.generate_delivery_discrepancy_pdf(
            analysis_data=analysis_data,
            photo_id=request.photo_id,
            photo_path=photo_path,
            expected_materials=expected_materials
        )

        # Return PDF as downloadable file
        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={
                "Content-Disposition": f"attachment; filename=delivery_discrepancy_{request.photo_id}.pdf"
            }
        )

    except HTTPException:
        raise
    except Exception as e:
        import traceback
        print(f"Delivery discrepancy PDF generation error: {e}")
        print(traceback.format_exc())
        raise HTTPException(
            status_code=500,
            detail={
                "error": "pdf_generation_failed",
                "message": "Failed to generate delivery discrepancy PDF",
                "details": str(e)
            }
        )
