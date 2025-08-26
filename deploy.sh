#!/bin/bash

# StoryLab AI - Google Cloud Deployment Script
set -e

# Configuration
PROJECT_ID="storylab-ai-1756090137"
REGION=${2:-"us-central1"}
SERVICE_NAME="storylab-ai-backend"
IMAGE_NAME="gcr.io/$PROJECT_ID/$SERVICE_NAME"

echo "Deploying StoryLab AI to Google Cloud"
echo "Project: $PROJECT_ID"
echo "Region: $REGION"
echo ""

# Check if gcloud is installed
if ! command -v gcloud &> /dev/null; then
    echo "gcloud CLI is not installed. Please install it first."
    exit 1
fi

# Check if Docker is running
if ! docker info &> /dev/null; then
    echo "Docker is not running. Please start Docker first."
    exit 1
fi

echo "Building Docker image..."
# Ensure buildx is available and create builder if needed
docker buildx create --use --name multiarch-builder 2>/dev/null || true
docker buildx build --platform linux/amd64 --load -t gcr.io/$PROJECT_ID/storylab-ai-backend:latest .

echo "Pushing image to Google Container Registry..."
docker push $IMAGE_NAME:latest

echo "Creating secrets (if they don't exist)..."
# Check if secrets exist, create if not
if ! gcloud secrets describe storylab-secrets --project=$PROJECT_ID &> /dev/null; then
    echo "Creating secrets..."
    echo "Please enter your OpenAI API key:"
    read -s OPENAI_KEY
    echo "Please enter your ElevenLabs API key:"
    read -s ELEVENLABS_KEY
    
    echo -n "$OPENAI_KEY" | gcloud secrets create storylab-secrets --data-file=- --project=$PROJECT_ID
    gcloud secrets add-iam-policy-binding storylab-secrets \
        --member="serviceAccount:$PROJECT_ID@appspot.gserviceaccount.com" \
        --role="roles/secretmanager.secretAccessor" \
        --project=$PROJECT_ID
else
    echo "Secrets already exist, skipping creation."
fi

echo "Deploying to Cloud Run..."
# Update the service YAML with the correct project ID
sed "s/PROJECT_ID/$PROJECT_ID/g" cloud-run-service.yaml > cloud-run-service-deploy.yaml

gcloud run services replace cloud-run-service-deploy.yaml \
    --region=$REGION \
    --project=$PROJECT_ID

echo "Setting up traffic allocation..."
gcloud run services update-traffic $SERVICE_NAME \
    --to-latest \
    --region=$REGION \
    --project=$PROJECT_ID

echo "Getting service URL..."
SERVICE_URL=$(gcloud run services describe $SERVICE_NAME \
    --region=$REGION \
    --project=$PROJECT_ID \
    --format="value(status.url)")

echo ""
echo "Deployment completed successfully!"
echo "Service URL: $SERVICE_URL"
echo "Monitoring: https://console.cloud.google.com/run/detail/$REGION/$SERVICE_NAME"
echo ""
echo "Test deployment:"
echo "curl $SERVICE_URL/health"
echo ""

# Clean up temporary file
rm -f cloud-run-service-deploy.yaml

echo "StoryLab AI is now live on Google Cloud!"
