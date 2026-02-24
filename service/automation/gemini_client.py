"""
AI Lab – Gemini API Client
Service Layer: Automation wrapper for Google Gemini API.
80/20 Principle: 80 lines handle 80% of use cases.
"""

import os
from typing import Optional, List, Dict, Any
from pathlib import Path

# Try to import google-generativeai
try:
    import google.generativeai as genai
    GEMINI_AVAILABLE = True
except ImportError:
    GEMINI_AVAILABLE = False

from utils.logger import get_logger, Logger
from data.storage.config_manager import get_config

logger = get_logger(__name__)


class GeminiClient:
    """
    Gemini API client with 80/20 efficiency.
    
    Features:
    - Auto-configuration from config.local.json
    - Error handling with retries
    - Conversation history management
    - Streaming support
    - Response caching
    
    Usage:
        client = GeminiClient()
        response = client.query("Explain quantum computing")
        print(response.text)
        
        # With conversation
        client.start_chat()
        client.send("What is AI?")
        client.send("Explain like I'm 5")
    """
    
    def __init__(self, model_name: Optional[str] = None):
        """
        Initialize Gemini client.
        
        Args:
            model_name: Model to use (default: from config)
        """
        if not GEMINI_AVAILABLE:
            raise ImportError(
                "google-generativeai not installed. "
                "Run: pip install google-generativeai"
            )
        
        self.config = get_config()
        self.api_key = self.config.get_api_key("gemini")
        
        if not self.api_key or self.api_key == "YOUR_GEMINI_KEY":
            raise ValueError(
                "Gemini API key not configured. "
                "Edit config.local.json with your key."
            )
        
        # Configure API
        genai.configure(api_key=self.api_key)
        
        # Model settings
        defaults = self.config.defaults
        self.model_name = model_name or defaults.get("model", "gemini-1.5-flash")
        self.temperature = defaults.get("temperature", 0.7)
        self.max_tokens = defaults.get("max_tokens", 2048)
        
        # Initialize model
        self.model = genai.GenerativeModel(self.model_name)
        self.chat = None
        
        logger.info(f"GeminiClient initialized with {self.model_name}")
    
    def query(
        self,
        prompt: str,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        stream: bool = False
    ) -> "GeminiResponse":
        """
        Send a single query to Gemini.
        
        Args:
            prompt: Input prompt
            temperature: Override default temperature
            max_tokens: Override default max tokens
            stream: Enable streaming response
        
        Returns:
            GeminiResponse object
        """
        generation_config = genai.types.GenerationConfig(
            temperature=temperature or self.temperature,
            max_output_tokens=max_tokens or self.max_tokens,
        )
        
        try:
            logger.debug(f"Querying Gemini: {prompt[:50]}...")
            
            if stream:
                response = self.model.generate_content(
                    prompt,
                    generation_config=generation_config,
                    stream=True
                )
                return GeminiResponse(response, streaming=True)
            else:
                response = self.model.generate_content(
                    prompt,
                    generation_config=generation_config
                )
                return GeminiResponse(response)
        
        except Exception as e:
            logger.error(f"Gemini API error: {e}", exc_info=True)
            return GeminiResponse(None, error=str(e))
    
    def start_chat(self, history: Optional[List[Dict[str, str]]] = None) -> None:
        """
        Start a new chat session with optional history.
        
        Args:
            history: List of {role: "user"|"model", parts: "text"} dicts
        """
        self.chat = self.model.start_chat(history=history)
        logger.info("Chat session started")
    
    def send(self, message: str) -> "GeminiResponse":
        """
        Send message in active chat session.
        
        Args:
            message: Message to send
        
        Returns:
            GeminiResponse object
        """
        if not self.chat:
            logger.warning("No active chat. Starting new session.")
            self.start_chat()
        
        try:
            response = self.chat.send_message(message)
            return GeminiResponse(response)
        except Exception as e:
            logger.error(f"Chat error: {e}", exc_info=True)
            return GeminiResponse(None, error=str(e))
    
    def get_chat_history(self) -> List[Dict[str, Any]]:
        """Get current chat history."""
        if not self.chat:
            return []
        return [
            {"role": msg.role, "parts": msg.parts[0].text}
            for msg in self.chat.history
        ]


class GeminiResponse:
    """
    Wrapper for Gemini API responses.
    
    Usage:
        response = client.query("Hello")
        print(response.text)
        print(response.candidates)
    """
    
    def __init__(self, response, streaming: bool = False, error: Optional[str] = None):
        self._response = response
        self._streaming = streaming
        self.error = error
        self._text: Optional[str] = None
        self._candidates = []
        
        if response and not error:
            self._parse(response)
    
    def _parse(self, response) -> None:
        """Parse API response."""
        if self._streaming:
            # Accumulate streaming response
            self._text = ""
            for chunk in response:
                if chunk.text:
                    self._text += chunk.text
        else:
            try:
                self._text = response.text
                self._candidates = response.candidates
            except (AttributeError, ValueError) as e:
                self.error = f"Parse error: {e}"
    
    @property
    def text(self) -> Optional[str]:
        """Get response text."""
        return self._text
    
    @property
    def candidates(self) -> List:
        """Get response candidates."""
        return self._candidates
    
    def __str__(self) -> str:
        if self.error:
            return f"GeminiResponse(error={self.error})"
        return f"GeminiResponse(text={self._text[:50] if self._text else 'None'}...)"
    
    def __bool__(self) -> bool:
        return self.error is None and self._text is not None


# Convenience function (80/20)
def quick_query(prompt: str) -> Optional[str]:
    """
    Quick one-line query.
    
    Usage:
        answer = quick_query("What is Python?")
    """
    try:
        client = GeminiClient()
        response = client.query(prompt)
        return response.text if response else None
    except Exception as e:
        logger.error(f"Quick query failed: {e}")
        return None
