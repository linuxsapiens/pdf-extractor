"""
Configuration for the PDF extraction API
"""

import os
from typing import Dict, Any

class Config:
    """Application configuration"""
    
    # Server configuration
    HOST: str = os.getenv("HOST", "0.0.0.0")
    PORT: int = int(os.getenv("PORT", "8000"))
    DEBUG: bool = os.getenv("DEBUG", "False").lower() == "true"
    
    # File configuration
    MAX_FILE_SIZE: int = int(os.getenv("MAX_FILE_SIZE", "50"))  # MB
    ALLOWED_EXTENSIONS: set = {".pdf"}
    
    # Extraction configuration
    EXTRACT_TEXT: bool = os.getenv("EXTRACT_TEXT", "True").lower() == "true"
    EXTRACT_FORMS: bool = os.getenv("EXTRACT_FORMS", "True").lower() == "true"
    EXTRACT_METADATA: bool = os.getenv("EXTRACT_METADATA", "True").lower() == "true"
    
    # Logging configuration
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    LOG_FORMAT: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    
    # Security configuration
    CORS_ORIGINS: list = os.getenv("CORS_ORIGINS", "*").split(",")
    
    # Rate limiting configuration (optional)
    RATE_LIMIT_ENABLED: bool = os.getenv("RATE_LIMIT_ENABLED", "False").lower() == "true"
    RATE_LIMIT_REQUESTS: int = int(os.getenv("RATE_LIMIT_REQUESTS", "100"))
    RATE_LIMIT_WINDOW: int = int(os.getenv("RATE_LIMIT_WINDOW", "3600"))  # seconds
    
    @classmethod
    def get_settings(cls) -> Dict[str, Any]:
        """Returns all configurations as a dictionary"""
        return {
            "host": cls.HOST,
            "port": cls.PORT,
            "debug": cls.DEBUG,
            "max_file_size_mb": cls.MAX_FILE_SIZE,
            "allowed_extensions": list(cls.ALLOWED_EXTENSIONS),
            "extract_text": cls.EXTRACT_TEXT,
            "extract_forms": cls.EXTRACT_FORMS,
            "extract_metadata": cls.EXTRACT_METADATA,
            "log_level": cls.LOG_LEVEL,
            "cors_origins": cls.CORS_ORIGINS,
            "rate_limit_enabled": cls.RATE_LIMIT_ENABLED,
            "rate_limit_requests": cls.RATE_LIMIT_REQUESTS,
            "rate_limit_window": cls.RATE_LIMIT_WINDOW
        }

# Development configuration
class DevelopmentConfig(Config):
    DEBUG = True
    LOG_LEVEL = "DEBUG"

# Production configuration
class ProductionConfig(Config):
    DEBUG = False
    LOG_LEVEL = "WARNING"
    RATE_LIMIT_ENABLED = True

# Testing configuration
class TestingConfig(Config):
    DEBUG = True
    LOG_LEVEL = "DEBUG"
    MAX_FILE_SIZE = 10  # Smaller MB for testing

# Select configuration based on environment
def get_config():
    """Returns the appropriate configuration based on the environment"""
    env = os.getenv("ENVIRONMENT", "development").lower()
    
    if env == "production":
        return ProductionConfig
    elif env == "testing":
        return TestingConfig
    else:
        return DevelopmentConfig 