# Datadog Configuration

## Detection Rules

### 1. Hallucination Risk Monitor

**Name:** LLM Hallucination Spike

**Query:**
```
avg(last_2m):avg:llm.response.confidence{service:llm-blackbox-radar} < 0.6
```

**Alert Conditions:**
- Alert threshold: < 0.6
- Warning threshold: < 0.7

**Notification:**
```
{{#is_alert}}
LLM confidence dropped to {{value}}

Prompt version: {{prompt_version.name}}
Model: {{model.name}}

Recommended action: Rollback prompt or switch model
{{/is_alert}}

Webhook: https://YOUR-SERVICE-URL/incident
```

### 2. Cost Anomaly Monitor

**Name:** LLM Cost Anomaly

**Query:**
```
anomalies(avg:llm.cost.usd{service:llm-blackbox-radar}, 'basic', 2, direction='above')
```

**Alert Conditions:**
- Anomaly detection: Basic, 2 deviations above

**Notification:**
```
{{#is_alert}}
LLM costs are {{value}}x higher than normal

Model: {{model.name}}
Tokens: {{llm.tokens.output.last}}

Recommended action: Switch to gemini-1.5-flash or reduce max_tokens
{{/is_alert}}

Webhook: https://YOUR-SERVICE-URL/incident
```

### 3. Latency SLA Monitor

**Name:** LLM Latency Breach

**Query:**
```
p95:llm.request.latency_ms{service:llm-blackbox-radar} > 2000
```

**Alert Conditions:**
- Alert threshold: > 2000ms
- Warning threshold: > 1500ms

**Notification:**
```
{{#is_alert}}
LLM p95 latency: {{value}}ms (SLA: 2000ms)

Model: {{model.name}}

Recommended action: Switch to gemini-1.5-flash or implement caching
{{/is_alert}}

Webhook: https://YOUR-SERVICE-URL/incident
```

## Webhook Configuration

In each monitor, add webhook integration:

**URL:** `https://YOUR-SERVICE-URL/incident`

**Payload:**
```json
{
  "title": "$EVENT_TITLE",
  "body": "$EVENT_MSG",
  "tags": "$TAGS",
  "severity": "$ALERT_TYPE",
  "alert_type": "$ALERT_TYPE"
}
```

**Headers:**
```
Content-Type: application/json
```



## Dashboard Configuration

Create a custom Datadog dashboard with these widgets:

### 1. LLM Request Latency (Timeseries)
```
avg:llm.request.latency_ms{service:llm-blackbox-radar} by {prompt_version}
```

### 2. Confidence Score (Gauge)
```
avg:llm.response.confidence{service:llm-blackbox-radar}
```
- Green: > 0.8
- Yellow: 0.6 - 0.8
- Red: < 0.6

### 3. Cost Tracking (Timeseries)
```
sum:llm.cost.usd{service:llm-blackbox-radar}.as_count()
```

### 4. Token Usage (Stacked Area)
```
avg:llm.tokens.input{service:llm-blackbox-radar}
avg:llm.tokens.output{service:llm-blackbox-radar}
```

### 5. Request Rate (Query Value)
```
sum:llm.requests.total{service:llm-blackbox-radar}.as_rate()
```

### 6. Safety Flags (Timeseries)
```
sum:llm.safety.flag{service:llm-blackbox-radar}
```

### 7. Model Distribution (Pie Chart)
```
sum:llm.requests.total{service:llm-blackbox-radar} by {model}
```

### 8. Prompt Version Performance (Table)
```
avg:llm.response.confidence{service:llm-blackbox-radar} by {prompt_version}
avg:llm.request.latency_ms{service:llm-blackbox-radar} by {prompt_version}
avg:llm.cost.usd{service:llm-blackbox-radar} by {prompt_version}
```

## APM Configuration

Enable APM tracing by adding to Cloud Run environment:

```bash
DD_TRACE_ENABLED=true
DD_LOGS_INJECTION=true
DD_PROFILING_ENABLED=true
```

## Log Pipeline

Create log pipeline in Datadog:

**Filter:** `service:llm-blackbox-radar`

**Processors:**
1. Grok Parser for structured logs
2. Date Remapper for timestamp
3. Status Remapper for log level
4. Service Remapper

## Incident Management

### Incident Response Workflow

1. Monitor triggers → Incident created
2. Webhook hits Cloud Run `/incident`
3. Gemini generates summary
4. ElevenLabs creates voice alert
5. Datadog event logged
6. On-call engineer notified

### Incident Postmortem Template

```markdown
# LLM Incident Postmortem

## Summary
[Gemini-generated summary]

## Timeline
- Detection: [timestamp]
- Alert sent: [timestamp]
- Resolution: [timestamp]

## Root Cause
- Prompt version: [version]
- Model: [model]
- Confidence: [score]

## Impact
- Requests affected: [count]
- Cost impact: $[amount]
- Duration: [minutes]

## Remediation
[Suggested action from system]

## Prevention
- [ ] Update prompt version
- [ ] Adjust confidence thresholds
- [ ] Add integration tests
```

## SLO Configuration

Define Service Level Objectives:

### Availability SLO
- Target: 99.9% uptime
- Error budget: 43 minutes/month

### Latency SLO
- Target: p95 < 2000ms
- Error budget: 5% of requests

### Confidence SLO
- Target: avg confidence > 0.75
- Error budget: 10% of requests

## Alert Routing

Configure notification channels:

1. **Critical (Hallucination):** PagerDuty + Slack + Voice
2. **High (Cost Anomaly):** Slack + Email
3. **Medium (Latency):** Slack
4. **Low (Info):** Email only
