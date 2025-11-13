# CompanyCam Content Detection

An AI-powered photo analysis application for construction and roofing photos. Automatically detects damage, identifies materials, and generates professional reports.

## Overview

This application uses computer vision AI to analyze construction photos and provide:
- **Damage Detection**: Identifies various types of roof damage (hail, wind, missing shingles, etc.)
- **Material Identification**: Recognizes construction materials and estimates quantities
- **Volume Estimation**: Calculates material volumes (e.g., gravel in cubic yards)
- **Report Generation**: Creates professional PDF reports for insurance claims or delivery verification
- **Feedback System**: Allows users to correct AI predictions to improve accuracy

## Project Structure

```
companycam/
├── frontend/                   # React + TypeScript frontend application
│   ├── src/
│   │   ├── components/        # UI components
│   │   ├── services/          # API client
│   │   ├── types/             # TypeScript type definitions
│   │   └── App.tsx            # Main application
│   ├── .env.production        # Production environment variables
│   └── package.json
├── backend/                    # FastAPI Python backend application
│   ├── routers/               # API route handlers
│   │   └── analysis.py        # Photo analysis endpoints
│   ├── services/              # Core business logic
│   │   ├── claude_vision.py   # Claude AI vision analysis
│   │   └── report_generator.py # PDF report generation
│   ├── models/                # Data models and schemas
│   │   └── schemas.py         # Pydantic models
│   ├── storage/               # Data persistence
│   │   └── feedback_store.py  # Feedback storage
│   ├── main.py                # FastAPI app entry point
│   ├── Dockerfile             # Container configuration
│   ├── cloudbuild.yaml        # Google Cloud Build config
│   └── requirements.txt       # Python dependencies
├── firebase.json              # Firebase Hosting configuration
├── .firebaserc                # Firebase project settings
├── DEPLOYMENT.md              # Deployment documentation
├── TASKLIST_FRONTEND.md       # Frontend implementation checklist
└── README.md                  # This file
```

## Features

### Photo Analysis
- **Automatic Analysis**: Upload a photo and get instant AI analysis
- **2x2 Grid Overlay**: Visual representation of detections mapped to image quadrants
- **Color-Coded Results**: Red overlays for damage, blue for materials

### Damage Detection
- Identifies multiple damage types (hail, wind, missing shingles, etc.)
- Severity assessment (minor, moderate, severe)
- Confidence scoring
- Detailed descriptions

### Material Detection
- Recognizes construction materials (gravel, asphalt shingles, plywood, etc.)
- Quantity estimation
- Volume calculations for bulk materials (cubic yards for gravel)
- Multi-cell material detection (materials spanning multiple grid cells)

### Report Generation

#### Insurance Reports (for damage photos)
- Professional PDF reports with photo embedded
- Detailed damage assessment
- Recommendations for repairs
- Ready for insurance claim submission

#### Delivery Discrepancy Reports (for material delivery photos)
- Compare expected vs. actual material quantities
- Editable expected quantities
- Visual discrepancy indicators
- PDF download with photo evidence

### Feedback System
- Mark detections as correct/incorrect
- Add notes and corrections
- Helps improve AI accuracy over time
- Supports feedback on both damages and materials

## Getting Started

### Prerequisites

- Node.js 18+ installed
- Backend API running at `http://localhost:8000`

### Installation

1. Navigate to the frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Start the development server:
```bash
npm run dev
```

4. Open your browser to `http://localhost:5173`

### Building for Production

```bash
cd frontend
npm run build
```

The built files will be in `frontend/dist/`.

## Usage

### Analyzing a Photo

1. **Upload**: Drag and drop a photo or click to browse
   - Supports JPG and PNG files (max 10MB)
   - Analysis starts automatically upon upload

2. **Review Results**:
   - View color-coded overlays on the photo
   - Read detailed detection results in the sidebar
   - Check the AI-generated summary

3. **Provide Feedback** (optional):
   - Mark any incorrect detections
   - Add notes to help improve accuracy
   - Submit feedback to the system

4. **Generate Reports**:
   - **For damage photos**: Download insurance claim report
   - **For delivery photos**: Enter expected quantities and download discrepancy report

## API Integration

The frontend connects to these backend endpoints:

### 1. Analyze Photo
```
POST /api/analyze-photo
Content-Type: multipart/form-data
```
Uploads and analyzes a photo, returning detections and materials.

### 2. Submit Feedback
```
POST /api/feedback
Content-Type: application/json
```
Submits user corrections and feedback on detections.

### 3. Generate PDF Report
```
POST /api/generate-report-pdf
Content-Type: application/json
```
Generates and downloads an insurance claim PDF report.

### 4. Generate Delivery Discrepancy PDF
```
POST /api/generate-delivery-discrepancy-pdf
Content-Type: application/json
```
Generates and downloads a delivery discrepancy PDF report.

## Grid System

Photos are divided into a **2x2 grid**:
- Rows: 1 (top), 2 (bottom)
- Columns: 1 (left), 2 (right)
- Grid coordinates: (1,1), (1,2), (2,1), (2,2)

Each detection and material is mapped to a specific grid location, allowing precise identification of where issues or materials are located in the photo.

## Technology Stack

### Frontend
- **React 18** - UI framework
- **TypeScript** - Type safety
- **Vite** - Build tool and dev server
- **Tailwind CSS v4** - Styling
- **Axios** - HTTP client
- **React Dropzone** - File upload interface

## Development

### Project Configuration

- **TypeScript**: Strict mode enabled with path aliases
- **ESLint**: Configured with React-specific rules
- **Tailwind CSS**: Using v4 with PostCSS plugin
- **Vite**: Fast HMR and optimized builds

### Available Scripts

```bash
npm run dev      # Start development server
npm run build    # Build for production
npm run preview  # Preview production build
npm run lint     # Run ESLint
```

## Color Coding

- **Red**: Damage detections
- **Blue**: Material identifications
- **Green**: Correct feedback
- **Red**: Incorrect feedback

## Browser Support

- Chrome/Edge (latest)
- Firefox (latest)
- Safari (latest)

## Contributing

When contributing to this project:

1. Follow the existing code style
2. Use TypeScript types for all new code
3. Keep components small and focused
4. Test with various photo types (damage vs. delivery)
5. Ensure responsive design works on mobile

## License

Copyright CompanyCam

## Support

For issues or questions:
- Check the task lists: `TASKLIST_FRONTEND.md`
- Review API documentation
- Ensure backend is running at `http://localhost:8000`
