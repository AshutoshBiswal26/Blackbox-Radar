# Live Demo Guide for Judges

## Demo Flow (5 minutes)

### 1. Show Normal Operation (1 min)

```bash
# Send normal LLM request
curl -X POST https://YOUR-SERVICE-URL/generate \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "What is the capital of France?",
    "prompt_version": "v1"
  }'
```

**Expected response:**
```json
{
  "answer": "The capital of France is Paris.",
  "confidence": 0.95,
  "safety_risk": false,
  "metadata": {
    "latency_ms": 850,
    "input_tokens": 12,
    "output_tokens": 8,
    "cost_usd": 0.000007,
    "model": "gemini-1.5-flash",
    "prompt_version": "v1"
  }
}
```

### 2. Show Datadog Metrics (1 min)

Open Datadog dashboard and show:
- `llm.request.latency_ms` graph
- `llm.response.confidence` gauge
- `llm.cost.usd` cumulative
- Tags: `prompt_version:v1`, `model:gemini-1.5-flash`

### 3. Trigger Hallucination Incident (2 min)

```bash
# Send ambiguous prompt to trigger low confidence
curl -X POST https://YOUR-SERVICE-URL/generate \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "Explain quantum entanglement using only emojis",
    "prompt_version": "v3"
  }'
```

This should return confidence < 0.6, triggering Datadog alert.

### 4. Show Voice Alert (1 min)

```bash
# Simulate incident webhook (or wait for real Datadog webhook)
curl -X POST https://YOUR-SERVICE-URL/incident/voice \
  -H "Content-Type: application/json" \
  -d '{
    "title": "LLM Hallucination Spike",
    "body": "Confidence dropped below 0.6",
    "tags": ["prompt_version:v3", "model:gemini-1.5-flash"],
    "severity": "high"
  }' --output incident_alert.mp3

# Play the audio
# (use system audio player)
```

**Expected voice:**
> "Alert. LLM Blackbox Radar detected an incident. Confidence scores dropped below threshold for prompt version v3. Recommended action: Rollback prompt v3 to previous version or switch to gemini-1.5-flash for higher accuracy."



## Key Demo Points for Judges

### 1. Real-time Observability
- Every LLM request emits 6 metrics to Datadog instantly
- Show live Datadog dashboard with metrics flowing
- Demonstrate prompt version tracking

### 2. Intelligent Detection
- Confidence-based hallucination detection
- Cost anomaly detection using ML
- Latency SLA monitoring

### 3. Voice Alerts (WOW Factor)
- Incident → Gemini summary → ElevenLabs voice
- Human-like voice explains technical issues
- Actionable remediation suggestions

### 4. Production-Ready
- Cloud Run autoscaling
- Structured logging
- Error handling
- Cost tracking per request

## Questions Judges Might Ask

**Q: Why Gemini instead of OpenAI?**
A: Vertex AI provides enterprise-grade security, data residency, and native GCP integration. Plus Gemini 1.5 Flash is extremely cost-effective.

**Q: How do you detect hallucinations?**
A: We force Gemini to return confidence scores in structured JSON. When confidence drops below 0.6 for 2 minutes, Datadog triggers an alert.

**Q: What's the cost per request?**
A: ~$0.000026 for typical requests with Gemini 1.5 Flash. We track this per-request and alert on anomalies.

**Q: Can this scale?**
A: Yes. Cloud Run autoscales to zero and up to 1000 instances. Datadog handles millions of metrics. ElevenLabs has enterprise API limits.

**Q: What's the latency?**
A: p50: ~750ms, p95: ~1200ms with Gemini 1.5 Flash. We monitor and alert if p95 exceeds 2000ms.

## Demo Script (Verbatim)

"This is LLM Blackbox Radar - a production-grade observability system for AI applications.

Watch what happens when I send a prompt. [Send request] The system calls Gemini, extracts confidence scores, calculates cost, and emits 6 metrics to Datadog - all in under a second.

Now let me show you the Datadog dashboard. [Show dashboard] You can see latency, confidence, cost, and token usage in real-time, tagged by prompt version and model.

Here's where it gets interesting. [Send low-confidence prompt] This ambiguous prompt triggers low confidence. When confidence drops below 0.6, Datadog fires an incident webhook back to our service.

The system then uses Gemini to summarize the incident for humans, and ElevenLabs converts it to voice. [Play audio]

The voice alert tells engineers exactly what went wrong, which prompt version caused it, and recommends a fix - like rolling back the prompt or switching models.

This is production-ready. It runs on Cloud Run, scales automatically, tracks costs per request, and provides end-to-end observability for LLM systems. All in a single service."

## Setup Before Demo

1. Deploy to Cloud Run
2. Configure Datadog monitors with webhooks
3. Test all endpoints
4. Prepare Datadog dashboard
5. Have audio player ready
6. Set PROMPT_VERSION=v3 for one deployment to trigger alerts
