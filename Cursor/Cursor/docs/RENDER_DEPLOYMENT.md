# Render Backend Deployment Guide

This guide will help you deploy the FastAPI backend to Render with proper CORS configuration for your frontend.

## Prerequisites

- GitHub repository: https://github.com/richard-devbot/ehack
- Frontend URL: https://techtribe-ehack.vercel.app
- Azure services configured (Cosmos DB, OpenAI, Document Intelligence, Blob Storage)
- SMTP email service credentials

## Deployment Steps

### 1. Connect GitHub Repository to Render

1. Go to [Render Dashboard](https://dashboard.render.com/)
2. Click "New +" → "Web Service"
3. Connect to GitHub repository: `richard-devbot/ehack`
4. Select the `Cursor/backend` directory as the root

### 2. Configure Service Settings

- **Name**: `techtribe-ehack-backend`
- **Runtime**: Docker
- **Branch**: `main`
- **Plan**: Free (or choose appropriate plan)

### 3. Environment Variables

Add the following environment variables in Render:

#### Required Azure Services
```
COSMOS_ENDPOINT: your-cosmos-db-sql-api-endpoint
COSMOS_KEY: your-cosmos-db-primary-key (🔒 Secret)
AZURE_OPENAI_ENDPOINT: your-azure-openai-endpoint
AZURE_OPENAI_KEY: your-azure-openai-key (🔒 Secret)
AZURE_DOC_INTEL_ENDPOINT: your-document-intelligence-endpoint
AZURE_DOC_INTEL_KEY: your-document-intelligence-key (🔒 Secret)
AZURE_STORAGE_CONNECTION_STRING: your-storage-connection-string (🔒 Secret)
```

#### Email Configuration
```
SMTP_USERNAME: your-smtp-username
SMTP_PASSWORD: your-smtp-password (🔒 Secret)
SMTP_FROM_EMAIL: noreply@yourcompany.com
```

#### Application Settings
```
ENVIRONMENT: production
LOG_LEVEL: INFO
FRONTEND_URL: https://techtribe-ehack.vercel.app
ADMIN_EMAILS: admin@yourcompany.com
```

#### Auto-generated
```
PORT: 10000 (Render will set this automatically)
JWT_SECRET_KEY: [Generate Random Value] (Render will auto-generate)
```

### 4. Health Check Configuration

- **Health Check Path**: `/api/health`
- **Health Check Interval**: 30 seconds
- **Timeout**: 10 seconds
- **Retries**: 3
- **Grace Period**: 300 seconds

### 5. Build and Start Commands

Render will automatically use the Dockerfile, but you can specify:

- **Build Command**: `echo "Building backend..."`
- **Start Command**: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`

## CORS Configuration

The backend is pre-configured to allow requests from your frontend:

```python
# Production CORS settings (already configured)
frontend_origins = [
    "https://techtribe-ehack.vercel.app",
]
```

## Verification Steps

### 1. After Deployment

1. Wait for the initial deployment to complete
2. Check the logs for any errors
3. Visit the health endpoint: `https://your-render-service.onrender.com/api/health`

### 2. Test API Endpoints

Test these key endpoints:
- `GET /api/health` - Health check
- `GET /docs` - API documentation
- `POST /api/auth/health` - Authentication system check

### 3. Frontend Integration

Update your frontend environment to use the backend URL:

```env
NEXT_PUBLIC_API_BASE_URL=https://your-render-service.onrender.com
```

## Troubleshooting

### Common Issues

1. **Environment Variables Not Set**
   - Error: `ValidationError` for missing required fields
   - Solution: Ensure all required environment variables are set

2. **Azure Services Connection**
   - Error: Connection timeouts or authentication failures
   - Solution: Verify Azure service endpoints and keys

3. **CORS Errors**
   - Error: `CORS policy blocked` in browser console
   - Solution: Check `FRONTEND_URL` environment variable matches your frontend domain

4. **Database Initialization**
   - Error: Collections not found
   - Solution: The application will auto-create required collections on startup

### Log Analysis

Check Render logs for:
- Application startup messages
- AGNO AgentOS initialization status
- Database connection status
- Any error messages with stack traces

## Security Notes

⚠️ **Important**: 
- All Azure keys in environment variables should be kept secret
- Rotate your Azure keys after deployment
- Use strong JWT secret keys (Render auto-generates these)
- Monitor your Azure service usage and set appropriate limits

## Performance Optimization

- The Dockerfile is optimized for production with non-root user
- Health checks ensure service availability
- Proper error handling and logging configured
- AGNO AgentOS timeout settings prevent hanging requests

## Next Steps

1. Deploy the backend to Render
2. Update frontend API base URL to point to the Render backend
3. Test the complete flow from frontend to backend
4. Monitor logs and performance
5. Set up monitoring and alerts as needed