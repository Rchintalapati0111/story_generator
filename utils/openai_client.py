"""
OpenAI API client with error handling and configuration.
"""

import os
import logging
from typing import Optional
from openai import OpenAI
from openai import APIError, RateLimitError, AuthenticationError, OpenAIError

logger = logging.getLogger(__name__)


class OpenAIClient:
    """OpenAI API client with error handling and rate limiting."""
    
    def __init__(self, api_key: Optional[str] = None, model: str = "gpt-3.5-turbo"):
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError(
                "OpenAI API key not found. Set OPENAI_API_KEY environment variable "
                "or pass api_key parameter."
            )
        
        self.client = OpenAI(api_key=self.api_key)
        self.model = model
    
    def call_model(self, prompt: str, max_tokens: int = 2000, temperature: float = 0.7, system: str = None) -> str:
        """
        Call the OpenAI model with proper error handling.
        """
        if not prompt or not prompt.strip():
            raise ValueError("Prompt cannot be empty")
        if not 0 <= temperature <= 1:
            raise ValueError("Temperature must be between 0 and 1")
        if max_tokens <= 0:
            raise ValueError("max_tokens must be positive")
        
        try:
            messages = []
            if system and system.strip():
                messages.append({"role": "system", "content": system.strip()})
            messages.append({"role": "user", "content": prompt})
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                max_tokens=max_tokens,
                temperature=temperature,
            )
            
            if not response.choices:
                raise OpenAIError("No response choices returned from API")
                
            content = response.choices[0].message.content
            if not content:
                raise OpenAIError("Empty content returned from API")
                
            return content.strip()
            
        except RateLimitError as e:
            logger.error(f"OpenAI rate limit exceeded: {e}")
            raise OpenAIError("Rate limit exceeded. Please try again in a moment.") from e
        except AuthenticationError as e:
            logger.error(f"OpenAI authentication failed: {e}")
            raise OpenAIError("Authentication failed. Please check your API key.") from e
        except APIError as e:
            logger.error(f"OpenAI API error: {e}")
            raise OpenAIError(f"API error: {e}") from e
        except Exception as e:
            logger.error(f"Unexpected error calling OpenAI: {e}")
            raise OpenAIError(f"Unexpected error: {e}") from e
