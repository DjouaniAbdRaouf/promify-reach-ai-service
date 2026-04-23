"""
Multi-LLM Factory for supporting different AI providers
Supports: OpenAI, DeepSeek, Anthropic, Local models (Ollama), Free APIs
"""

import os
from typing import Dict, Optional
from dotenv import load_dotenv

load_dotenv()

class LLMProvider:
    OPENAI = "openai"
    DEEPSEEK = "deepseek"
    ANTHROPIC = "anthropic"
    OLLAMA = "ollama"
    GROQ = "groq"
    HUGGINGFACE = "huggingface"

class LLMConfig:
    def __init__(self, provider: str = LLMProvider.OPENAI):
        self.provider = provider
        self.api_key = self._get_api_key(provider)
        self.base_url = self._get_base_url(provider)
        self.model = self._get_model(provider)
        
    def _get_api_key(self, provider: str) -> str:
        keys = {
            LLMProvider.OPENAI: os.getenv("OPENAI_API_KEY", ""),
            LLMProvider.DEEPSEEK: os.getenv("DEEPSEEK_API_KEY", ""),
            LLMProvider.ANTHROPIC: os.getenv("ANTHROPIC_API_KEY", ""),
            LLMProvider.OLLAMA: "",  # No API key needed for local
            LLMProvider.GROQ: os.getenv("GROQ_API_KEY", ""),
            LLMProvider.HUGGINGFACE: os.getenv("HUGGINGFACE_API_KEY", "")
        }
        return keys.get(provider, "")
    
    def _get_base_url(self, provider: str) -> Optional[str]:
        urls = {
            LLMProvider.OPENAI: None,  # Uses default
            LLMProvider.DEEPSEEK: "https://api.deepseek.com/v1",
            LLMProvider.ANTHROPIC: None,  # Uses default
            LLMProvider.OLLAMA: os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1"),
            LLMProvider.GROQ: "https://api.groq.com/openai/v1",
            LLMProvider.HUGGINGFACE: None  # Uses different client
        }
        return urls.get(provider)
    
    def _get_model(self, provider: str) -> str:
        models = {
            LLMProvider.OPENAI: os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
            LLMProvider.DEEPSEEK: os.getenv("DEEPSEEK_MODEL", "deepseek-chat"),
            LLMProvider.ANTHROPIC: os.getenv("ANTHROPIC_MODEL", "claude-3-haiku-20240307"),
            LLMProvider.OLLAMA: os.getenv("OLLAMA_MODEL", "llama2"),
            LLMProvider.GROQ: os.getenv("GROQ_MODEL", "llama3-8b-8192"),
            LLMProvider.HUGGINGFACE: os.getenv("HUGGINGFACE_MODEL", "gpt2")
        }
        return models.get(provider, "gpt-4o-mini")

def create_llm_client(provider: str = None):
    """
    Factory function to create LLM client based on provider
    """
    if provider is None:
        provider = os.getenv("LLM_PROVIDER", LLMProvider.OPENAI)
    
    config = LLMConfig(provider)
    
    if provider == LLMProvider.OPENAI:
        from openai import OpenAI
        return OpenAI(api_key=config.api_key), config
    
    elif provider == LLMProvider.DEEPSEEK:
        from openai import OpenAI
        return OpenAI(api_key=config.api_key, base_url=config.base_url), config
    
    elif provider == LLMProvider.ANTHROPIC:
        from anthropic import Anthropic
        return Anthropic(api_key=config.api_key), config
    
    elif provider == LLMProvider.OLLAMA:
        from openai import OpenAI
        return OpenAI(api_key="not-needed", base_url=config.base_url), config
    
    elif provider == LLMProvider.GROQ:
        from openai import OpenAI
        return OpenAI(api_key=config.api_key, base_url=config.base_url), config
    
    elif provider == LLMProvider.HUGGINGFACE:
        from transformers import AutoModelForCausalLM, AutoTokenizer
        model_name = config.model
        tokenizer = AutoTokenizer.from_pretrained(model_name)
        model = AutoModelForCausalLM.from_pretrained(model_name)
        return {"model": model, "tokenizer": tokenizer}, config
    
    else:
        raise ValueError(f"Unsupported LLM provider: {provider}")

# Convenience functions for common providers
def get_openai_client():
    return create_llm_client(LLMProvider.OPENAI)

def get_deepseek_client():
    return create_llm_client(LLMProvider.DEEPSEEK)

def get_ollama_client():
    return create_llm_client(LLMProvider.OLLAMA)

def get_groq_client():
    return create_llm_client(LLMProvider.GROQ)