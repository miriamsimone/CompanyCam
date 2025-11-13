import axios, { AxiosError } from 'axios';
import type {
  AnalysisResponse,
  FeedbackRequest,
  FeedbackResponse,
  ReportRequest,
  ReportResponse,
  ErrorResponse,
  DeliveryDiscrepancyRequest,
} from '../types/api';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Error handling wrapper
const handleApiError = (error: unknown): never => {
  if (axios.isAxiosError(error)) {
    const axiosError = error as AxiosError<ErrorResponse>;
    if (axiosError.response?.data?.detail) {
      const detail = axiosError.response.data.detail;
      throw new Error(detail.message || 'An error occurred');
    }
    throw new Error(axiosError.message || 'Network error occurred');
  }
  throw new Error('An unexpected error occurred');
};

/**
 * Analyze a photo for damage and materials
 * @param file - The image file to analyze (JPG or PNG)
 * @returns Analysis results with detections and materials
 */
export const analyzePhoto = async (file: File): Promise<AnalysisResponse> => {
  try {
    const formData = new FormData();
    formData.append('file', file);

    const response = await apiClient.post<AnalysisResponse>(
      '/api/analyze-photo',
      formData,
      {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      }
    );

    return response.data;
  } catch (error) {
    return handleApiError(error);
  }
};

/**
 * Submit feedback/corrections for photo analysis
 * @param photoId - The ID of the photo being corrected
 * @param corrections - Array of corrections to existing detections
 * @returns Feedback submission confirmation
 */
export const submitFeedback = async (
  request: FeedbackRequest
): Promise<FeedbackResponse> => {
  try {
    const response = await apiClient.post<FeedbackResponse>(
      '/api/feedback',
      request
    );

    return response.data;
  } catch (error) {
    return handleApiError(error);
  }
};

/**
 * Generate a report based on photo analysis
 * @param photoId - The ID of the analyzed photo
 * @param reportType - Type of report: 'insurance', 'delivery', or 'estimate'
 * @returns Generated report with markdown content
 */
export const generateReport = async (
  request: ReportRequest
): Promise<ReportResponse> => {
  try {
    const response = await apiClient.post<ReportResponse>(
      '/api/generate-report',
      request
    );

    return response.data;
  } catch (error) {
    return handleApiError(error);
  }
};

/**
 * Generate and download a PDF report with the analyzed photo
 * @param request - Report request with photo ID and report type
 */
export const downloadPdfReport = async (request: ReportRequest): Promise<void> => {
  try {
    const response = await apiClient.post(
      '/api/generate-report-pdf',
      request,
      {
        responseType: 'blob', // Important for binary data
      }
    );

    // Create blob from response
    const blob = new Blob([response.data], { type: 'application/pdf' });

    // Create download link
    const url = window.URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = `${request.report_type}_report_${request.photo_id}.pdf`;

    // Trigger download
    document.body.appendChild(link);
    link.click();

    // Cleanup
    document.body.removeChild(link);
    window.URL.revokeObjectURL(url);
  } catch (error) {
    return handleApiError(error);
  }
};

/**
 * Generate and download a delivery discrepancy PDF report
 * @param request - Delivery discrepancy request with photo ID and expected materials
 */
export const downloadDeliveryDiscrepancyPdf = async (request: DeliveryDiscrepancyRequest): Promise<void> => {
  try {
    const response = await apiClient.post(
      '/api/generate-delivery-discrepancy-pdf',
      request,
      {
        responseType: 'blob', // Important for binary data
      }
    );

    // Create blob from response
    const blob = new Blob([response.data], { type: 'application/pdf' });

    // Create download link
    const url = window.URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = `delivery_discrepancy_${request.photo_id}.pdf`;

    // Trigger download
    document.body.appendChild(link);
    link.click();

    // Cleanup
    document.body.removeChild(link);
    window.URL.revokeObjectURL(url);
  } catch (error) {
    return handleApiError(error);
  }
};
