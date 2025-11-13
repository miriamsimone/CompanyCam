import { useState } from 'react';
import PhotoUpload from './components/PhotoUpload';
import PhotoDisplay from './components/PhotoDisplay';
import DetectionResults from './components/DetectionResults';
import FeedbackPanel from './components/FeedbackPanel';
import ReportGenerator from './components/ReportGenerator';
import type { AnalysisResponse } from './types/api';

function App() {
  const [analysisData, setAnalysisData] = useState<AnalysisResponse | null>(null);
  const [imageUrl, setImageUrl] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [successMessage, setSuccessMessage] = useState<string | null>(null);

  const handleAnalysisComplete = (data: AnalysisResponse, imgUrl: string) => {
    setAnalysisData(data);
    setImageUrl(imgUrl);
    setError(null);
    setSuccessMessage(null);
  };

  const handleError = (errorMessage: string) => {
    setError(errorMessage);
    setTimeout(() => setError(null), 5000);
  };

  const handleFeedbackSubmitted = (message: string) => {
    setSuccessMessage(message);
    setTimeout(() => setSuccessMessage(null), 5000);
  };

  const handleCellClick = (_row: number, _col: number) => {
    // Scroll to detection results when a cell is clicked
    const resultsElement = document.getElementById('detection-results');
    if (resultsElement) {
      resultsElement.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
    }
  };

  const handleReset = () => {
    setAnalysisData(null);
    setImageUrl(null);
    setError(null);
    setSuccessMessage(null);
  };

  return (
    <div className="flex flex-col h-screen bg-gray-100">
      {/* Header */}
      <header className="bg-white shadow-sm flex-shrink-0">
        <div className="max-w-7xl mx-auto px-4 py-3 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-xl font-bold text-gray-900">CompanyCam Content Detection</h1>
              <p className="text-xs text-gray-600">AI-powered photo analysis</p>
            </div>
            {analysisData && (
              <button
                onClick={handleReset}
                className="bg-gray-600 hover:bg-gray-700 text-white text-sm font-semibold py-1.5 px-3 rounded transition-colors"
              >
                New Photo
              </button>
            )}
          </div>
        </div>
      </header>

      {/* Notifications */}
      {error && (
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 mt-2 w-full flex-shrink-0">
          <div className="bg-red-100 border border-red-400 text-red-700 px-3 py-2 rounded text-sm flex items-start gap-2">
            <svg className="w-4 h-4 mt-0.5 flex-shrink-0" fill="currentColor" viewBox="0 0 20 20">
              <path
                fillRule="evenodd"
                d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z"
                clipRule="evenodd"
              />
            </svg>
            <span className="flex-1">{error}</span>
          </div>
        </div>
      )}

      {successMessage && (
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 mt-2 w-full flex-shrink-0">
          <div className="bg-green-100 border border-green-400 text-green-700 px-3 py-2 rounded text-sm flex items-start gap-2">
            <svg className="w-4 h-4 mt-0.5 flex-shrink-0" fill="currentColor" viewBox="0 0 20 20">
              <path
                fillRule="evenodd"
                d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z"
                clipRule="evenodd"
              />
            </svg>
            <span className="flex-1">{successMessage}</span>
          </div>
        </div>
      )}

      {/* Main Content */}
      <main className="flex-1 overflow-auto">
        <div className="max-w-7xl mx-auto px-4 py-6 sm:px-6 lg:px-8">
          {!analysisData ? (
            <div className="flex items-start justify-center pt-12">
              <PhotoUpload onAnalysisComplete={handleAnalysisComplete} onError={handleError} />
            </div>
          ) : (
            <div className="flex flex-col gap-3" style={{ height: 'calc(100vh - 120px)' }}>
              {/* Photo Display and Results Grid */}
              <div className="grid grid-cols-1 lg:grid-cols-3 gap-3" style={{ height: '60vh' }}>
                {/* Photo with grid overlay - takes 2 columns */}
                <div className="lg:col-span-2 min-h-0">
                  <PhotoDisplay
                    imageUrl={imageUrl!}
                    detections={analysisData.detections}
                    materials={analysisData.materials}
                    onCellClick={handleCellClick}
                  />
                </div>

                {/* Detection Results - takes 1 column */}
                <div id="detection-results" className="min-h-0 overflow-auto">
                  <DetectionResults
                    detections={analysisData.detections}
                    materials={analysisData.materials}
                    summary={analysisData.summary}
                    onItemClick={handleCellClick}
                  />
                </div>
              </div>

              {/* Feedback and Report Generation Grid */}
              <div className="grid grid-cols-1 lg:grid-cols-2 gap-3">
                {/* Feedback Panel */}
                <FeedbackPanel
                  photoId={analysisData.photo_id}
                  detections={analysisData.detections}
                  materials={analysisData.materials}
                  onFeedbackSubmitted={handleFeedbackSubmitted}
                  onError={handleError}
                />

                {/* Report Generator */}
                <ReportGenerator
                  photoId={analysisData.photo_id}
                  materials={analysisData.materials}
                  hasDetections={analysisData.detections.length > 0}
                  onError={handleError}
                />
              </div>
            </div>
          )}
        </div>
      </main>
    </div>
  );
}

export default App;
