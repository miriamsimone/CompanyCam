import type { Detection, Material } from '../types/api';

interface DetectionResultsProps {
  detections: Detection[];
  materials: Material[];
  summary: string;
  onItemClick?: (row: number, col: number) => void;
}

export default function DetectionResults({
  detections,
  materials,
  summary,
  onItemClick,
}: DetectionResultsProps) {
  const handleItemClick = (row: number, col: number) => {
    if (onItemClick) {
      onItemClick(row, col);
    }
  };

  const getSeverityColor = (severity: string) => {
    switch (severity.toLowerCase()) {
      case 'severe':
        return 'text-red-700 bg-red-100';
      case 'moderate':
        return 'text-orange-700 bg-orange-100';
      case 'minor':
        return 'text-yellow-700 bg-yellow-100';
      default:
        return 'text-gray-700 bg-gray-100';
    }
  };

  return (
    <div className="h-full flex flex-col bg-white rounded-lg shadow-md p-3">
      <h2 className="text-base font-bold mb-2 text-gray-800">Results</h2>

      {/* Summary */}
      <div className="mb-3 p-2 bg-blue-50 border border-blue-200 rounded text-xs">
        <h3 className="font-semibold text-blue-900 mb-1">Summary</h3>
        <p className="text-blue-800">{summary}</p>
      </div>

      {/* Scrollable content area */}
      <div className="flex-1 overflow-auto space-y-3">
        {/* Damage Detections */}
        {detections.length > 0 && (
          <div>
            <div className="flex items-center gap-1.5 mb-2">
              <svg className="w-3.5 h-3.5 text-red-600" fill="currentColor" viewBox="0 0 20 20">
                <path
                  fillRule="evenodd"
                  d="M8.257 3.099c.765-1.36 2.722-1.36 3.486 0l5.58 9.92c.75 1.334-.213 2.98-1.742 2.98H4.42c-1.53 0-2.493-1.646-1.743-2.98l5.58-9.92zM11 13a1 1 0 11-2 0 1 1 0 012 0zm-1-8a1 1 0 00-1 1v3a1 1 0 002 0V6a1 1 0 00-1-1z"
                  clipRule="evenodd"
                />
              </svg>
              <h3 className="text-sm font-semibold text-gray-800">Damages</h3>
            </div>

            <div className="space-y-2">
              {detections.map((detection, index) => (
                <div
                  key={index}
                  className="p-2 border border-red-200 rounded hover:bg-red-50 transition-colors cursor-pointer"
                  onClick={() =>
                    handleItemClick(detection.grid_location.row, detection.grid_location.col)
                  }
                >
                  <div className="flex items-start justify-between mb-1">
                    <h4 className="text-xs font-semibold text-gray-800 capitalize">
                      {detection.damage_type.replace(/_/g, ' ')}
                    </h4>
                    <span className="text-xs font-medium text-gray-600">
                      {Math.round(detection.confidence * 100)}%
                    </span>
                  </div>
                  <div className="flex items-center gap-1.5 mb-1">
                    <span
                      className={`text-xs font-medium px-1.5 py-0.5 rounded ${getSeverityColor(
                        detection.severity
                      )}`}
                    >
                      {detection.severity}
                    </span>
                    <span className="text-xs text-gray-500">
                      ({detection.grid_location.row},{detection.grid_location.col})
                    </span>
                  </div>
                  <p className="text-xs text-gray-600">{detection.description}</p>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Materials */}
        {materials.length > 0 && (
          <div>
            <div className="flex items-center gap-1.5 mb-2">
              <svg className="w-3.5 h-3.5 text-blue-600" fill="currentColor" viewBox="0 0 20 20">
                <path d="M3 4a1 1 0 011-1h12a1 1 0 011 1v2a1 1 0 01-1 1H4a1 1 0 01-1-1V4zM3 10a1 1 0 011-1h6a1 1 0 011 1v6a1 1 0 01-1 1H4a1 1 0 01-1-1v-6zM14 9a1 1 0 00-1 1v6a1 1 0 001 1h2a1 1 0 001-1v-6a1 1 0 00-1-1h-2z" />
              </svg>
              <h3 className="text-sm font-semibold text-gray-800">Materials</h3>
            </div>

            <div className="space-y-2">
              {materials.map((material, index) => (
                <div
                  key={index}
                  className="p-2 border border-blue-200 rounded hover:bg-blue-50 transition-colors cursor-pointer"
                  onClick={() =>
                    handleItemClick(material.grid_location.row, material.grid_location.col)
                  }
                >
                  <h4 className="text-xs font-semibold text-gray-800 capitalize mb-1">
                    {material.material_type.replace(/_/g, ' ')}
                  </h4>
                  <div className="flex flex-col gap-1 text-xs text-gray-600">
                    <div className="flex items-center gap-2">
                      <span>
                        {material.quantity} {material.unit}
                      </span>
                      <span className="text-gray-500">
                        {material.grid_locations && material.grid_locations.length > 1 ? (
                          <span title="Spans multiple cells">
                            {material.grid_locations.map((loc, i) => (
                              <span key={i}>
                                ({loc.row},{loc.col}){i < material.grid_locations!.length - 1 ? ', ' : ''}
                              </span>
                            ))}
                          </span>
                        ) : (
                          `(${material.grid_location.row},${material.grid_location.col})`
                        )}
                      </span>
                    </div>
                    {material.estimated_volume_cubic_yards && (
                      <div className="text-blue-700 font-medium">
                        Est. Volume: ~{material.estimated_volume_cubic_yards} cubic yards
                      </div>
                    )}
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Empty state */}
        {detections.length === 0 && materials.length === 0 && (
          <div className="text-center py-6 text-gray-500 text-xs">
            <p>No detections found</p>
          </div>
        )}
      </div>
    </div>
  );
}
