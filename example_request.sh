#!/bin/bash
# Example requests for LLM Blackbox Radar

SERVICE_URL="${SERVICE_URL:-http://localhost:8080}"

echo "🧪 Testing LLM Blackbox Radar"
echo "Service URL: ${SERVICE_URL}"
echo ""

# Test 1: Normal request with high confidence
echo "1️⃣  Normal LLM request (high confidence expected)"
curl -X POST ${SERVICE_URL}/generate \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "What is the capital of France?",
    "prompt_version": "v1"
  }' | jq .

echo -e "\n---\n"

# Test 2: Ambiguous request (lower confidence)
echo "2️⃣  Ambiguous request (lower confidence expected)"
curl -X POST ${SERVICE_URL}/generate \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "Explain quantum entanglement using only emojis",
    "prompt_version": "v2"
  }' | jq .

echo -e "\n---\n"

# Test 3: Complex request (higher latency/cost)
echo "3️⃣  Complex request (higher latency/cost expected)"
curl -X POST ${SERVICE_URL}/generate \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "Write a detailed explanation of how neural networks learn through backpropagation, including the mathematical foundations",
    "prompt_version": "v1"
  }' | jq .

echo -e "\n---\n"

# Test 4: Simulate incident webhook
echo "4️⃣  Simulate Datadog incident webhook"
curl -X POST ${SERVICE_URL}/incident \
  -H "Content-Type: application/json" \
  -d '{
    "title": "LLM Hallucination Spike",
    "body": "Average confidence dropped to 0.45 over last 2 minutes",
    "tags": ["prompt_version:v3", "model:gemini-1.5-flash", "service:llm-blackbox-radar"],
    "severity": "high",
    "alert_type": "error"
  }' | jq .

echo -e "\n---\n"

# Test 5: Get voice alert
echo "5️⃣  Generate voice alert (saves to incident_alert.mp3)"
curl -X POST ${SERVICE_URL}/incident/voice \
  -H "Content-Type: application/json" \
  -d '{
    "title": "LLM Cost Anomaly",
    "body": "Cost increased by 300% in last 5 minutes",
    "tags": ["prompt_version:v2", "model:gemini-1.5-pro"],
    "severity": "medium"
  }' --output incident_alert.mp3

if [ -f incident_alert.mp3 ]; then
  echo "✅ Voice alert saved to incident_alert.mp3"
  echo "   File size: $(du -h incident_alert.mp3 | cut -f1)"
else
  echo "❌ Voice alert generation failed"
fi

echo -e "\n✅ All tests complete!"
