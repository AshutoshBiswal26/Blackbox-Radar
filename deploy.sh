#!/bin/bash
# Deploy LLM Blackbox Radar to Google Cloud Run

set -e

# Configuration
PROJECT_ID="${GCP_PROJECT_ID}"
REGION="${GCP_REGION:-us-central1}"
SERVICE_NAME="llm-blackbox-radar"
IMAGE_NAME="gcr.io/${PROJECT_ID}/${SERVICE_NAME}"

echo "🚀 Deploying LLM Blackbox Radar to Cloud Run..."
echo "Project: ${PROJECT_ID}"
echo "Region: ${REGION}"

# Build container
echo "📦 Building container image..."
gcloud builds submit --tag ${IMAGE_NAME} --project ${PROJECT_ID}

# Deploy to Cloud Run
echo "☁️  Deploying to Cloud Run..."
gcloud run deploy ${SERVICE_NAME} \
  --image ${IMAGE_NAME} \
  --platform managed \
  --region ${REGION} \
  --project ${PROJECT_ID} \
  --allow-unauthenticated \
  --memory 2Gi \
  --cpu 2 \
  --timeout 300 \
  --set-env-vars "GCP_PROJECT_ID=${PROJECT_ID}" \
  --set-env-vars "GCP_REGION=${REGION}" \
  --set-env-vars "GEMINI_MODEL=${GEMINI_MODEL:-gemini-1.5-flash}" \
  --set-env-vars "DD_SERVICE=llm-blackbox-radar" \
  --set-env-vars "DD_ENV=demo" \
  --set-env-vars "PROMPT_VERSION=v1" \
  --set-secrets "DD_API_KEY=DD_API_KEY:latest" \
  --set-secrets "DD_APP_KEY=DD_APP_KEY:latest" \
  --set-secrets "ELEVENLABS_API_KEY=ELEVENLABS_API_KEY:latest"

echo "✅ Deployment complete!"
echo ""
echo "Service URL:"
gcloud run services describe ${SERVICE_NAME} --region ${REGION} --project ${PROJECT_ID} --format 'value(status.url)'
