"""
Application Configuration
Loads settings from .env file using pydantic-settings
"""

from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Literal, Optional


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables
    All values must be provided via .env file or environment
    """
    
    # Azure Cosmos DB (SQL API)
    COSMOS_ENDPOINT: str
    COSMOS_KEY: str
    COSMOS_DATABASE: str = "procurement"
    
    # Azure Cosmos DB MongoDB API (for AGNO Agents)
    # If not provided, will be derived from COSMOS_ENDPOINT
    COSMOS_MONGODB_HOST: Optional[str] = None
    COSMOS_CONTAINER_BankingDetails: str = "BankingDetails"
    COSMOS_CONTAINER_Businessdetails: str = "Businessdetails"
    COSMOS_CONTAINER_ComplianceCertifications: str = "ComplianceCertifications"
    COSMOS_CONTAINER_ContactDetails: str = "ContactDetails"
    COSMOS_CONTAINER_Vendordetails: str = "Vendordetails"
    COSMOS_CONTAINER_OTPs: str = "OTPs"
    COSMOS_CONTAINER_Followups: str = "Followups"
    COSMOS_CONTAINER_ValidationResults: str = "ValidationResults"
    
    # Azure OpenAI
    AZURE_OPENAI_ENDPOINT: str
    AZURE_OPENAI_KEY: str
    AZURE_OPENAI_DEPLOYMENT_GPT4: str = "gpt-4o-mini"
    AZURE_OPENAI_API_VERSION: str = "2024-08-01-preview"
    
    # Azure Document Intelligence
    AZURE_DOC_INTEL_ENDPOINT: str
    AZURE_DOC_INTEL_KEY: str
    
    # Azure Blob Storage
    AZURE_STORAGE_CONNECTION_STRING: str
    AZURE_STORAGE_CONTAINER_DOCUMENTS: str = "documentloading"
    AZURE_STORAGE_CONTAINER_VENDORS: str = "vendor-reports"
    
    # SMTP Email Configuration
    SMTP_SERVER: str = "mail.smtp2go.com"
    SMTP_PORT: int = 2525
    SMTP_USERNAME: str
    SMTP_PASSWORD: str
    SMTP_FROM_EMAIL: str  # Sender email address
    SMTP_USE_TLS: bool = True  # Use TLS encryption
    
    # Application Security
    JWT_SECRET_KEY: str = "09d25e094faa6ca2556c818166b7a9563b93f7099f6f0f4caa6cf63b88e8d3e7"
    JWT_ALGORITHM: str = "HS256"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = 480
    OTP_EXPIRY_MINUTES: int = 10
    OTP_LENGTH: int = 6
    
    # AGNO AgentOS
    AGNO_RUNTIME_MODE: Literal["development", "production"] = "production"
    AGNO_LOG_LEVEL: str = "INFO"
    AGNO_AGENT_TIMEOUT_SECONDS: int = 120
    
    # Rate Limiting
    OTP_RATE_LIMIT_PER_EMAIL: int = 5
    OTP_RATE_LIMIT_WINDOW_HOURS: int = 1
    
    # LLM Guardrails
    LLM_MAX_TOKENS: int = 4000
    LLM_TEMPERATURE: float = 0.3
    LLM_AUTO_SEND_CONFIDENCE_THRESHOLD: float = 0.85
    LLM_MONTHLY_TOKEN_LIMIT: int = 1000000
    
    # Application Settings
    FRONTEND_URL: str = "https://techtribe-ehack.vercel.app"
    BACKEND_URL: str = "https://ehack.onrender.com"
    ENVIRONMENT: Literal["development", "staging", "production"] = "production"
    LOG_LEVEL: str = "INFO"
    
    # Azure Application Insights
    APP_INSIGHTS_CONNECTION_STRING: Optional[str] = None
    ENABLE_AGENT_MONITORING: bool = True
    AGENT_METRICS_ENABLED: bool = True
    
    # Admin Email Whitelist
    ADMIN_EMAILS: str = "rgunde@evoketechnologies.com,gunderichardson@gmail.com,speram@evoketechnologies.com,apochampally@evoketechnologies.com,nthatimalla@evoketechnologies.com,syejjala@evoketechnologies.com"  # Comma-separated list of admin emails
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore"
    )


# Global settings instance
settings = Settings()


def get_settings() -> Settings:
    """
    Dependency to get settings instance
    """
    return settings


def is_admin_email(email: str) -> bool:
    """
    Check if email is in admin whitelist
    
    Args:
        email: Email address to check
        
    Returns:
        True if email is in admin whitelist, False otherwise
    """
    if not settings.ADMIN_EMAILS:
        return False
    
    admin_emails = [e.strip().lower() for e in settings.ADMIN_EMAILS.split(',') if e.strip()]
    return email.lower() in admin_emails

