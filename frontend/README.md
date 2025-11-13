# CompanyCam Content Detection - Frontend

A React + TypeScript application for analyzing construction photos, detecting damage, identifying materials, and generating professional reports.

## Features

- **Photo Upload**: Drag-and-drop interface with image preview
- **AI Analysis**: Automatic detection of damage and materials in construction photos
- **3x3 Grid Overlay**: Visual representation of detections mapped to image regions
- **Detection Results**: Detailed sidebar showing all detected damages and materials
- **Feedback System**: Submit corrections and improve AI accuracy
- **Report Generation**: Create professional reports for insurance, delivery, or estimates
- **Responsive Design**: Works on desktop and mobile devices

## Tech Stack

- **React 18** with TypeScript
- **Vite** for fast development and building
- **Tailwind CSS** for styling
- **Axios** for API calls
- **React Dropzone** for file uploads

## Getting Started

### Prerequisites

- Node.js 18+ installed
- Backend API running at `http://localhost:8000`

### Installation

```bash
# Install dependencies
npm install

# Start development server
npm run dev

# Build for production
npm run build

# Preview production build
npm run preview
```

The application will be available at `http://localhost:5173`

## Project Structure

```
frontend/
├── src/
│   ├── components/
│   │   ├── PhotoUpload.tsx          # Upload interface with drag-and-drop
│   │   ├── PhotoDisplay.tsx         # Image display with 3x3 grid overlay
│   │   ├── DetectionResults.tsx     # Results sidebar with damage/material lists
│   │   ├── FeedbackPanel.tsx        # Feedback submission interface
│   │   └── ReportGenerator.tsx      # Report generation and display
│   ├── services/
│   │   └── api.ts                   # Backend API client
│   ├── types/
│   │   └── api.ts                   # TypeScript type definitions
│   ├── App.tsx                      # Main application component
│   ├── main.tsx                     # Application entry point
│   └── index.css                    # Tailwind CSS imports
├── package.json
├── tsconfig.json
├── vite.config.ts
└── tailwind.config.js
```

## API Integration

The frontend connects to three backend endpoints:

### 1. Analyze Photo
- **POST** `/api/analyze-photo`
- Upload a photo for damage and material detection
- Returns detections, materials, and summary

### 2. Submit Feedback
- **POST** `/api/feedback`
- Submit corrections for detections
- Helps improve AI accuracy

### 3. Generate Report
- **POST** `/api/generate-report`
- Generate professional reports
- Types: insurance, delivery, estimate

## Usage

1. **Upload Photo**: Drag and drop or click to select a construction photo (JPG/PNG, max 10MB)
2. **Analyze**: Click "Analyze Photo" to process the image
3. **Review Results**: View detections overlaid on the photo and listed in the sidebar
4. **Provide Feedback**: Mark detections as correct/incorrect and add notes
5. **Generate Report**: Select report type and generate a professional document

## Grid System

The 3x3 grid divides images into 9 cells:
- Rows: 1 (top) to 3 (bottom)
- Columns: 1 (left) to 3 (right)
- Cell labels show coordinates like (1,1), (2,3), etc.

## Color Coding

- **Red overlay**: Damage detections (opacity based on confidence)
- **Blue overlay**: Material identifications
- **Red badges**: Number of damages in cell
- **Blue badges**: Number of materials in cell

## Development

### Available Scripts

- `npm run dev` - Start development server with hot reload
- `npm run build` - Build for production
- `npm run preview` - Preview production build locally
- `npm run lint` - Run ESLint

### Environment Variables

The API base URL is configured in `src/services/api.ts`:
```typescript
const API_BASE_URL = 'http://localhost:8000';
```

Update this for different environments as needed.

## Browser Support

- Chrome/Edge (latest)
- Firefox (latest)
- Safari (latest)

## License

Copyright CompanyCam
