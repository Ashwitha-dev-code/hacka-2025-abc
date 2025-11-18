"""
FastAPI Application Entry Point
Intelligent Vendor Onboarding System
"""

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import logging

from app.core.config import settings
from app.core.logging_config import setup_logging
from app.core.monitoring import initialize_monitoring
from app.routers import auth, procurement, vendor, followups, health, chatbot, metrics, debug

# Setup structured logging
setup_logging()
logger = logging.getLogger(__name__)

# Initialize monitoring
initialize_monitoring()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan handler
    Manages startup and shutdown events
    """
    # Startup
    logger.info("Starting Intelligent Vendor Onboarding System")
    logger.info(f"Environment: {settings.ENVIRONMENT}")
    logger.info(f"Backend URL: {settings.BACKEND_URL}")
    logger.info(f"Frontend URL: {settings.FRONTEND_URL}")
    
    # Initialize AGNO runtime with better error handling
    try:
        from app.agents import initialize_agno_runtime
        await initialize_agno_runtime()
        logger.info("AGNO AgentOS initialized successfully")
    except Exception as e:
        logger.error(f"AGNO AgentOS initialization failed: {str(e)}")
        logger.warning("Application starting without AGNO AgentOS - some features may be limited")
        logger.warning("Check Azure service configurations and environment variables")
        # Continue startup even if AGNO fails - don't block the entire application
    
    yield
    
    # Shutdown
    logger.info("Shutting down Intelligent Vendor Onboarding System")


# Create FastAPI app
app = FastAPI(
    title="Intelligent Vendor Onboarding API",
    description="AI-powered vendor onboarding system with AGNO AgentOS",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# CORS configuration
# In development, allow localhost origins; in production, use specific frontend URL
if settings.ENVIRONMENT == "development":
    # Allow all localhost origins for development
    frontend_origins = [
        "http://localhost:3000",
        "http://localhost:3001",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:3001",
    ]
else:
    # Production: only allow specific frontend URL
    frontend_origins = [
        settings.FRONTEND_URL.rstrip("/"),
    ]
else:
    # Production: only allow specific frontend URL and any subdomains
    frontend_origins = [
        settings.FRONTEND_URL.rstrip("/"),
        "https://techtribe-ehack.vercel.app",  # Explicit allow for your frontend
    ]

app.add_middleware(
    CORSMiddleware,
    allow_origins=frontend_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "PATCH", "OPTIONS"],
    allow_headers=["*"],
    expose_headers=["*"],
    allow_origin_regex=r"https://.*\.vercel\.app"  # Allow all Vercel subdomains
)


# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """
    Catch-all exception handler for unhandled errors
    """
    logger.error(f"Unhandled exception: {str(exc)}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "detail": "An unexpected error occurred",
            "type": "internal_server_error"
        }
    )


# Include routers
app.include_router(health.router, prefix="/api", tags=["Health"])
app.include_router(auth.router, prefix="/api/auth", tags=["Authentication"])
app.include_router(procurement.router, prefix="/api/procurement", tags=["Procurement"])
app.include_router(vendor.router, prefix="/api/vendor", tags=["Vendor Onboarding"])
app.include_router(followups.router, prefix="/api/followups", tags=["Follow-ups"])
app.include_router(chatbot.router, prefix="/api/chatbot", tags=["Chatbot"])
app.include_router(metrics.router, prefix="/api/metrics", tags=["Metrics"])
app.include_router(debug.router, prefix="/api/debug", tags=["Debug"])


@app.get("/")
async def root():
    """
    Root endpoint - API information
    """
    return {
        "name": "Intelligent Vendor Onboarding API",
        "version": "1.0.0",
        "status": "operational",
        "docs": "/docs",
        "health": "/api/health"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="debug"
    )

