from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
from enum import Enum


class GridLocation(BaseModel):
    row: int = Field(..., ge=1, le=2, description="Grid row (1-2)")
    col: int = Field(..., ge=1, le=2, description="Grid column (1-2)")


class BoundingBox(BaseModel):
    x: float = Field(..., description="X coordinate as percentage (0-100)")
    y: float = Field(..., description="Y coordinate as percentage (0-100)")
    width: float = Field(..., description="Width as percentage (0-100)")
    height: float = Field(..., description="Height as percentage (0-100)")


class ImageDimensions(BaseModel):
    width: int
    height: int


class DetectionResult(BaseModel):
    damage_type: str = Field(..., description="Type of damage detected")
    severity: str = Field(..., description="Severity level: minor, moderate, severe")
    grid_location: GridLocation
    bounding_box: BoundingBox
    confidence: float = Field(..., ge=0, le=1, description="Confidence score 0-1")
    description: str = Field(..., description="Detailed description of the damage")


class MaterialCount(BaseModel):
    material_type: str = Field(..., description="Type of material")
    quantity: int = Field(..., ge=0, description="Quantity counted")
    unit: str = Field(..., description="Unit of measurement (pieces, sheets, piles, cubic_yards, etc)")
    estimated_volume_cubic_yards: Optional[float] = Field(None, description="Estimated volume in cubic yards for pile materials")
    grid_location: GridLocation  # Primary/center location for backward compatibility
    grid_locations: Optional[List[GridLocation]] = Field(None, description="All grid cells covered by this material (for materials spanning multiple cells)")
    bounding_box: BoundingBox  # Bounding box of primary location


class PhotoAnalysisResponse(BaseModel):
    photo_id: str
    timestamp: str
    image_dimensions: ImageDimensions
    detections: List[DetectionResult]
    materials: List[MaterialCount]
    summary: str


class DetectionCorrection(BaseModel):
    detection_index: int
    corrected_damage_type: Optional[str] = None
    corrected_severity: Optional[str] = None
    notes: str


class AdditionalDetection(BaseModel):
    damage_type: str
    severity: str
    grid_location: GridLocation
    notes: str


class FeedbackRequest(BaseModel):
    photo_id: str
    corrections: List[DetectionCorrection] = []
    additional_detections: List[AdditionalDetection] = []


class FeedbackConfirmation(BaseModel):
    feedback_id: str
    photo_id: str
    timestamp: str
    corrections_count: int
    additional_detections_count: int
    status: str
    message: str


class ReportType(str, Enum):
    insurance = "insurance"
    delivery = "delivery"
    estimate = "estimate"


class ReportRequest(BaseModel):
    photo_id: str
    report_type: ReportType


class GeneratedReport(BaseModel):
    report_id: str
    photo_id: str
    report_type: str
    generated_at: str
    format: str
    content: str


class ExpectedMaterial(BaseModel):
    material_type: str = Field(..., description="Type of material (e.g., gravel, shingles, lumber)")
    quantity: float = Field(..., ge=0, description="Expected quantity (can be decimal for cubic yards)")
    unit: str = Field(..., description="Unit of measurement")


class DeliveryDiscrepancyRequest(BaseModel):
    photo_id: str
    expected_materials: List[ExpectedMaterial]
