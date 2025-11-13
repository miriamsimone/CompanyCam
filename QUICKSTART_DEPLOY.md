# Quick Start: Deploy CompanyCam to Firebase & Google Cloud

## Prerequisites (5 minutes)

1. **Install Tools**:
   ```bash
   # Firebase CLI
   npm install -g firebase-tools

   # Google Cloud SDK
   # Mac: brew install --cask google-cloud-sdk
   # Or visit: https://cloud.google.com/sdk/docs/install
   ```

2. **Google Cloud Account**: Enable billing at https://console.cloud.google.com

3. **Anthropic API Key**: Get from https://console.anthropic.com/

## One-Time Setup (10 minutes)

### 1. Create Google Cloud Project

```bash
# Set your project ID (choose a unique name)
export PROJECT_ID="companycam-demo"

# Create project
gcloud projects create $PROJECT_ID

# Set billing (replace BILLING_ACCOUNT_ID with yours)
# Find ID: gcloud billing accounts list
BILLING_ACCOUNT=$(gcloud beta billing accounts list --format="value(name)" --limit=1)
  gcloud beta billing projects link companycam-demo --billing-account=$BILLING_ACCOUNT


# Set as current project
gcloud config set project $PROJECT_ID
```

### 2. Enable Required APIs

```bash
gcloud services enable cloudbuild.googleapis.com
gcloud services enable run.googleapis.com
gcloud services enable containerregistry.googleapis.com
gcloud services enable secretmanager.googleapis.com
```

### 3. Set Up Anthropic API Key

```bash
# Store API key securely
echo -n "your-anthropic-api-key-here" | \
  gcloud secrets create ANTHROPIC_API_KEY --data-file=-

# Grant Cloud Run access
PROJECT_NUMBER=$(gcloud projects describe $PROJECT_ID --format='value(projectNumber)')
gcloud secrets add-iam-policy-binding ANTHROPIC_API_KEY \
  --member=serviceAccount:${PROJECT_NUMBER}-compute@developer.gserviceaccount.com \
  --role=roles/secretmanager.secretAccessor
```

### 4. Initialize Firebase

```bash
# Login
firebase login

# Initialize (in project root)
firebase init hosting

# When prompted:
# - Use existing project or create new one (use same $PROJECT_ID)
# - Public directory: frontend/dist
# - Single-page app: Yes
# - GitHub deploys: No
```

### 5. Update Firebase Config

Edit `.firebaserc`:
```json
{
  "projects": {
    "default": "companycam-demo"
  }
}
```
(Replace `companycam-demo` with your actual PROJECT_ID)

## Deploy (2 minutes)

Simply run:

```bash
./deploy.sh
```

That's it! The script will:
1. ✓ Build and deploy backend to Cloud Run
2. ✓ Build frontend with correct API URL
3. ✓ Deploy frontend to Firebase Hosting
4. ✓ Show you both URLs when complete

## Verify Deployment

1. **Visit your app**: https://YOUR_PROJECT_ID.web.app
2. **Upload a test photo**: Try a roof damage or material delivery photo
3. **Check backend logs**:
   ```bash
   gcloud run services logs read companycam-backend --region=us-central1 --tail=100
   ```

## Update Deployment

To update after code changes:

```bash
./deploy.sh
```

The script is smart enough to:
- Update existing backend (not redeploy from scratch)
- Rebuild frontend with latest code
- Use existing backend URL automatically

## Manual Deployment (if script fails)

### Backend Only:
```bash
cd backend
gcloud builds submit --config=cloudbuild.yaml
```

### Frontend Only:
```bash
# Get backend URL first
BACKEND_URL=$(gcloud run services describe companycam-backend --region=us-central1 --format='value(status.url)')

cd frontend
echo "VITE_API_BASE_URL=$BACKEND_URL" > .env.production
npm install
npm run build
cd ..
firebase deploy --only hosting
```

## Costs (Estimated Monthly)

**Free tier covers most development usage:**

- **Cloud Run**:
  - Free: 2M requests/month, 360K GB-seconds
  - After: ~$0.40 per million requests

- **Firebase Hosting**:
  - Free: 10GB storage, 360MB/day bandwidth
  - After: $0.026/GB stored, $0.15/GB transferred

**Typical development cost: $0-5/month**
**Production with moderate traffic: $10-50/month**

## Troubleshooting

### "Permission denied" errors
```bash
gcloud auth login
gcloud auth application-default login
```

### "Firebase project not found"
```bash
firebase use --add
# Select your project from the list
```

### Backend deployment fails
```bash
# Check if APIs are enabled
gcloud services list --enabled

# View detailed build logs
gcloud builds list --limit=5
gcloud builds log BUILD_ID
```

### API key not working
```bash
# Verify secret
gcloud secrets describe ANTHROPIC_API_KEY

# Update if needed
echo -n "new-key" | gcloud secrets versions add ANTHROPIC_API_KEY --data-file=-

# Redeploy backend to pick up new secret
cd backend
gcloud builds submit --config=cloudbuild.yaml
```

## Production Configuration

Before going to production:

### 1. Restrict CORS (backend/main.py)
```python
origins = [
    "https://your-project-id.web.app",
    "https://your-project-id.firebaseapp.com",
]
```

### 2. Set up Custom Domain (Optional)

**Firebase Hosting:**
```bash
firebase hosting:channel:deploy production
# Then follow prompts to add custom domain
```

### 3. Enable Monitoring

```bash
# Cloud Run monitoring in Console
# Visit: https://console.cloud.google.com/run

# Set up alerts for errors/latency
```

### 4. Configure Persistent Storage (Optional)

For persistent file storage, integrate Google Cloud Storage:

```python
from google.cloud import storage

# Upload files to GCS instead of local /tmp
```

## Next Steps

- ✓ **Monitor**: https://console.cloud.google.com/run
- ✓ **Analytics**: https://console.firebase.google.com/
- ✓ **Logs**: `gcloud run services logs read companycam-backend --region=us-central1`
- ✓ **Update**: Just run `./deploy.sh` again after code changes

## Support

- **Documentation**: See full DEPLOYMENT.md for detailed info
- **Cloud Run**: https://cloud.google.com/run/docs
- **Firebase**: https://firebase.google.com/docs/hosting
- **Issues**: Check logs first, then review troubleshooting section
