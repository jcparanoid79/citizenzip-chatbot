import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # Application settings
    app_name: str = "Citizen Chatbot API"
    app_version: str = "1.0.0"
    debug: bool = False
    
    # Database settings
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///./citizen_chatbot.db")
    
    # API settings
    api_prefix: str = "/api/v1"
    allowed_origins: list = ["*"]
    
    # Authentication settings
    secret_key: str = os.getenv("SECRET_KEY", "your-secret-key-change-in-production")
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    
    # Google API settings
    google_api_key: str = os.getenv("GOOGLE_API_KEY", "")
    
    # Model settings
    model_name: str = "gemini-2.0-flash-exp"
    
    # Redis settings
    redis_url: str = os.getenv("REDIS_URL", "redis://localhost:6379")
    
    class Config:
        env_file = ".env"

settings = Settings()