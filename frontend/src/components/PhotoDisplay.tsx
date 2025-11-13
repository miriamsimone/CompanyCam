import { useState } from 'react';
import type { Detection, Material } from '../types/api';

interface PhotoDisplayProps {
  imageUrl: string;
  detections: Detection[];
  materials: Material[];
  onCellClick?: (row: number, col: number) => void;
}

export default function PhotoDisplay({
  imageUrl,
  detections,
  materials,
  onCellClick,
}: PhotoDisplayProps) {
  const [hoveredCell, setHoveredCell] = useState<{ row: number; col: number } | null>(null);

  // Create a map for quick lookup of detections and materials by grid location
  const getItemsAtLocation = (row: number, col: number) => {
    const detectionItems = detections.filter(
      (d) => d.grid_location.row === row && d.grid_location.col === col
    );
    const materialItems = materials.filter((m) => {
      // Check if material is at this location (either primary or in multi-cell list)
      if (m.grid_location.row === row && m.grid_location.col === col) {
        return true;
      }
      // Check if this cell is in the grid_locations array (for multi-cell materials)
      if (m.grid_locations) {
        return m.grid_locations.some((loc) => loc.row === row && loc.col === col);
      }
      return false;
    });
    return { detectionItems, materialItems };
  };

  const handleCellClick = (row: number, col: number) => {
    if (onCellClick) {
      onCellClick(row, col);
    }
  };

  // Generate grid cells (2x2)
  const renderGridCells = () => {
    const cells = [];
    for (let row = 1; row <= 2; row++) {
      for (let col = 1; col <= 2; col++) {
        const { detectionItems, materialItems } = getItemsAtLocation(row, col);
        const hasDamage = detectionItems.length > 0;
        const hasMaterial = materialItems.length > 0;
        const isHovered = hoveredCell?.row === row && hoveredCell?.col === col;

        cells.push(
          <div
            key={`${row}-${col}`}
            className={`absolute border border-white/50 cursor-pointer transition-all ${
              isHovered ? 'bg-white/20 z-10' : ''
            }`}
            style={{
              left: `${((col - 1) * 100) / 2}%`,
              top: `${((row - 1) * 100) / 2}%`,
              width: `${100 / 2}%`,
              height: `${100 / 2}%`,
            }}
            onClick={() => handleCellClick(row, col)}
            onMouseEnter={() => setHoveredCell({ row, col })}
            onMouseLeave={() => setHoveredCell(null)}
          >
            {/* Damage overlay (red) */}
            {hasDamage && (
              <div
                className="absolute inset-0 bg-red-500 pointer-events-none"
                style={{
                  opacity: detectionItems.reduce((max, d) => Math.max(max, d.confidence), 0) * 0.4,
                }}
              />
            )}

            {/* Material overlay (blue) */}
            {hasMaterial && (
              <div
                className="absolute inset-0 bg-blue-500 pointer-events-none"
                style={{ opacity: 0.3 }}
              />
            )}
          </div>
        );
      }
    }
    return cells;
  };

  return (
    <div className="h-full flex flex-col bg-white rounded-lg shadow-md overflow-hidden">
      <div className="flex-1 relative min-h-0">
        {/* Photo */}
        <img
          src={imageUrl}
          alt="Analyzed roof"
          className="absolute inset-0 w-full h-full object-contain bg-gray-100"
        />

        {/* Grid overlay */}
        <div className="absolute inset-0">{renderGridCells()}</div>
      </div>
    </div>
  );
}
