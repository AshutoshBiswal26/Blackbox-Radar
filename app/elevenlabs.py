"""
ElevenLabs voice alert generation
"""
import logging
import requests
from typing import Optional
from app.config import config

logger = logging.getLogger(__name__)


class ElevenLabsVoice:
    """Generate voice alerts using ElevenLabs API"""
    
    def __init__(self):
        self.api_key = config.ELEVENLABS_API_KEY
        self.voice_id = config.ELEVENLABS_VOICE_ID
        self.base_url = "https://api.elevenlabs.io/v1"
    
    def generate_voice_alert(self, text: str) -> Optional[bytes]:
        """
        Convert incident summary text to speech
        
        Returns:
            Audio bytes (MP3 format) or None on failure
        """
        if not self.api_key:
            logger.warning("ElevenLabs API key not configured")
            return None
        
        url = f"{self.base_url}/text-to-speech/{self.voice_id}"
        
        headers = {
            "Accept": "audio/mpeg",
            "Content-Type": "application/json",
            "xi-api-key": self.api_key
        }
        
        payload = {
            "text": text,
            "model_id": "eleven_monolingual_v1",
            "voice_settings": {
                "stability": 0.5,
                "similarity_boost": 0.75
            }
        }
        
        try:
            response = requests.post(url, json=payload, headers=headers, timeout=30)
            response.raise_for_status()
            
            audio_bytes = response.content
            logger.info(f"Voice alert generated: {len(audio_bytes)} bytes")
            return audio_bytes
            
        except requests.exceptions.RequestException as e:
            logger.error(f"ElevenLabs API request failed: {e}")
            return None
        except Exception as e:
            logger.error(f"Voice generation failed: {e}")
            return None


# Global ElevenLabs instance
elevenlabs = ElevenLabsVoice()
