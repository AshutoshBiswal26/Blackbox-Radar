# LLM Blackbox Radar

**Voice-driven, end-to-end observability & incident response for Gemini-powered LLM systems**

Production-grade AI observability system that monitors Gemini LLM responses, detects hallucinations/cost anomalies/latency breaches, and converts incidents into human-like voice alerts using ElevenLabs.

## System Architecture

```
User → Cloud Run (FastAPI)
  ├─ Gemini inference wrapper
  ├─ Prompt versioning
  ├─ Confidence scoring
  ├─ Cost estimation
  └─ Telemetry emission
    ↓
Datadog (LLM Observability + Incidents)
    ↓
Incident Trigger → /incident endpoint
    ↓
Gemini summarization → ElevenLabs voice → Spoken alert
```

## Environment Variables

### Required
```bash
# Google Cloud
GCP_PROJECT_ID=your-project-id
GCP_REGION=us-central1

# Datadog
DD_API_KEY=your-datadog-api-key
DD_APP_KEY=your-datadog-app-key

# ElevenLabs
ELEVENLABS_API_KEY=your-elevenlabs-api-key
```

### Optional
```bash
GEMINI_MODEL=gemini-1.5-flash  # or gemini-1.5-pro
GEMINI_TEMPERATURE=0.7
GEMINI_MAX_TOKENS=1024
DD_SITE=datadoghq.com
DD_ENV=demo
PROMPT_VERSION=v1
ELEVENLABS_VOICE_ID=21m00Tcm4TlvDq8ikWAM
PORT=8080
LOG_LEVEL=INFO
```


## Quick Start

### Local Development

```bash
# Install dependencies
pip install -r requirements.txt

# Set environment variables
export GCP_PROJECT_ID=your-project
export DD_API_KEY=your-key
export DD_APP_KEY=your-key
export ELEVENLABS_API_KEY=your-key

# Run locally
python -m app.main
```

### Deploy to Cloud Run

```bash
chmod +x deploy.sh
./deploy.sh
```

## API Endpoints

### POST /generate
Generate LLM response with full observability

**Request:**
```json
{
  "prompt": "What is machine learning?",
  "prompt_version": "v1"
}
```

**Response:**
```json
{
  "answer": "Machine learning is...",
  "confidence": 0.92,
  "safety_risk": false,
  "metadata": {
    "latency_ms": 750,
    "input_tokens": 15,
    "output_tokens": 45,
    "cost_usd": 0.000026,
    "model": "gemini-1.5-flash",
    "prompt_version": "v1"
  }
}
```

### POST /incident
Handle Datadog incident webhook

**Request:**
```json
{
  "title": "LLM Hallucination Spike",
  "body": "Confidence dropped below threshold",
  "tags": ["prompt_version:v3", "model:gemini-1.5-flash"],
  "severity": "high"
}
```

**Response:**
```json
{
  "status": "processed",
  "incident_title": "LLM Hallucination Spike",
  "summary": "Confidence scores dropped...",
  "voice_text": "Alert. LLM Blackbox Radar...",
  "audio_generated": true,
  "remediation": "Rollback prompt v3..."
}
```

### POST /incident/voice
Same as /incident but returns MP3 audio file

## Telemetry Metrics

All metrics emitted to Datadog per-request:

- `llm.request.latency_ms` - Request latency
- `llm.tokens.input` - Input token count
- `llm.tokens.output` - Output token count
- `llm.cost.usd` - Estimated cost
- `llm.response.confidence` - Model confidence (0-1)
- `llm.safety.flag` - Safety risk flag (0/1)

**Tags:** `service`, `env`, `prompt_version`, `model`

## Detection Rules

### Hallucination Risk
```
avg(last_2m):avg:llm.response.confidence{*} < 0.6
```
Triggers when confidence drops below 60%

### Cost Anomaly
```
anomalies(avg:llm.cost.usd{*}, 'basic', 2, direction='above')
```
Triggers on cost spikes 2σ above baseline

### Latency SLA
```
p95:llm.request.latency_ms{*} > 2000
```
Triggers when p95 latency exceeds 2 seconds

## Voice Alert Flow

1. Datadog monitor triggers incident
2. Webhook hits `/incident` endpoint
3. Gemini summarizes incident context
4. ElevenLabs converts to speech
5. Voice alert delivered

**Example voice message:**
> "Alert. LLM Blackbox Radar detected a hallucination spike. Prompt version v3 caused confidence to drop below threshold. Recommended action: rollback prompt or switch model."

## Project Structure

```
app/
├── main.py          # FastAPI entrypoint
├── gemini.py        # Vertex AI wrapper
├── telemetry.py     # Datadog metrics & logs
├── incidents.py     # Incident webhook handling
├── elevenlabs.py    # Voice alert generation
├── config.py        # Environment & settings
└── __init__.py

requirements.txt     # Python dependencies
Dockerfile          # Cloud Run container
deploy.sh           # Deployment script
README.md           # This file
DEMO.md             # Live demo guide
DATADOG_SETUP.md    # Datadog configuration
DEPLOYMENT.md       # Deployment instructions
```

## Cost Estimation

Approximate costs per 1K requests:
- Gemini 1.5 Flash: $0.25 input + $0.50 output per 1M tokens
- Datadog: Included in plan
- ElevenLabs: ~$0.30 per 1K characters
- Cloud Run: ~$0.10 per 1M requests

## License

MIT
