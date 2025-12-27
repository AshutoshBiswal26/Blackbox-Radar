"""
Incident webhook handling and voice alert orchestration
"""
import logging
from typing import Dict, Any
from fastapi import HTTPException
from app.gemini import gemini
from app.elevenlabs import elevenlabs
from app.telemetry import telemetry

logger = logging.getLogger(__name__)


class IncidentHandler:
    """Handles Datadog incident webhooks and generates voice alerts"""
    
    def process_incident(self, incident_payload: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process Datadog incident webhook
        
        Flow:
        1. Parse incident data
        2. Use Gemini to summarize for humans
        3. Generate voice alert via ElevenLabs
        4. Return response with audio
        """
        try:
            # Extract incident details
            incident_title = incident_payload.get("title", "Unknown Incident")
            incident_body = incident_payload.get("body", "")
            incident_tags = incident_payload.get("tags", [])
            
            logger.info(f"Processing incident: {incident_title}")
            
            # Build structured incident data
            incident_data = {
                "title": incident_title,
                "body": incident_body,
                "tags": incident_tags,
                "severity": incident_payload.get("severity", "unknown"),
                "alert_type": incident_payload.get("alert_type", "unknown")
            }
            
            # Extract LLM-specific context from tags
            prompt_version = self._extract_tag_value(incident_tags, "prompt_version")
            model = self._extract_tag_value(incident_tags, "model")
            
            if prompt_version:
                incident_data["prompt_version"] = prompt_version
            if model:
                incident_data["model"] = model
            
            # Add remediation suggestions based on incident type
            incident_data["suggested_remediation"] = self._suggest_remediation(
                incident_title, prompt_version, model
            )
            
            # Use Gemini to create human-readable summary
            summary = gemini.summarize_incident(incident_data)
            
            # Prepend alert prefix for voice
            voice_text = f"Alert. LLM Blackbox Radar detected an incident. {summary}"
            
            # Generate voice alert
            audio_bytes = elevenlabs.generate_voice_alert(voice_text)
            
            # Emit Datadog event
            telemetry.emit_incident_event(
                title=f"Voice Alert Generated: {incident_title}",
                text=f"Summary: {summary}",
                alert_type="info",
                tags=incident_tags
            )
            
            return {
                "status": "processed",
                "incident_title": incident_title,
                "summary": summary,
                "voice_text": voice_text,
                "audio_generated": audio_bytes is not None,
                "audio_size_bytes": len(audio_bytes) if audio_bytes else 0,
                "remediation": incident_data.get("suggested_remediation")
            }
            
        except Exception as e:
            logger.error(f"Incident processing failed: {e}")
            raise HTTPException(status_code=500, detail=f"Incident processing failed: {str(e)}")
    
    def _extract_tag_value(self, tags: list, key: str) -> str:
        """Extract value from Datadog tags (format: key:value)"""
        for tag in tags:
            if tag.startswith(f"{key}:"):
                return tag.split(":", 1)[1]
        return ""
    
    def _suggest_remediation(
        self,
        incident_title: str,
        prompt_version: str,
        model: str
    ) -> str:
        """Generate remediation suggestion based on incident type"""
        title_lower = incident_title.lower()
        
        if "hallucination" in title_lower or "confidence" in title_lower:
            if prompt_version:
                return f"Rollback prompt {prompt_version} to previous version or switch to gemini-1.5-flash for higher accuracy"
            return "Review prompt engineering or switch to gemini-1.5-pro for better accuracy"
        
        elif "cost" in title_lower:
            return "Switch to gemini-1.5-flash or reduce max_tokens to control costs"
        
        elif "latency" in title_lower:
            if "flash" not in model.lower():
                return "Switch to gemini-1.5-flash for faster responses"
            return "Reduce max_tokens or implement response caching"
        
        else:
            return "Review Datadog metrics and logs for root cause analysis"


# Global incident handler instance
incident_handler = IncidentHandler()
