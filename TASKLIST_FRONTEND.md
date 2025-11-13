# Frontend Tasks - CompanyCam Content Detection UI

## Project Structure
```
frontend/
├── src/
│   ├── App.jsx              # Main app component
│   ├── main.jsx            # Entry point
│   ├── components/
│   │   ├── PhotoUpload.jsx     # Upload interface
│   │   ├── PhotoDisplay.jsx    # Image with grid overlay
│   │   ├── DetectionResults.jsx # Results sidebar
│   │   ├── FeedbackPanel.jsx   # Correction interface
│   │   └── ReportGenerator.jsx # Report generation UI
│   ├── services/
│   │   └── api.js          # Backend API calls
│   └── styles/
│       └── App.css         # Basic styling
└── package.json
```

## API Integration Specification (services/api.js)
- analyzePhoto(file) → POST http://localhost:8000/api/analyze-photo
- submitFeedback(photoId, corrections) → POST http://localhost:8000/api/feedback
- generateReport(photoId, reportType) → POST http://localhost:8000/api/generate-report

## Setup
1. Create React app: `npm create vite@latest frontend -- --template react`
2. Install dependencies: axios, (optional: react-dropzone for nicer uploads)
3. Configure proxy or CORS handling for API calls
4. Create project structure as specified above

## API Service (services/api.js)
5. Create API client with axios
   - Base URL: http://localhost:8000
   - Methods for all three endpoints
   - Error handling wrapper

## Photo Upload Component (components/PhotoUpload.jsx)
6. Create upload interface
   - File picker (accept jpg, png)
   - Image preview before submission
   - "Analyze Photo" button
   - Loading spinner during API call
7. On upload success, pass analysis data to parent App component

## Photo Display Component (components/PhotoDisplay.jsx)
8. Render uploaded photo in container
9. Overlay 3x3 grid
   - Semi-transparent lines
   - Label cells 1,1 to 3,3 (or number 1-9)
10. Highlight grid cells based on detection data
    - Props: detections[], materials[]
    - Red overlay for damage detections
    - Blue overlay for materials
    - Opacity based on confidence if available
11. Click handlers to show detail for each cell

## Detection Results Component (components/DetectionResults.jsx)
12. Create sidebar/panel to list all detections
    - Section for damage (red icon)
    - Section for materials (blue icon)
13. Display for each item:
    - Type, severity/quantity, grid location, confidence
    - Click to highlight corresponding cell in PhotoDisplay
14. Summary stats at top (total damages, total materials)

## P2 Features - Feedback Panel (components/FeedbackPanel.jsx)
15. Add feedback interface below results
    - Checkbox or thumbs up/down for each detection
    - "Correct" / "Incorrect" buttons
    - Optional: text input for corrections
16. "Submit Feedback" button
    - Calls submitFeedback API
    - Shows confirmation message
    - Could update UI to show "feedback submitted" badge

## P2 Features - Report Generator (components/ReportGenerator.jsx)
17. Create report generation UI
    - Dropdown or buttons to select report type:
      • Insurance Claim
      • Delivery Confirmation  
      • Material Estimate
    - "Generate Report" button
18. Display generated report
    - Modal or expandable panel
    - Formatted text (preserve markdown formatting)
    - "Copy to Clipboard" button
    - "Download as TXT" button (optional)
19. Show loading state while report generates

## Main App Component (App.jsx)
20. Coordinate state management
    - Current photo, analysis results, selected report type
    - Pass data between components
21. Handle workflow: Upload → Analyze → Review → Feedback → Report

## Polish
22. Add basic styling (Tailwind CDN or simple CSS)
    - Clean layout, good spacing
    - Color coding (red=damage, blue=materials)
23. Error handling and user feedback messages
24. Add brief instructions/tooltips for demo
25. Test full workflow with backend
