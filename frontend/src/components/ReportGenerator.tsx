import { useState, useEffect } from 'react';
import { downloadPdfReport, downloadDeliveryDiscrepancyPdf } from '../services/api';
import type { Material, ExpectedMaterial } from '../types/api';

interface ReportGeneratorProps {
  photoId: string;
  materials: Material[];
  hasDetections: boolean;
  onError: (error: string) => void;
}

export default function ReportGenerator({
  photoId,
  materials,
  hasDetections,
  onError
}: ReportGeneratorProps) {
  const [isDownloading, setIsDownloading] = useState(false);
  const [expectedMaterials, setExpectedMaterials] = useState<ExpectedMaterial[]>([]);

  // Determine if this is a roof damage photo (has detections) or delivery photo (has materials)
  const isRoofDamage = hasDetections;
  const isDelivery = !hasDetections && materials.length > 0;

  const handleDownloadInsurance = async () => {
    setIsDownloading(true);
    try {
      await downloadPdfReport({
        photo_id: photoId,
        report_type: 'insurance',
      });
    } catch (error) {
      onError(error instanceof Error ? error.message : 'Failed to download insurance report');
    } finally {
      setIsDownloading(false);
    }
  };

  // Initialize expected materials when materials change
  useEffect(() => {
    if (isDelivery) {
      const initial: ExpectedMaterial[] = [];

      // Group materials by type
      const materialMap = new Map<string, { quantity: number; unit: string }>();
      materials.forEach(mat => {
        // For gravel, use cubic yards if available
        let quantity: number;
        let unit: string;

        if (mat.material_type.toLowerCase().includes('gravel') && mat.estimated_volume_cubic_yards) {
          quantity = mat.estimated_volume_cubic_yards;
          unit = 'cubic yards';
        } else {
          quantity = mat.quantity;
          unit = mat.unit;
        }

        const existing = materialMap.get(mat.material_type);
        if (existing) {
          materialMap.set(mat.material_type, {
            quantity: existing.quantity + quantity,
            unit: unit
          });
        } else {
          materialMap.set(mat.material_type, {
            quantity: quantity,
            unit: unit
          });
        }
      });

      // Convert to array
      materialMap.forEach((value, key) => {
        initial.push({
          material_type: key,
          quantity: value.quantity,
          unit: value.unit
        });
      });

      setExpectedMaterials(initial);
    }
  }, [isDelivery, materials]);

  const handleUpdateExpectedQuantity = (index: number, value: string) => {
    const updated = [...expectedMaterials];
    updated[index].quantity = parseFloat(value) || 0;
    setExpectedMaterials(updated);
  };

  const handleDownloadDiscrepancy = async () => {
    setIsDownloading(true);
    try {
      await downloadDeliveryDiscrepancyPdf({
        photo_id: photoId,
        expected_materials: expectedMaterials
      });
    } catch (error) {
      onError(error instanceof Error ? error.message : 'Failed to download discrepancy report');
    } finally {
      setIsDownloading(false);
    }
  };

  if (!isRoofDamage && !isDelivery) {
    return null; // Don't show report generator if no detections or materials
  }

  return (
    <div className="w-full bg-white rounded-lg shadow-md p-3">
      <h2 className="text-base font-bold mb-1 text-gray-800">Generate Report</h2>

      {isRoofDamage && (
        <>
          <p className="text-xs text-gray-600 mb-3">
            Download insurance claim report with damage assessment
          </p>
          <button
            onClick={handleDownloadInsurance}
            disabled={isDownloading}
            className="w-full bg-red-600 hover:bg-red-700 disabled:bg-red-400 text-white text-sm font-semibold py-2 px-4 rounded transition-colors flex items-center justify-center gap-2"
          >
            {isDownloading ? (
              <>
                <svg className="animate-spin h-4 w-4" fill="none" viewBox="0 0 24 24">
                  <circle
                    className="opacity-25"
                    cx="12"
                    cy="12"
                    r="10"
                    stroke="currentColor"
                    strokeWidth="4"
                  />
                  <path
                    className="opacity-75"
                    fill="currentColor"
                    d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
                  />
                </svg>
                Downloading...
              </>
            ) : (
              <>
                <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeWidth={2}
                    d="M7 21h10a2 2 0 002-2V9.414a1 1 0 00-.293-.707l-5.414-5.414A1 1 0 0012.586 3H7a2 2 0 00-2 2v14a2 2 0 002 2z"
                  />
                </svg>
                Download Insurance Report
              </>
            )}
          </button>
        </>
      )}

      {isDelivery && (
        <div>
          <p className="text-xs text-gray-600 mb-2">
            Enter expected quantities for each material:
          </p>

          <div className="space-y-2 mb-3 max-h-48 overflow-y-auto">
            {expectedMaterials.map((material, index) => (
              <div key={index} className="flex items-center gap-2 p-2 bg-gray-50 rounded border border-gray-200">
                <div className="flex-1">
                  <div className="text-xs font-semibold text-gray-800 capitalize">
                    {material.material_type.replace(/_/g, ' ')}
                  </div>
                  <div className="text-xs text-gray-500">{material.unit}</div>
                </div>
                <div className="flex items-center gap-1">
                  <label className="text-xs text-gray-600">Expected:</label>
                  <input
                    type="text"
                    value={material.quantity}
                    onChange={(e) => handleUpdateExpectedQuantity(index, e.target.value)}
                    className="w-20 px-2 py-1 text-xs border border-gray-300 rounded focus:outline-none focus:ring-2 focus:ring-blue-500"
                  />
                </div>
              </div>
            ))}
          </div>

          <button
            onClick={handleDownloadDiscrepancy}
            disabled={isDownloading}
            className="w-full bg-blue-600 hover:bg-blue-700 disabled:bg-blue-400 text-white text-sm font-semibold py-2 px-3 rounded transition-colors flex items-center justify-center gap-2"
          >
            {isDownloading ? (
              <>
                <svg className="animate-spin h-4 w-4" fill="none" viewBox="0 0 24 24">
                  <circle
                    className="opacity-25"
                    cx="12"
                    cy="12"
                    r="10"
                    stroke="currentColor"
                    strokeWidth="4"
                  />
                  <path
                    className="opacity-75"
                    fill="currentColor"
                    d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 714 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
                  />
                </svg>
                Downloading...
              </>
            ) : (
              <>
                <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeWidth={2}
                    d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2"
                  />
                </svg>
                Download Discrepancy Report
              </>
            )}
          </button>
        </div>
      )}
    </div>
  );
}
