# Deployment Guide

## Prerequisites

1. Google Cloud account with billing enabled
2. Datadog account with API/App keys
3. ElevenLabs account with API key
4. gcloud CLI installed and authenticated

## Setup Steps

### 1. Configure GCP

```bash
# Set project
gcloud config set project YOUR_PROJECT_ID

# Enable required APIs
gcloud services enable run.googleapis.com
gcloud services enable cloudbuild.googleapis.com
gcloud services enable aiplatform.googleapis.com

# Create secrets
echo -n "YOUR_DD_API_KEY" | gcloud secrets create DD_API_KEY --data-file=-
echo -n "YOUR_DD_APP_KEY" | gcloud secrets create DD_APP_KEY --data-file=-
echo -n "YOUR_ELEVENLABS_KEY" | gcloud secrets create ELEVENLABS_API_KEY --data-file=-
```

### 2. Deploy to Cloud Run

```bash
# Set environment variables
export GCP_PROJECT_ID=your-project-id
export GCP_REGION=us-central1
export GEMINI_MODEL=gemini-1.5-flash

# Run deployment script
chmod +x deploy.sh
./deploy.sh
```

### 3. Configure Datadog Detection Rules

In Datadog, create these monitors:

**Hallucination Risk**
```
avg(last_2m):avg:llm.response.confidence{*} < 0.6
```
- Severity: High
- Notification: Webhook to https://YOUR-SERVICE-URL/incident

**Cost Anomaly**
```
anomalies(avg:llm.cost.usd{*}, 'basic', 2, direction='above')
```
- Severity: Medium

**Latency SLA**
```
p95:llm.request.latency_ms{*} > 2000
```
- Severity: Medium



## Verification Steps

After deployment, verify everything works:

### 1. Test Health Endpoint
```bash
SERVICE_URL=$(gcloud run services describe llm-blackbox-radar \
  --region us-central1 --format 'value(status.url)')

curl $SERVICE_URL/health
# Expected: {"status":"healthy"}
```

### 2. Test LLM Generation
```bash
curl -X POST $SERVICE_URL/generate \
  -H "Content-Type: application/json" \
  -d '{"prompt": "What is AI?", "prompt_version": "v1"}'
```

### 3. Check Datadog Metrics
Go to Datadog → Metrics Explorer and search for:
- `llm.request.latency_ms`
- `llm.response.confidence`
- `llm.cost.usd`

### 4. Test Incident Webhook
```bash
curl -X POST $SERVICE_URL/incident \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Test Incident",
    "body": "Testing webhook",
    "tags": ["test"],
    "severity": "low"
  }'
```

### 5. Test Voice Alert
```bash
curl -X POST $SERVICE_URL/incident/voice \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Test Voice Alert",
    "body": "Testing voice generation",
    "tags": ["test"],
    "severity": "low"
  }' --output test_alert.mp3

# Play the audio file
```

## Troubleshooting

### Issue: Gemini API errors
**Solution:** Verify Vertex AI API is enabled and project has quota

```bash
gcloud services enable aiplatform.googleapis.com
```

### Issue: Datadog metrics not appearing
**Solution:** Check API keys are correct and service is tagged properly

```bash
# View logs
gcloud run logs read llm-blackbox-radar --region us-central1
```

### Issue: ElevenLabs voice generation fails
**Solution:** Verify API key and check quota limits

### Issue: Cloud Run deployment fails
**Solution:** Check IAM permissions

```bash
# Grant Cloud Run Admin role
gcloud projects add-iam-policy-binding $GCP_PROJECT_ID \
  --member="user:YOUR_EMAIL" \
  --role="roles/run.admin"
```

## Monitoring

### View Logs
```bash
gcloud run logs tail llm-blackbox-radar --region us-central1
```

### View Metrics
```bash
gcloud run services describe llm-blackbox-radar \
  --region us-central1 \
  --format yaml
```

### Update Service
```bash
# Update environment variable
gcloud run services update llm-blackbox-radar \
  --region us-central1 \
  --set-env-vars "PROMPT_VERSION=v2"
```

## Cleanup

```bash
# Delete Cloud Run service
gcloud run services delete llm-blackbox-radar --region us-central1

# Delete secrets
gcloud secrets delete DD_API_KEY
gcloud secrets delete DD_APP_KEY
gcloud secrets delete ELEVENLABS_API_KEY

# Delete container images
gcloud container images delete gcr.io/$GCP_PROJECT_ID/llm-blackbox-radar
```
