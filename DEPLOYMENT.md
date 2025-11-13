# CompanyCam Deployment Guide

This guide covers deploying the CompanyCam application with:
- **Frontend**: Firebase Hosting
- **Backend**: Google Cloud Run

## Prerequisites

1. **Google Cloud Account** with billing enabled
2. **Firebase Project** (can use the same Google Cloud project)
3. **Command Line Tools**:
   ```bash
   # Install Firebase CLI
   npm install -g firebase-tools

   # Install Google Cloud SDK
   # Visit: https://cloud.google.com/sdk/docs/install
   ```

4. **Environment Variables**:
   - `ANTHROPIC_API_KEY` - Your Anthropic API key for Claude

## Project Setup

### 1. Initialize Google Cloud Project

```bash
# Set your project ID
export PROJECT_ID="your-project-id"

# Set the project
gcloud config set project $PROJECT_ID

# Enable required APIs
gcloud services enable cloudbuild.googleapis.com
gcloud services enable run.googleapis.com
gcloud services enable containerregistry.googleapis.com
```

### 2. Initialize Firebase

```bash
# Login to Firebase
firebase login

# Initialize Firebase in the project root
firebase init hosting

# When prompted:
# - Select your existing project or create a new one
# - Set public directory: frontend/dist
# - Configure as single-page app: Yes
# - Set up automatic builds with GitHub: No (optional)
```

Update `.firebaserc` with your project ID:
```json
{
  "projects": {
    "default": "your-project-id"
  }
}
```

## Backend Deployment (Google Cloud Run)

### Option 1: Deploy with Cloud Build (Recommended)

```bash
cd backend

# Build and deploy using Cloud Build
gcloud builds submit --config=cloudbuild.yaml

# Set the ANTHROPIC_API_KEY secret
gcloud run services update companycam-backend \
  --region=us-central1 \
  --update-secrets=ANTHROPIC_API_KEY=ANTHROPIC_API_KEY:latest
```

**Note**: You need to create the secret first:
```bash
# Create secret from your API key
echo -n "your-anthropic-api-key" | \
  gcloud secrets create ANTHROPIC_API_KEY \
  --data-file=-

# Grant Cloud Run access to the secret
gcloud secrets add-iam-policy-binding ANTHROPIC_API_KEY \
  --member=serviceAccount:PROJECT_NUMBER-compute@developer.gserviceaccount.com \
  --role=roles/secretmanager.secretAccessor
```

### Option 2: Manual Deployment

```bash
cd backend

# Build the Docker image
docker build -t gcr.io/$PROJECT_ID/companycam-backend .

# Push to Container Registry
docker push gcr.io/$PROJECT_ID/companycam-backend

# Deploy to Cloud Run
gcloud run deploy companycam-backend \
  --image gcr.io/$PROJECT_ID/companycam-backend \
  --region us-central1 \
  --platform managed \
  --allow-unauthenticated \
  --memory 2Gi \
  --cpu 2 \
  --max-instances 10 \
  --timeout 300 \
  --set-env-vars UPLOAD_DIR=/tmp/uploads,FEEDBACK_DIR=/tmp/feedback \
  --update-secrets ANTHROPIC_API_KEY=ANTHROPIC_API_KEY:latest
```

After deployment, you'll get a URL like:
```
https://companycam-backend-xxx-uc.a.run.app
```

## Frontend Deployment (Firebase Hosting)

### 1. Update API URL

Update `frontend/src/services/api.ts` with your backend URL:

```typescript
const API_BASE_URL = 'https://companycam-backend-xxx-uc.a.run.app';
```

Or use environment variables:

```typescript
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';
```

Create `frontend/.env.production`:
```
VITE_API_BASE_URL=https://companycam-backend-xxx-uc.a.run.app
```

### 2. Build and Deploy

```bash
cd frontend

# Install dependencies
npm install

# Build the production bundle
npm run build

# Deploy to Firebase
firebase deploy --only hosting
```

Your app will be deployed to:
```
https://your-project-id.web.app
```

## Quick Deploy Script

Save this as `deploy.sh` in the project root:

```bash
#!/bin/bash

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}Starting deployment...${NC}"

# Get backend URL (or use provided argument)
BACKEND_URL=${1:-$(gcloud run services describe companycam-backend --region=us-central1 --format='value(status.url)' 2>/dev/null)}

if [ -z "$BACKEND_URL" ]; then
  echo "Backend URL not found. Deploying backend first..."

  # Deploy backend
  echo -e "${BLUE}Deploying backend to Cloud Run...${NC}"
  cd backend
  gcloud builds submit --config=cloudbuild.yaml
  cd ..

  # Get the new backend URL
  BACKEND_URL=$(gcloud run services describe companycam-backend --region=us-central1 --format='value(status.url)')
fi

echo -e "${GREEN}Backend URL: $BACKEND_URL${NC}"

# Update frontend environment
echo -e "${BLUE}Updating frontend configuration...${NC}"
cd frontend
cat > .env.production << EOF
VITE_API_BASE_URL=$BACKEND_URL
EOF

# Build frontend
echo -e "${BLUE}Building frontend...${NC}"
npm install
npm run build

# Deploy to Firebase
echo -e "${BLUE}Deploying to Firebase Hosting...${NC}"
cd ..
firebase deploy --only hosting

echo -e "${GREEN}Deployment complete!${NC}"
echo -e "${GREEN}Frontend: https://$(firebase projects:list | grep '(default)' | awk '{print $1}').web.app${NC}"
echo -e "${GREEN}Backend: $BACKEND_URL${NC}"
```

Make it executable:
```bash
chmod +x deploy.sh
```

Run it:
```bash
./deploy.sh
```

## CORS Configuration

The backend is already configured to allow CORS from any origin. For production, update `main.py`:

```python
origins = [
    "https://your-project-id.web.app",
    "https://your-project-id.firebaseapp.com",
]
```

## Environment Variables

### Backend (.env)
```
ANTHROPIC_API_KEY=your_api_key_here
UPLOAD_DIR=/tmp/uploads
FEEDBACK_DIR=/tmp/feedback
```

**Note**: Cloud Run uses ephemeral storage, so uploaded files are temporary. For persistent storage, integrate Google Cloud Storage.

## Monitoring and Logs

### View Backend Logs
```bash
gcloud run services logs read companycam-backend --region=us-central1
```

### View Firebase Hosting Logs
```bash
firebase hosting:channel:list
```

## Cost Optimization

### Cloud Run
- Scales to zero when not in use
- Pay only for actual usage
- Set appropriate memory (2Gi) and CPU (2) limits

### Firebase Hosting
- Free tier includes 10GB storage and 360MB/day bandwidth
- Automatic global CDN

## Troubleshooting

### Backend won't start
```bash
# Check logs
gcloud run services logs read companycam-backend --region=us-central1 --limit=50

# Check service status
gcloud run services describe companycam-backend --region=us-central1
```

### Frontend can't reach backend
1. Check CORS configuration in `main.py`
2. Verify API URL in `frontend/src/services/api.ts`
3. Check that backend service allows unauthenticated requests

### API Key Issues
```bash
# Verify secret exists
gcloud secrets describe ANTHROPIC_API_KEY

# Update secret
echo -n "new-api-key" | gcloud secrets versions add ANTHROPIC_API_KEY --data-file=-
```

## Continuous Deployment (Optional)

### Set up GitHub Actions for automatic deployment

Create `.github/workflows/deploy.yml`:

```yaml
name: Deploy to Firebase and Cloud Run

on:
  push:
    branches:
      - main

jobs:
  deploy-backend:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3

      - name: Deploy to Cloud Run
        uses: google-github-actions/deploy-cloudrun@v1
        with:
          service: companycam-backend
          region: us-central1
          source: ./backend

  deploy-frontend:
    needs: deploy-backend
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3

      - name: Build frontend
        run: |
          cd frontend
          npm install
          npm run build

      - name: Deploy to Firebase
        uses: FirebaseExtended/action-hosting-deploy@v0
        with:
          repoToken: '${{ secrets.GITHUB_TOKEN }}'
          firebaseServiceAccount: '${{ secrets.FIREBASE_SERVICE_ACCOUNT }}'
          channelId: live
          projectId: your-project-id
```

## Security Best Practices

1. **API Key Management**: Use Google Secret Manager (already configured)
2. **CORS**: Restrict origins to your actual domain in production
3. **Rate Limiting**: Consider adding rate limiting to Cloud Run
4. **Authentication**: Add Firebase Auth if needed for user-specific features

## Rollback

### Backend
```bash
# List revisions
gcloud run revisions list --service=companycam-backend --region=us-central1

# Rollback to previous revision
gcloud run services update-traffic companycam-backend \
  --region=us-central1 \
  --to-revisions=companycam-backend-00xxx=100
```

### Frontend
```bash
# List releases
firebase hosting:releases:list

# Rollback isn't directly supported, redeploy previous version
```

## Support

For issues:
- Cloud Run: https://cloud.google.com/run/docs
- Firebase: https://firebase.google.com/support
- Anthropic Claude API: https://console.anthropic.com/
