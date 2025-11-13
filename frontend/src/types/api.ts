// Grid location in 2x2 grid (rows and cols are 1-indexed: 1-2)
export interface GridLocation {
  row: number;
  col: number;
}

// Bounding box in percentage coordinates
export interface BoundingBox {
  x: number;
  y: number;
  width: number;
  height: number;
}

// Damage detection result
export interface Detection {
  damage_type: string;
  severity: string;
  grid_location: GridLocation;
  bounding_box: BoundingBox;
  confidence: number;
  description: string;
}

// Material detection result
export interface Material {
  material_type: string;
  quantity: number;
  unit: string;
  estimated_volume_cubic_yards?: number | null;
  grid_location: GridLocation;  // Primary location
  grid_locations?: GridLocation[] | null;  // All cells covered (for multi-cell materials)
  bounding_box: BoundingBox;
}

// Image dimensions
export interface ImageDimensions {
  width: number;
  height: number;
}

// Main analysis response
export interface AnalysisResponse {
  photo_id: string;
  timestamp: string;
  image_dimensions: ImageDimensions;
  detections: Detection[];
  materials: Material[];
  summary: string;
}

// Feedback correction for a detection
export interface FeedbackCorrection {
  detection_index: number;
  corrected_damage_type?: string | null;
  corrected_severity?: string;
  notes?: string;
}

// Additional detection submitted as feedback
export interface AdditionalDetection {
  damage_type: string;
  severity: string;
  grid_location: GridLocation;
  notes?: string;
}

// Feedback request
export interface FeedbackRequest {
  photo_id: string;
  corrections: FeedbackCorrection[];
  additional_detections: AdditionalDetection[];
}

// Feedback response
export interface FeedbackResponse {
  feedback_id: string;
  photo_id: string;
  timestamp: string;
  corrections_count: number;
  additional_detections_count: number;
  status: string;
  message: string;
}

// Report types
export type ReportType = 'insurance' | 'delivery' | 'estimate';

// Report generation request
export interface ReportRequest {
  photo_id: string;
  report_type: ReportType;
}

// Report response
export interface ReportResponse {
  report_id: string;
  photo_id: string;
  report_type: ReportType;
  generated_at: string;
  format: string;
  content: string;
}

// Expected material for delivery discrepancy
export interface ExpectedMaterial {
  material_type: string;
  quantity: number;
  unit: string;
}

// Delivery discrepancy request
export interface DeliveryDiscrepancyRequest {
  photo_id: string;
  expected_materials: ExpectedMaterial[];
}

// Error response
export interface ErrorDetail {
  error: string;
  message: string;
  supported_types?: string[];
  max_size_mb?: number;
}

export interface ErrorResponse {
  detail: ErrorDetail;
}
