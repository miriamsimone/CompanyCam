#!/bin/bash

# CompanyCam Deployment Script
# Deploys backend to Google Cloud Run and frontend to Firebase Hosting

set -e  # Exit on error

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo -e "${BLUE}╔════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║   CompanyCam Deployment Script        ║${NC}"
echo -e "${BLUE}╚════════════════════════════════════════╝${NC}"
echo ""

# Check if gcloud is installed
if ! command -v gcloud &> /dev/null; then
    echo -e "${RED}Error: gcloud CLI is not installed${NC}"
    echo "Install from: https://cloud.google.com/sdk/docs/install"
    exit 1
fi

# Check if firebase is installed
if ! command -v firebase &> /dev/null; then
    echo -e "${RED}Error: Firebase CLI is not installed${NC}"
    echo "Install with: npm install -g firebase-tools"
    exit 1
fi

# Get current project
PROJECT_ID=$(gcloud config get-value project 2>/dev/null)
if [ -z "$PROJECT_ID" ]; then
    echo -e "${RED}Error: No Google Cloud project set${NC}"
    echo "Set with: gcloud config set project YOUR_PROJECT_ID"
    exit 1
fi

echo -e "${GREEN}✓ Google Cloud Project: $PROJECT_ID${NC}"

# Get backend URL if it exists (or use provided argument)
BACKEND_URL=${1:-$(gcloud run services describe companycam-backend --region=us-central1 --format='value(status.url)' 2>/dev/null || echo "")}

# Deploy Backend
echo ""
echo -e "${BLUE}═══════════════════════════════════════${NC}"
echo -e "${BLUE}  STEP 1: Deploying Backend${NC}"
echo -e "${BLUE}═══════════════════════════════════════${NC}"
echo ""

if [ -z "$BACKEND_URL" ]; then
  echo -e "${YELLOW}No existing backend found. Deploying new instance...${NC}"
else
  echo -e "${YELLOW}Updating existing backend at: $BACKEND_URL${NC}"
fi

cd backend

echo -e "${BLUE}Building and deploying to Cloud Run...${NC}"
gcloud builds submit --config=cloudbuild.yaml

# Get the backend URL
BACKEND_URL=$(gcloud run services describe companycam-backend --region=us-central1 --format='value(status.url)')

cd ..

echo -e "${GREEN}✓ Backend deployed successfully!${NC}"
echo -e "${GREEN}  URL: $BACKEND_URL${NC}"

# Deploy Frontend
echo ""
echo -e "${BLUE}═══════════════════════════════════════${NC}"
echo -e "${BLUE}  STEP 2: Deploying Frontend${NC}"
echo -e "${BLUE}═══════════════════════════════════════${NC}"
echo ""

cd frontend

# Create production environment file
echo -e "${BLUE}Creating production environment configuration...${NC}"
cat > .env.production << EOF
VITE_API_BASE_URL=$BACKEND_URL
EOF

echo -e "${GREEN}✓ Backend URL configured: $BACKEND_URL${NC}"

# Install dependencies if needed
if [ ! -d "node_modules" ]; then
    echo -e "${BLUE}Installing dependencies...${NC}"
    npm install
fi

# Build the frontend
echo -e "${BLUE}Building frontend bundle...${NC}"
npm run build

cd ..

# Deploy to Firebase
echo -e "${BLUE}Deploying to Firebase Hosting...${NC}"
firebase deploy --only hosting

# Get Firebase URL
FIREBASE_PROJECT=$(cat .firebaserc | grep '"default"' | cut -d'"' -f4)
FRONTEND_URL="https://${FIREBASE_PROJECT}.web.app"

echo ""
echo -e "${GREEN}╔════════════════════════════════════════╗${NC}"
echo -e "${GREEN}║   Deployment Completed Successfully!  ║${NC}"
echo -e "${GREEN}╚════════════════════════════════════════╝${NC}"
echo ""
echo -e "${GREEN}Frontend: $FRONTEND_URL${NC}"
echo -e "${GREEN}Backend:  $BACKEND_URL${NC}"
echo ""
echo -e "${YELLOW}Next Steps:${NC}"
echo -e "  1. Visit $FRONTEND_URL to test the application"
echo -e "  2. Monitor logs: ${BLUE}gcloud run services logs read companycam-backend --region=us-central1${NC}"
echo -e "  3. View Firebase console: ${BLUE}firebase open hosting${NC}"
echo ""
