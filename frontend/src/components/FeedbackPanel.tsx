import { useState } from 'react';
import { submitFeedback } from '../services/api';
import type { Detection, Material, FeedbackCorrection } from '../types/api';

interface FeedbackPanelProps {
  photoId: string;
  detections: Detection[];
  materials: Material[];
  onFeedbackSubmitted: (message: string) => void;
  onError: (error: string) => void;
}

interface ItemFeedback {
  isCorrect: boolean | null;
  notes: string;
}

export default function FeedbackPanel({
  photoId,
  detections,
  materials,
  onFeedbackSubmitted,
  onError,
}: FeedbackPanelProps) {
  const [feedback, setFeedback] = useState<Map<string, ItemFeedback>>(new Map());
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [submitted, setSubmitted] = useState(false);

  const handleCorrectToggle = (key: string, isCorrect: boolean) => {
    const newFeedback = new Map(feedback);
    const current = newFeedback.get(key) || { isCorrect: null, notes: '' };
    newFeedback.set(key, { ...current, isCorrect });
    setFeedback(newFeedback);
  };

  const handleNotesChange = (key: string, notes: string) => {
    const newFeedback = new Map(feedback);
    const current = newFeedback.get(key) || { isCorrect: null, notes: '' };
    newFeedback.set(key, { ...current, notes });
    setFeedback(newFeedback);
  };

  const handleSubmit = async () => {
    if (feedback.size === 0) {
      onError('Please provide feedback on at least one item');
      return;
    }

    setIsSubmitting(true);
    try {
      const corrections: FeedbackCorrection[] = [];

      feedback.forEach((fb, key) => {
        // Key format is "detection-0" or "material-0"
        const [type, indexStr] = key.split('-');
        const index = parseInt(indexStr);

        if (type === 'detection') {
          if (fb.isCorrect === false) {
            // Mark as incorrect/false positive
            corrections.push({
              detection_index: index,
              corrected_damage_type: null,
              notes: fb.notes || 'False positive - incorrect detection',
            });
          } else if (fb.notes.trim() !== '') {
            // Has notes/corrections even if marked correct
            corrections.push({
              detection_index: index,
              notes: fb.notes,
            });
          }
        } else if (type === 'material') {
          // For materials, we still submit as feedback but with notes indicating it's a material
          if (fb.isCorrect === false || fb.notes.trim() !== '') {
            const material = materials[index];
            corrections.push({
              detection_index: -1, // Indicate this is material feedback
              notes: `Material feedback - ${material.material_type}: ${fb.isCorrect === false ? 'Incorrect identification' : fb.notes}`,
            });
          }
        }
      });

      const response = await submitFeedback({
        photo_id: photoId,
        corrections,
        additional_detections: [],
      });

      setSubmitted(true);
      onFeedbackSubmitted(response.message);
    } catch (error) {
      onError(error instanceof Error ? error.message : 'Failed to submit feedback');
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleReset = () => {
    setFeedback(new Map());
    setSubmitted(false);
  };

  if (submitted) {
    return (
      <div className="w-full bg-white rounded-lg shadow-md p-3">
        <div className="text-center py-4">
          <div className="inline-flex items-center justify-center w-10 h-10 bg-green-100 rounded-full mb-2">
            <svg
              className="w-5 h-5 text-green-600"
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M5 13l4 4L19 7"
              />
            </svg>
          </div>
          <h3 className="text-sm font-semibold text-gray-800 mb-1">Feedback Submitted</h3>
          <p className="text-xs text-gray-600 mb-3">
            Thank you! This helps improve accuracy.
          </p>
          <button
            onClick={handleReset}
            className="bg-blue-600 hover:bg-blue-700 text-white text-xs font-semibold py-1.5 px-3 rounded transition-colors"
          >
            Submit More
          </button>
        </div>
      </div>
    );
  }

  const hasItems = detections.length > 0 || materials.length > 0;

  return (
    <div className="w-full bg-white rounded-lg shadow-md p-3">
      <h2 className="text-base font-bold mb-1 text-gray-800">Feedback</h2>
      <p className="text-xs text-gray-600 mb-2">
        Mark incorrect items or add notes
      </p>

      {!hasItems ? (
        <div className="text-center py-4 text-gray-500 text-xs">
          <p>No items to review</p>
        </div>
      ) : (
        <>
          <div className="space-y-2 mb-3 max-h-48 overflow-auto">
            {/* Damage detections */}
            {detections.length > 0 && (
              <div className="mb-2">
                <h3 className="text-xs font-semibold text-gray-700 mb-1">Damage Detections</h3>
                {detections.map((detection, index) => {
                  const key = `detection-${index}`;
                  const fb = feedback.get(key);
                  return (
                    <div
                      key={key}
                      className={`p-2 border rounded transition-colors mb-2 ${
                        fb?.isCorrect === false
                          ? 'border-red-300 bg-red-50'
                          : fb?.isCorrect === true
                          ? 'border-green-300 bg-green-50'
                          : 'border-gray-200'
                      }`}
                    >
                      <div className="mb-1.5">
                        <h4 className="text-xs font-semibold text-gray-800 capitalize">
                          {detection.damage_type.replace(/_/g, ' ')}
                        </h4>
                        <p className="text-xs text-gray-600">
                          {detection.severity} ({detection.grid_location.row},{detection.grid_location.col})
                        </p>
                      </div>

                      <div className="flex gap-1.5 mb-1.5">
                        <button
                          onClick={() => handleCorrectToggle(key, true)}
                          className={`flex-1 py-1 px-2 rounded text-xs font-medium transition-colors ${
                            fb?.isCorrect === true
                              ? 'bg-green-600 text-white'
                              : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                          }`}
                        >
                          ✓
                        </button>
                        <button
                          onClick={() => handleCorrectToggle(key, false)}
                          className={`flex-1 py-1 px-2 rounded text-xs font-medium transition-colors ${
                            fb?.isCorrect === false
                              ? 'bg-red-600 text-white'
                              : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                          }`}
                        >
                          ✗
                        </button>
                      </div>

                      <textarea
                        value={fb?.notes || ''}
                        onChange={(e) => handleNotesChange(key, e.target.value)}
                        placeholder="Notes..."
                        className="w-full px-2 py-1 border border-gray-300 rounded focus:outline-none focus:ring-1 focus:ring-blue-500 text-xs"
                        rows={1}
                      />
                    </div>
                  );
                })}
              </div>
            )}

            {/* Material detections */}
            {materials.length > 0 && (
              <div>
                <h3 className="text-xs font-semibold text-gray-700 mb-1">Material Detections</h3>
                {materials.map((material, index) => {
                  const key = `material-${index}`;
                  const fb = feedback.get(key);
                  return (
                    <div
                      key={key}
                      className={`p-2 border rounded transition-colors mb-2 ${
                        fb?.isCorrect === false
                          ? 'border-red-300 bg-red-50'
                          : fb?.isCorrect === true
                          ? 'border-green-300 bg-green-50'
                          : 'border-gray-200'
                      }`}
                    >
                      <div className="mb-1.5">
                        <h4 className="text-xs font-semibold text-gray-800 capitalize">
                          {material.material_type.replace(/_/g, ' ')}
                        </h4>
                        <p className="text-xs text-gray-600">
                          {material.quantity} {material.unit}
                          {material.estimated_volume_cubic_yards && (
                            <> (~{material.estimated_volume_cubic_yards} cubic yards)</>
                          )}
                        </p>
                      </div>

                      <div className="flex gap-1.5 mb-1.5">
                        <button
                          onClick={() => handleCorrectToggle(key, true)}
                          className={`flex-1 py-1 px-2 rounded text-xs font-medium transition-colors ${
                            fb?.isCorrect === true
                              ? 'bg-green-600 text-white'
                              : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                          }`}
                        >
                          ✓
                        </button>
                        <button
                          onClick={() => handleCorrectToggle(key, false)}
                          className={`flex-1 py-1 px-2 rounded text-xs font-medium transition-colors ${
                            fb?.isCorrect === false
                              ? 'bg-red-600 text-white'
                              : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                          }`}
                        >
                          ✗
                        </button>
                      </div>

                      <textarea
                        value={fb?.notes || ''}
                        onChange={(e) => handleNotesChange(key, e.target.value)}
                        placeholder="Notes (e.g., wrong material type, incorrect quantity)..."
                        className="w-full px-2 py-1 border border-gray-300 rounded focus:outline-none focus:ring-1 focus:ring-blue-500 text-xs"
                        rows={1}
                      />
                    </div>
                  );
                })}
              </div>
            )}
          </div>

          <button
            onClick={handleSubmit}
            disabled={isSubmitting || feedback.size === 0}
            className="w-full bg-blue-600 hover:bg-blue-700 disabled:bg-blue-400 text-white text-xs font-semibold py-1.5 px-3 rounded transition-colors flex items-center justify-center gap-1.5"
          >
            {isSubmitting ? (
              <>
                <svg className="animate-spin h-3.5 w-3.5 text-white" fill="none" viewBox="0 0 24 24">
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
                Submitting...
              </>
            ) : (
              'Submit Feedback'
            )}
          </button>
        </>
      )}
    </div>
  );
}
