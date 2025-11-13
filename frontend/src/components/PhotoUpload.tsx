import { useState, useCallback, useEffect } from 'react';
import { useDropzone } from 'react-dropzone';
import { analyzePhoto } from '../services/api';
import type { AnalysisResponse } from '../types/api';

interface PhotoUploadProps {
  onAnalysisComplete: (data: AnalysisResponse, imageUrl: string) => void;
  onError: (error: string) => void;
}

export default function PhotoUpload({ onAnalysisComplete, onError }: PhotoUploadProps) {
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [preview, setPreview] = useState<string | null>(null);
  const [isAnalyzing, setIsAnalyzing] = useState(false);

  const onDrop = useCallback((acceptedFiles: File[]) => {
    if (acceptedFiles.length > 0) {
      const file = acceptedFiles[0];
      setSelectedFile(file);

      // Create preview URL
      const reader = new FileReader();
      reader.onload = () => {
        setPreview(reader.result as string);
      };
      reader.readAsDataURL(file);
    }
  }, []);

  // Auto-analyze when file is selected
  useEffect(() => {
    const analyzeFile = async () => {
      if (!selectedFile || !preview) return;

      setIsAnalyzing(true);
      try {
        const result = await analyzePhoto(selectedFile);
        onAnalysisComplete(result, preview);
      } catch (error) {
        onError(error instanceof Error ? error.message : 'Failed to analyze photo');
        setSelectedFile(null);
        setPreview(null);
      } finally {
        setIsAnalyzing(false);
      }
    };

    analyzeFile();
  }, [selectedFile, preview, onAnalysisComplete, onError]);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'image/jpeg': ['.jpg', '.jpeg'],
      'image/png': ['.png'],
    },
    multiple: false,
    maxSize: 10 * 1024 * 1024, // 10MB
  });

  return (
    <div className="w-full max-w-md">
      <div className="bg-white rounded-lg shadow-md p-3">
        <h2 className="text-sm font-bold mb-2 text-gray-800">Upload Photo</h2>

        {isAnalyzing ? (
          <div className="border-2 border-dashed border-blue-300 rounded p-4 text-center bg-blue-50">
            <div className="flex flex-col items-center gap-2">
              <svg className="animate-spin h-5 w-5 text-blue-600" fill="none" viewBox="0 0 24 24">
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
              <p className="text-xs text-blue-700 font-medium">Analyzing photo...</p>
            </div>
          </div>
        ) : (
          <div
            {...getRootProps()}
            className={`border-2 border-dashed rounded p-4 text-center cursor-pointer transition-colors
              ${isDragActive
                ? 'border-blue-500 bg-blue-50'
                : 'border-gray-300 hover:border-gray-400 bg-gray-50'
              }`}
          >
            <input {...getInputProps()} />
            <div className="flex flex-col items-center gap-1.5">
              <svg
                className="w-6 h-6 text-gray-400"
                fill="none"
                stroke="currentColor"
                viewBox="0 0 24 24"
              >
                <path
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  strokeWidth={2}
                  d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12"
                />
              </svg>
              {isDragActive ? (
                <p className="text-xs text-blue-600 font-medium">Drop the image here...</p>
              ) : (
                <>
                  <p className="text-xs text-gray-700">
                    Drag & drop a photo here, or click to select
                  </p>
                  <p className="text-xs text-gray-500">
                    JPG or PNG, max 10MB
                  </p>
                </>
              )}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
