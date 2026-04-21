import os
from dotenv import load_dotenv

load_dotenv()
os.environ["CHROMA_TELEMETRY_IMPL"] = "none"

from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI
from contextlib import asynccontextmanager
import logging

from app.config import settings
from app.routes import api
from app.services.rag_service import rag_service
from app.services.llm_service import llm_service
from app.services.legal_service import LegalService

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

legal_service_instance = None

# 🌐 MULTILINGUAL SUPPORT - Languages Configuration
SUPPORTED_LANGUAGES = ["en", "ta", "hi", "te"]
LANGUAGE_NAMES = {
    "en": "English",
    "ta": "தமிழ் (Tamil)",
    "hi": "हिंदी (Hindi)",
    "te": "తెలుగు (Telugu)"
}

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Handle application startup and shutdown"""
    global legal_service_instance
    
    logger.info("=" * 60)
    logger.info("🚀 SATTAMATHI Starting")
    logger.info("=" * 60)
    logger.info(f"📋 Configuration:")
    logger.info(f"   - LLM Provider: {settings.llm_provider}")
    logger.info(f"   - RAG Enabled: {settings.rag_enabled}")
    logger.info(f"   - 🌐 Supported Languages: {', '.join(LANGUAGE_NAMES.values())}")
    logger.info(f"   - Server: {settings.server_host}:{settings.server_port}")
    
    # Initialize RAG
    if settings.rag_enabled:
        logger.info("\n📚 Initializing RAG service...")
        rag_init = await rag_service.initialize()
        if rag_init:
            logger.info("✅ RAG Service initialized successfully")
            rag_stats = await rag_service.get_stats()
            logger.info(f"   Documents indexed: {rag_stats.get('total_documents', 'N/A')}")
        else:
            logger.error("❌ RAG Service initialization failed")
    else:
        logger.warning("⚠️  RAG Service disabled in configuration")
    
    # Initialize LLM
    if settings.llm_provider == "groq":
        logger.info("\n🤖 Initializing GROQ LLM service...")
        logger.info(f"   Model: {settings.llm_model}")
        llm_init = await llm_service.initialize()
        if llm_init:
            logger.info("✅ LLM Service initialized successfully")
            llm_stats = await llm_service.get_stats()
            logger.info(f"   Languages supported: {', '.join(llm_stats.get('languages_supported', []))}")
        else:
            logger.error("❌ LLM Service initialization failed")
    else:
        logger.error(f"❌ Unknown LLM provider: {settings.llm_provider}")
    
    # Initialize Legal Service
    if settings.rag_enabled and settings.llm_provider == "groq":
        logger.info("\n⚖️  Initializing Legal Service...")
        legal_service_instance = LegalService(rag_service, llm_service)
        legal_init = await legal_service_instance.initialize()
        if legal_init:
            logger.info("✅ Legal Service initialized successfully")
            
            # Pass instance to routes
            logger.info("\n🔌 Connecting API routes...")
            api.set_legal_service(legal_service_instance)
            logger.info("✅ Legal service instance connected to routes")
            logger.info("✅ API is ready for requests")
        else:
            logger.error("❌ Legal Service initialization failed")
    else:
        logger.error("❌ Cannot initialize Legal Service - RAG or LLM not available")
    
    logger.info("\n" + "=" * 60)
    logger.info("🟢 SATTAMATHI is READY")
    logger.info("=" * 60)
    logger.info(f"📍 Endpoints available at http://{settings.server_host}:{settings.server_port}")
    logger.info(f"📚 API Documentation at http://{settings.server_host}:{settings.server_port}/docs")
    logger.info("=" * 60 + "\n")
    
    yield
    
    logger.info("\n" + "=" * 60)
    logger.info("🛑 SATTAMATHI Shutting down")
    logger.info("=" * 60)


app = FastAPI(
    title="SATTAMATHI - Legal AI Assistant",
    description="Multilingual Legal Analysis using RAG + LLM (English, Tamil, Hindi, Telugu)",
    version="2.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    openapi_url="/openapi.json"
)

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Fallback CORS for development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routes
app.include_router(api.router, prefix="/api/v1", tags=["legal"])


@app.get("/")
async def root():
    """Root endpoint - Welcome message"""
    return {
        "name": "SATTAMATHI",
        "version": "2.0.0",
        "description": "Multilingual Legal AI Assistant",
        "tagline": "Legal Analysis in Tamil (தமிழ்), Hindi (हिंदी), Telugu (తెలుగు) & English",
        "features": [
            "🌐 Multilingual support (4 languages)",
            "📚 RAG-based legal document retrieval",
            "🤖 GROQ LLM integration",
            "⚖️ IRAC structured analysis",
            "📄 PDF document upload support"
        ],
        "docs": "http://localhost:8000/docs" if settings.debug else "/docs",
        "endpoints": {
            "health": "/health",
            "stats": "/stats",
            "analyze": "/api/v1/analyze",
            "upload": "/api/v1/upload-document"
        }
    }


@app.get("/health")
async def health():
    """Health check endpoint"""
    try:
        rag_stats = await rag_service.get_stats() if settings.rag_enabled else {
            "status": "disabled",
            "reason": "RAG not enabled in configuration"
        }
        
        llm_stats = await llm_service.get_stats() if settings.llm_provider == "groq" else {
            "status": "disabled",
            "reason": "GROQ LLM not configured"
        }
        
        return {
            "status": "healthy",
            "version": "2.0.0",
            "timestamp": __import__('datetime').datetime.now().isoformat(),
            "services": {
                "rag": rag_stats,
                "llm": llm_stats
            },
            "languages": {
                "supported": SUPPORTED_LANGUAGES,
                "names": LANGUAGE_NAMES
            }
        }
    except Exception as e:
        logger.error(f"❌ Health check error: {str(e)}")
        return {
            "status": "unhealthy",
            "error": str(e)
        }


@app.get("/stats")
async def stats():
    """Get comprehensive statistics"""
    try:
        rag_stats = await rag_service.get_stats() if settings.rag_enabled else {
            "status": "disabled",
            "reason": "RAG not enabled"
        }
        
        llm_stats = await llm_service.get_stats() if settings.llm_provider == "groq" else {
            "status": "disabled",
            "reason": "GROQ LLM not configured"
        }
        
        return {
            "status": "ok",
            "version": "2.0.0",
            "timestamp": __import__('datetime').datetime.now().isoformat(),
            "services": {
                "rag": rag_stats,
                "llm": llm_stats
            },
            "configuration": {
                "rag_enabled": settings.rag_enabled,
                "llm_provider": settings.llm_provider,
                "llm_model": settings.llm_model,
                "debug_mode": settings.debug
            },
            "languages": {
                "total": len(SUPPORTED_LANGUAGES),
                "supported": SUPPORTED_LANGUAGES,
                "names": LANGUAGE_NAMES
            }
        }
    except Exception as e:
        logger.error(f"❌ Stats error: {str(e)}")
        return {
            "status": "error",
            "message": str(e)
        }


@app.get("/languages")
async def get_supported_languages():
    """Get list of supported languages"""
    return {
        "status": "ok",
        "languages": SUPPORTED_LANGUAGES,
        "language_names": LANGUAGE_NAMES,
        "total_languages": len(SUPPORTED_LANGUAGES),
        "coverage": {
            "en": "1.4B+ speakers",
            "ta": "70M+ speakers",
            "hi": "250M+ speakers",
            "te": "300M+ speakers"
        },
        "total_coverage": "1B+ people across India",
        "notes": "Select language in API request using 'language' parameter"
    }


@app.get("/config")
async def get_configuration():
    """Get current configuration (non-sensitive info)"""
    return {
        "status": "ok",
        "application": {
            "name": "SATTAMATHI",
            "version": "2.0.0",
            "description": "Multilingual Legal AI Assistant"
        },
        "server": {
            "host": settings.server_host,
            "port": settings.server_port,
            "debug": settings.debug
        },
        "services": {
            "rag": {
                "enabled": settings.rag_enabled,
                "type": settings.rag_type if settings.rag_enabled else "N/A"
            },
            "llm": {
                "provider": settings.llm_provider,
                "model": settings.llm_model
            }
        },
        "languages": {
            "supported": SUPPORTED_LANGUAGES,
            "names": LANGUAGE_NAMES,
            "default": "en"
        }
    }


# Error handling
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler"""
    logger.error(f"❌ Unhandled exception: {str(exc)}", exc_info=True)
    return {
        "status": "error",
        "message": str(exc),
        "type": type(exc).__name__
    }


if __name__ == "__main__":
    import uvicorn
    
    logger.info("\n" + "=" * 60)
    logger.info("Starting SATTAMATHI with Uvicorn")
    logger.info("=" * 60 + "\n")
    
    uvicorn.run(
        "app.main:app",
        host=settings.server_host,
        port=settings.server_port,
        reload=settings.debug,
        log_level="info"
    )
    