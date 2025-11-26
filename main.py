"""
FastAPI Backend for Phishing Detection System
Production-ready REST API with rate limiting, caching, and monitoring
"""

from fastapi import FastAPI, HTTPException, Request, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, HttpUrl, validator
from typing import List, Optional, Dict
import joblib
import json
from pathlib import Path
import time
from datetime import datetime
import logging

# Rate limiting
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

# Caching
from cachetools import TTLCache

# Feature extraction
import sys
sys.path.append(str(Path(__file__).parent))
from feature_extractor import URLFeatureExtractor

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="AI Phishing Detection API",
    description="Real-time phishing URL detection using ML",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc"
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Rate limiting
limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# Cache for predictions (5 minute TTL)
prediction_cache = TTLCache(maxsize=1000, ttl=300)

# Global state
class ModelState:
    """Global model state"""
    def __init__(self):
        self.model = None
        self.feature_extractor = None
        self.feature_names = None
        self.model_loaded = False
        self.load_time = None

model_state = ModelState()


# Pydantic models
class URLRequest(BaseModel):
    """Single URL check request"""
    url: HttpUrl
    
    @validator('url')
    def validate_url(cls, v):
        url_str = str(v)
        if len(url_str) > 2048:
            raise ValueError('URL too long (max 2048 characters)')
        return url_str

class BatchURLRequest(BaseModel):
    """Batch URL check request"""
    urls: List[HttpUrl]
    
    @validator('urls')
    def validate_urls(cls, v):
        if len(v) > 100:
            raise ValueError('Maximum 100 URLs per batch request')
        return v

class PredictionResponse(BaseModel):
    """Prediction response model"""
    url: str
    is_phishing: bool
    confidence: float
    risk_level: str
    risk_score: int  # 0-100
    prediction_time: float
    timestamp: str
    features: Optional[Dict] = None

class BatchPredictionResponse(BaseModel):
    """Batch prediction response"""
    results: List[PredictionResponse]
    total_urls: int
    phishing_count: int
    legitimate_count: int
    processing_time: float

class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    model_loaded: bool
    model_load_time: Optional[str]
    cache_size: int
    uptime: float

class StatsResponse(BaseModel):
    """API statistics"""
    total_requests: int
    cache_hits: int
    cache_misses: int
    average_response_time: float


# Startup event
@app.on_event("startup")
async def load_model():
    """Load ML model on startup"""
    logger.info("Loading ML model...")
    
    try:
        model_path = Path('models/best_model.pkl')
        feature_names_path = Path('models/feature_names.json')
        
        if not model_path.exists():
            logger.error(f"Model not found at {model_path}")
            logger.error("Please run Phase 2 (model training) first!")
            return
        
        # Load model
        model_state.model = joblib.load(model_path)
        logger.info(f"✓ Loaded model from {model_path}")
        
        # Load feature names
        if feature_names_path.exists():
            with open(feature_names_path, 'r') as f:
                model_state.feature_names = json.load(f)
            logger.info(f"✓ Loaded {len(model_state.feature_names)} feature names")
        
        # Initialize feature extractor
        model_state.feature_extractor = URLFeatureExtractor(enable_network_features=False)
        logger.info("✓ Initialized feature extractor (fast mode)")
        
        model_state.model_loaded = True
        model_state.load_time = datetime.now().isoformat()
        
        logger.info("=" * 60)
        logger.info("🚀 API READY - Model loaded successfully!")
        logger.info("=" * 60)
        
    except Exception as e:
        logger.error(f"Failed to load model: {e}")
        logger.error("API will run but predictions will fail!")


# Helper functions
def extract_features(url: str) -> Dict:
    """Extract features from URL"""
    if not model_state.feature_extractor:
        raise RuntimeError("Feature extractor not initialized")
    
    features = model_state.feature_extractor.extract_all_features(url)
    
    # Ensure correct order based on training
    if model_state.feature_names:
        ordered_features = [features.get(name, -1) for name in model_state.feature_names]
        return ordered_features
    
    return list(features.values())


def predict_url(url: str, include_features: bool = False) -> PredictionResponse:
    """Make prediction for a single URL"""
    start_time = time.time()
    
    # Check model loaded
    if not model_state.model_loaded:
        raise HTTPException(status_code=503, detail="Model not loaded")
    
    # Check cache
    cache_key = url
    if cache_key in prediction_cache:
        logger.info(f"Cache hit for {url}")
        cached_result = prediction_cache[cache_key]
        cached_result['from_cache'] = True
        return PredictionResponse(**cached_result)
    
    try:
        # Extract features
        features = extract_features(url)
        
        # Make prediction
        prediction_proba = model_state.model.predict_proba([features])[0]
        is_phishing = bool(prediction_proba[1] > 0.5)
        confidence = float(prediction_proba[1])
        
        # Calculate risk level
        if confidence >= 0.9:
            risk_level = "CRITICAL"
        elif confidence >= 0.7:
            risk_level = "HIGH"
        elif confidence >= 0.5:
            risk_level = "MEDIUM"
        else:
            risk_level = "LOW"
        
        risk_score = int(confidence * 100)
        
        # Prepare response
        result = {
            'url': url,
            'is_phishing': is_phishing,
            'confidence': confidence,
            'risk_level': risk_level,
            'risk_score': risk_score,
            'prediction_time': time.time() - start_time,
            'timestamp': datetime.now().isoformat(),
            'features': dict(zip(model_state.feature_names, features)) if include_features else None
        }
        
        # Cache result
        prediction_cache[cache_key] = result
        
        return PredictionResponse(**result)
        
    except Exception as e:
        logger.error(f"Prediction error for {url}: {e}")
        raise HTTPException(status_code=500, detail=f"Prediction failed: {str(e)}")


# API Endpoints
@app.get("/", tags=["Root"])
async def root():
    """Root endpoint"""
    return {
        "name": "AI Phishing Detection API",
        "version": "1.0.0",
        "status": "running",
        "docs": "/api/docs",
        "health": "/api/health"
    }


@app.get("/api/health", response_model=HealthResponse, tags=["Health"])
async def health_check():
    """Health check endpoint"""
    return HealthResponse(
        status="healthy" if model_state.model_loaded else "degraded",
        model_loaded=model_state.model_loaded,
        model_load_time=model_state.load_time,
        cache_size=len(prediction_cache),
        uptime=time.time()
    )


@app.post("/api/v1/check-url", response_model=PredictionResponse, tags=["Detection"])
@limiter.limit("100/minute")
async def check_url(request: Request, url_request: URLRequest, include_features: bool = False):
    """
    Check if a single URL is phishing
    
    - **url**: URL to check (required)
    - **include_features**: Include extracted features in response (optional)
    - **Rate limit**: 100 requests per minute
    """
    logger.info(f"Checking URL: {url_request.url}")
    
    result = predict_url(str(url_request.url), include_features=include_features)
    
    logger.info(f"Result: {result.risk_level} (confidence: {result.confidence:.4f})")
    
    return result


@app.post("/api/v1/check-batch", response_model=BatchPredictionResponse, tags=["Detection"])
@limiter.limit("10/minute")
async def check_batch(request: Request, batch_request: BatchURLRequest):
    """
    Check multiple URLs in batch
    
    - **urls**: List of URLs to check (max 100)
    - **Rate limit**: 10 batch requests per minute
    """
    start_time = time.time()
    
    logger.info(f"Batch check: {len(batch_request.urls)} URLs")
    
    results = []
    for url in batch_request.urls:
        try:
            result = predict_url(str(url))
            results.append(result)
        except Exception as e:
            logger.error(f"Error processing {url}: {e}")
            # Continue with other URLs
    
    phishing_count = sum(1 for r in results if r.is_phishing)
    legitimate_count = len(results) - phishing_count
    
    return BatchPredictionResponse(
        results=results,
        total_urls=len(results),
        phishing_count=phishing_count,
        legitimate_count=legitimate_count,
        processing_time=time.time() - start_time
    )


@app.get("/api/v1/stats", response_model=StatsResponse, tags=["Statistics"])
async def get_stats():
    """Get API statistics"""
    return StatsResponse(
        total_requests=0,  # Implement request counter
        cache_hits=0,
        cache_misses=0,
        average_response_time=0.0
    )


@app.post("/api/v1/clear-cache", tags=["Admin"])
async def clear_cache():
    """Clear prediction cache (admin endpoint)"""
    prediction_cache.clear()
    logger.info("Cache cleared")
    return {"message": "Cache cleared successfully", "cache_size": 0}


# Error handlers
@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """Handle HTTP exceptions"""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": exc.detail,
            "timestamp": datetime.now().isoformat()
        }
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """Handle general exceptions"""
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal server error",
            "message": str(exc),
            "timestamp": datetime.now().isoformat()
        }
    )


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,  # Auto-reload on code changes
        log_level="info"
    )