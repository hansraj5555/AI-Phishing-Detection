# 🚀 Phase 3: FastAPI Backend Development

Complete REST API for real-time phishing detection with production features.

---

## 📋 Table of Contents

1. [Quick Start](#quick-start)
2. [API Features](#api-features)
3. [Installation](#installation)
4. [Running the API](#running-the-api)
5. [API Endpoints](#api-endpoints)
6. [Testing](#testing)
7. [Production Deployment](#production-deployment)
8. [Architecture](#architecture)

---

## 🚀 Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements_backend.txt
```

### 2. Ensure Model is Trained
```bash
# If not done, run Phase 2 first
python run_phase2.py
```

### 3. Start API Server
```bash
python main.py
```

### 4. Test API
```bash
# In another terminal
python test_api.py
```

### 5. Access Documentation
Open browser: http://localhost:8000/api/docs

---

## ✨ API Features

### Core Features
✅ **Real-time Phishing Detection** - Instant URL analysis  
✅ **Batch Processing** - Check up to 100 URLs at once  
✅ **REST API** - Standard HTTP/JSON interface  
✅ **Auto-generated Docs** - Interactive Swagger UI  

### Production Features
✅ **Rate Limiting** - Prevent abuse (100 req/min)  
✅ **Response Caching** - 5-minute TTL for speed  
✅ **CORS Support** - Cross-origin requests  
✅ **Error Handling** - Graceful failure management  
✅ **Health Checks** - Monitor API status  
✅ **Request Logging** - Track all requests  

### Performance
⚡ **Fast Mode**: ~0.1s per URL  
⚡ **Cached**: ~0.01s per URL  
⚡ **Batch**: Process 100 URLs in ~10s  

---

## 📦 Installation

### Option 1: Using Virtual Environment (Recommended)

```bash
# Windows
python -m venv venv
venv\Scripts\activate
pip install -r requirements_backend.txt

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
pip install -r requirements_backend.txt
```

### Option 2: Global Install

```bash
pip install -r requirements_backend.txt
```

### Verify Installation

```bash
# Check FastAPI installed
python -c "import fastapi; print(fastapi.__version__)"

# Check Uvicorn installed
python -c "import uvicorn; print(uvicorn.__version__)"
```

---

## 🎮 Running the API

### Development Mode (Auto-reload)

```bash
python main.py
```

**Features:**
- Auto-reload on code changes
- Detailed logging
- Debug mode enabled

### Production Mode

```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
```

**Features:**
- Multiple workers for concurrency
- Production-optimized
- Better performance

### With Gunicorn (Production)

```bash
gunicorn main:app --workers 4 --worker-class uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

---

## 📡 API Endpoints

### 1. Root Endpoint
**GET** `/`

```bash
curl http://localhost:8000/
```

**Response:**
```json
{
  "name": "AI Phishing Detection API",
  "version": "1.0.0",
  "status": "running",
  "docs": "/api/docs"
}
```

---

### 2. Health Check
**GET** `/api/health`

```bash
curl http://localhost:8000/api/health
```

**Response:**
```json
{
  "status": "healthy",
  "model_loaded": true,
  "model_load_time": "2025-11-02T00:03:09",
  "cache_size": 15,
  "uptime": 123.45
}
```

---

### 3. Check Single URL
**POST** `/api/v1/check-url`

**Request:**
```bash
curl -X POST http://localhost:8000/api/v1/check-url \
  -H "Content-Type: application/json" \
  -d '{"url": "http://phishing-site.com/login"}'
```

**Response:**
```json
{
  "url": "http://phishing-site.com/login",
  "is_phishing": true,
  "confidence": 0.9567,
  "risk_level": "CRITICAL",
  "risk_score": 96,
  "prediction_time": 0.123,
  "timestamp": "2025-11-02T00:15:30.123456"
}
```

**Parameters:**
- `url` (required): URL to check
- `include_features` (optional): Include feature extraction details

---

### 4. Check Batch URLs
**POST** `/api/v1/check-batch`

**Request:**
```bash
curl -X POST http://localhost:8000/api/v1/check-batch \
  -H "Content-Type: application/json" \
  -d '{
    "urls": [
      "https://www.google.com",
      "http://phishing-site.com/verify"
    ]
  }'
```

**Response:**
```json
{
  "results": [
    {
      "url": "https://www.google.com",
      "is_phishing": false,
      "confidence": 0.02,
      "risk_level": "LOW",
      "risk_score": 2
    },
    {
      "url": "http://phishing-site.com/verify",
      "is_phishing": true,
      "confidence": 0.94,
      "risk_level": "CRITICAL",
      "risk_score": 94
    }
  ],
  "total_urls": 2,
  "phishing_count": 1,
  "legitimate_count": 1,
  "processing_time": 0.245
}
```

**Limits:**
- Maximum 100 URLs per request
- Rate limit: 10 batch requests per minute

---

### 5. API Statistics
**GET** `/api/v1/stats`

```bash
curl http://localhost:8000/api/v1/stats
```

**Response:**
```json
{
  "total_requests": 1543,
  "cache_hits": 456,
  "cache_misses": 1087,
  "average_response_time": 0.125
}
```

---

### 6. Clear Cache (Admin)
**POST** `/api/v1/clear-cache`

```bash
curl -X POST http://localhost:8000/api/v1/clear-cache
```

---

## 🧪 Testing

### Automated Test Suite

```bash
# Run all tests
python test_api.py
```

**Tests Include:**
1. Root endpoint
2. Health check
3. Single URL detection
4. Batch URL detection
5. Feature extraction
6. Rate limiting
7. Response caching

### Manual Testing with cURL

```bash
# Test legitimate URL
curl -X POST http://localhost:8000/api/v1/check-url \
  -H "Content-Type: application/json" \
  -d '{"url": "https://www.google.com"}'

# Test suspicious URL
curl -X POST http://localhost:8000/api/v1/check-url \
  -H "Content-Type: application/json" \
  -d '{"url": "http://paypal-secure-login.com/verify"}'

# Test with features
curl -X POST "http://localhost:8000/api/v1/check-url?include_features=true" \
  -H "Content-Type: application/json" \
  -d '{"url": "http://phishing-site.com/login"}'
```

### Using Postman

1. Import API endpoints from Swagger docs
2. Create collection at http://localhost:8000/api/docs
3. Test all endpoints interactively

---

## 🚀 Production Deployment

### Option 1: Docker (Recommended)

```dockerfile
# Dockerfile
FROM python:3.10-slim

WORKDIR /app

COPY requirements_backend.txt .
RUN pip install --no-cache-dir -r requirements_backend.txt

COPY . .

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

```bash
# Build
docker build -t phishing-api .

# Run
docker run -p 8000:8000 phishing-api
```

### Option 2: AWS/GCP/Azure

**AWS Elastic Beanstalk:**
```bash
eb init -p python-3.10 phishing-api
eb create phishing-api-env
eb deploy
```

**Google Cloud Run:**
```bash
gcloud run deploy phishing-api --source .
```

### Option 3: Heroku

```bash
# Create Procfile
echo "web: uvicorn main:app --host 0.0.0.0 --port \$PORT" > Procfile

# Deploy
heroku create phishing-api
git push heroku main
```

---

## 🏗️ Architecture

### System Flow

```
User Request
    ↓
FastAPI Server
    ↓
Rate Limiter → Cache Check
    ↓              ↓
Feature Extractor  Cache Hit
    ↓              ↓
ML Model          Return
    ↓
Prediction
    ↓
Cache Store
    ↓
JSON Response
```

### Components

1. **FastAPI App** - Request handling
2. **Feature Extractor** - URL analysis
3. **ML Model** - Phishing detection
4. **Cache** - Response caching
5. **Rate Limiter** - Request throttling
6. **Logger** - Request logging

---

## 📊 Performance Metrics

### Response Times

| Endpoint | Cache Miss | Cache Hit |
|----------|-----------|-----------|
| Single URL | ~0.1s | ~0.01s |
| Batch (10) | ~1s | ~0.1s |
| Batch (100) | ~10s | ~1s |

### Throughput

- **Single requests**: ~1,000 req/s
- **With rate limit**: 100 req/min per IP
- **Batch requests**: 10 req/min per IP

---

## 🔒 Security Features

### Rate Limiting
```python
# 100 requests per minute per IP
@limiter.limit("100/minute")
async def check_url(...):
    ...
```

### Input Validation
- URL length limit (2048 chars)
- Batch size limit (100 URLs)
- Schema validation (Pydantic)

### CORS Configuration
```python
# Configure for production
allow_origins=["https://yourdomain.com"]
```

---

## 📈 Monitoring & Logging

### Logs Location
```
logs/
├── api.log          # API requests
├── errors.log       # Error tracking
└── performance.log  # Response times
```

### Key Metrics
- Request count
- Response times
- Error rates
- Cache hit ratio
- Model predictions

---

## 🐛 Troubleshooting

### Issue: Model Not Found

**Error:**
```
Model not found at models/best_model.pkl
```

**Solution:**
```bash
# Run Phase 2 first
python run_phase2.py
```

---

### Issue: Port Already in Use

**Error:**
```
Error: [Errno 48] Address already in use
```

**Solution:**
```bash
# Find process using port 8000
# Windows
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# Linux/Mac
lsof -ti:8000 | xargs kill -9

# Or use different port
python main.py --port 8001
```

---

### Issue: Slow Predictions

**Possible Causes:**
1. Network features enabled (use fast mode)
2. Cache not working
3. Model too large

**Solutions:**
```bash
# Verify fast mode
# In feature_extractor.py, ensure:
enable_network_features=False

# Check cache
curl http://localhost:8000/api/health
# cache_size should increase

# Monitor response times
tail -f logs/performance.log
```

---

## ✅ Phase 3 Checklist

Before moving to Phase 4:

- [ ] API server starts successfully
- [ ] Health check returns 200
- [ ] Single URL check works
- [ ] Batch check works
- [ ] Rate limiting active
- [ ] Caching working
- [ ] All tests pass
- [ ] Documentation accessible
- [ ] Logs generating
- [ ] No errors in console

---

## 🚀 Next Steps

After Phase 3:

1. ✅ **Verify** all endpoints working
2. ✅ **Test** with various URLs
3. ✅ **Review** API documentation
4. ✅ **Proceed to Phase 4**: React Frontend Development

---

## 📚 API Documentation

**Interactive Docs**: http://localhost:8000/api/docs  
**ReDoc**: http://localhost:8000/api/redoc  
**OpenAPI Schema**: http://localhost:8000/openapi.json

---

## 🎉 Success Criteria

Phase 3 is complete when:

- ✅ API server running
- ✅ All endpoints responding
- ✅ Rate limiting working
- ✅ Caching active
- ✅ Tests passing
- ✅ Documentation complete
- ✅ Ready for frontend integration

**Ready for Phase 4: React Frontend!** 🎨