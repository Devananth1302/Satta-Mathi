"""
Configuration module for SATTAMATHI
Handles all configuration settings for RAG, LLM, and server setup
Updated: Multilingual support (Tamil, Hindi, Telugu, English)
"""

import os
from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    """Application settings with environment variable support"""
    
    # ========================
    # GROQ LLM Configuration
    # ========================
    groq_api_key: str = os.getenv("GROQ_API_KEY", "")
    llm_provider: str = os.getenv("LLM_PROVIDER", "groq")
    llm_model: str = os.getenv("LLM_MODEL", "llama-3.1-8b-instant")
    
    # 🌐 MULTILINGUAL CONFIGURATION
    # Languages supported: English (en), Tamil (ta), Hindi (hi), Telugu (te)
    supported_languages: List[str] = ["en", "ta", "hi", "te"]
    default_language: str = os.getenv("DEFAULT_LANGUAGE", "en")
    
    # Language-specific settings
    language_names: dict = {
        "en": "English",
        "ta": "தமிழ் (Tamil)",
        "hi": "हिंदी (Hindi)",
        "te": "తెలుగు (Telugu)"
    }
    
    # Language enforcement settings
    language_detection_threshold: float = 0.70  # 70% threshold for language detection
    enable_language_retry: bool = True  # Retry if wrong language detected
    language_retry_temperature: float = 0.1  # Very low temperature for forced output
    
    # Language-specific token limits
    language_max_tokens: dict = {
        "en": 2048,
        "ta": 2500,  # Tamil uses more tokens
        "hi": 2200,  # Hindi uses slightly more tokens
        "te": 2300   # Telugu similar to Hindi
    }
    
    # Language-specific temperature settings
    language_temperatures: dict = {
        "en": 0.5,   # Balanced for English
        "ta": 0.2,   # Low for Tamil (deterministic)
        "hi": 0.2,   # Low for Hindi (deterministic)
        "te": 0.2    # Low for Telugu (deterministic)
    }
    
    # ========================
    # RAG Configuration
    # ========================
    rag_enabled: bool = os.getenv("RAG_ENABLED", "true").lower() == "true"
    rag_type: str = os.getenv("RAG_TYPE", "chroma")
    chroma_persist_dir: str = os.getenv("CHROMA_PERSIST_DIR", "./data/chroma")
    embedding_model: str = os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
    
    # RAG settings
    rag_chunk_size: int = int(os.getenv("RAG_CHUNK_SIZE", "1000"))
    rag_chunk_overlap: int = int(os.getenv("RAG_CHUNK_OVERLAP", "100"))
    rag_default_limit: int = int(os.getenv("RAG_DEFAULT_LIMIT", "3"))
    rag_max_limit: int = int(os.getenv("RAG_MAX_LIMIT", "10"))
    
    # ========================
    # Server Configuration
    # ========================
    server_host: str = os.getenv("SERVER_HOST", "0.0.0.0")
    server_port: int = int(os.getenv("SERVER_PORT", "8000"))
    debug: bool = os.getenv("DEBUG", "true").lower() == "true"
    
    # ========================
    # CORS Configuration
    # ========================
    allowed_origins: List[str] = [
        "http://localhost:5173",
        "http://localhost:3000",
        "http://localhost:8000",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:8000",
        "https://localhost:5173",
        "https://localhost:3000",
    ]
    
    # ========================
    # Legal Service Configuration
    # ========================
    legal_service_enabled: bool = os.getenv("LEGAL_SERVICE_ENABLED", "true").lower() == "true"
    
    # ========================
    # Document Upload Configuration
    # ========================
    max_upload_size_mb: int = int(os.getenv("MAX_UPLOAD_SIZE_MB", "10"))
    allowed_file_types: List[str] = ["pdf", "txt", "docx"]
    upload_dir: str = os.getenv("UPLOAD_DIR", "./data/uploads")
    
    # ========================
    # API Configuration
    # ========================
    api_version: str = "1.0.0"
    api_title: str = "SATTAMATHI - Legal AI Assistant"
    api_description: str = "Multilingual legal analysis using RAG + LLM (English, Tamil, Hindi, Telugu)"
    
    # ========================
    # Logging Configuration
    # ========================
    log_level: str = os.getenv("LOG_LEVEL", "INFO")
    
    class Config:
        """Pydantic configuration"""
        env_file = ".env"
        case_sensitive = False
    
    def __init__(self, **data):
        """Initialize settings and validate critical configuration"""
        super().__init__(**data)
        self._validate_configuration()
    
    def _validate_configuration(self):
        """Validate critical configuration settings"""
        # Check GROQ API Key
        if not self.groq_api_key:
            raise ValueError("❌ GROQ_API_KEY not set. Please set it in .env or environment variables")
        
        # Validate default language
        if self.default_language not in self.supported_languages:
            raise ValueError(
                f"❌ DEFAULT_LANGUAGE '{self.default_language}' not in supported languages: {self.supported_languages}"
            )
        
        # Validate RAG directory
        if self.rag_enabled and not os.path.exists(self.chroma_persist_dir):
            os.makedirs(self.chroma_persist_dir, exist_ok=True)
        
        # Validate upload directory
        if not os.path.exists(self.upload_dir):
            os.makedirs(self.upload_dir, exist_ok=True)
    
    def get_language_max_tokens(self, language: str) -> int:
        """Get max tokens for a specific language"""
        return self.language_max_tokens.get(language, self.language_max_tokens["en"])
    
    def get_language_temperature(self, language: str) -> float:
        """Get temperature for a specific language"""
        return self.language_temperatures.get(language, self.language_temperatures["en"])
    
    def get_language_name(self, language_code: str) -> str:
        """Get native language name"""
        return self.language_names.get(language_code, language_code.upper())
    
    def is_language_supported(self, language_code: str) -> bool:
        """Check if a language is supported"""
        return language_code in self.supported_languages
    
    def get_all_language_info(self) -> dict:
        """Get all language information"""
        return {
            "supported": self.supported_languages,
            "names": self.language_names,
            "default": self.default_language,
            "total": len(self.supported_languages),
            "detection_threshold": self.language_detection_threshold,
            "retry_enabled": self.enable_language_retry
        }
    
    def to_dict(self) -> dict:
        """Convert settings to dictionary (excluding sensitive data)"""
        return {
            "api": {
                "version": self.api_version,
                "title": self.api_title,
                "description": self.api_description
            },
            "server": {
                "host": self.server_host,
                "port": self.server_port,
                "debug": self.debug
            },
            "llm": {
                "provider": self.llm_provider,
                "model": self.llm_model
            },
            "rag": {
                "enabled": self.rag_enabled,
                "type": self.rag_type if self.rag_enabled else "disabled",
                "embedding_model": self.embedding_model if self.rag_enabled else "N/A"
            },
            "languages": self.get_all_language_info(),
            "services": {
                "legal_service": self.legal_service_enabled
            }
        }


# Initialize settings instance
settings = Settings()


# ========================
# Print Configuration Summary (Development)
# ========================
if settings.debug:
    print("\n" + "=" * 60)
    print("⚙️  SATTAMATHI Configuration Loaded")
    print("=" * 60)
    print(f"🌐 Languages Supported: {', '.join(settings.language_names.values())}")
    print(f"   Default Language: {settings.get_language_name(settings.default_language)}")
    print(f"   Detection Threshold: {settings.language_detection_threshold * 100:.0f}%")
    print(f"\n🤖 LLM Configuration:")
    print(f"   Provider: {settings.llm_provider.upper()}")
    print(f"   Model: {settings.llm_model}")
    print(f"\n📚 RAG Configuration:")
    print(f"   Enabled: {settings.rag_enabled}")
    if settings.rag_enabled:
        print(f"   Type: {settings.rag_type}")
        print(f"   Persist Dir: {settings.chroma_persist_dir}")
        print(f"   Embedding Model: {settings.embedding_model}")
    print(f"\n🔧 Server Configuration:")
    print(f"   Host: {settings.server_host}")
    print(f"   Port: {settings.server_port}")
    print(f"   Debug Mode: {settings.debug}")
    print(f"\n📄 File Upload Configuration:")
    print(f"   Max Size: {settings.max_upload_size_mb} MB")
    print(f"   Upload Dir: {settings.upload_dir}")
    print("=" * 60 + "\n")
