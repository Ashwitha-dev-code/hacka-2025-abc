# Deployment Guide

This guide covers deploying the Intelligent Vendor Onboarding System to production.

## Overview

- **Frontend**: Deploy to Vercel
- **Backend**: Deploy to Render (or run locally)

## Frontend Deployment (Vercel)

### Prerequisites
- Vercel account (free tier available)
- GitHub repository connected

### Steps

1. **Install Vercel CLI** (optional, can use web interface)
   ```bash
   npm i -g vercel
   ```

2. **Deploy from Frontend Directory**
   ```bash
   cd Cursor/frontend
   vercel
   ```

3. **Configure Environment Variables**
   - Go to Vercel Dashboard → Your Project → Settings → Environment Variables
   - Add: `NEXT_PUBLIC_API_BASE_URL` = Your backend URL (e.g., `https://hacke-backend.onrender.com`)

4. **Redeploy**
   - After adding environment variables, trigger a new deployment
   - Or push to GitHub if connected

### Alternative: GitHub Integration
1. Go to [vercel.com](https://vercel.com)
2. Import your GitHub repository
3. Set root directory to `Cursor/frontend`
4. Add environment variables
5. Deploy

## Backend Deployment (Render)

### Prerequisites
- Render account (free tier available)
- GitHub repository connected

### Steps

1. **Create New Web Service**
   - Go to [render.com](https://render.com)
   - Click "New +" → "Web Service"
   - Connect your GitHub repository

2. **Configure Service**
   - **Name**: `hacke-backend` (or your preferred name)
   - **Root Directory**: `Cursor/backend`
   - **Environment**: `Python 3`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`

3. **Set Environment Variables**
   Add all required variables from `Cursor/backend/app/core/config.py`:
   
   **Required:**
   - `COSMOS_ENDPOINT` - Azure Cosmos DB endpoint
   - `COSMOS_KEY` - Azure Cosmos DB key
   - `AZURE_OPENAI_ENDPOINT` - Azure OpenAI endpoint
   - `AZURE_OPENAI_KEY` - Azure OpenAI key
   - `AZURE_DOC_INTEL_ENDPOINT` - Document Intelligence endpoint
   - `AZURE_DOC_INTEL_KEY` - Document Intelligence key
   - `AZURE_STORAGE_CONNECTION_STRING` - Blob Storage connection string
   - `SMTP_USERNAME` - SMTP username
   - `SMTP_PASSWORD` - SMTP password
   - `SMTP_FROM_EMAIL` - Sender email
   - `JWT_SECRET_KEY` - JWT secret (generate a secure random string)
   - `FRONTEND_URL` - Your Vercel frontend URL
   - `BACKEND_URL` - Your Render backend URL (will be provided after deployment)
   - `ADMIN_EMAILS` - Comma-separated admin emails (optional)

   **Optional (with defaults):**
   - `COSMOS_DATABASE` = `procurement`
   - `ENVIRONMENT` = `production`
   - `SMTP_SERVER` = `mail.smtp2go.com`
   - `SMTP_PORT` = `2525`
   - `SMTP_USE_TLS` = `true`

4. **Deploy**
   - Click "Create Web Service"
   - Render will build and deploy your backend
   - Note the service URL (e.g., `https://hacke-backend.onrender.com`)

5. **Update Frontend Backend URL**
   - Go back to Vercel
   - Update `NEXT_PUBLIC_API_BASE_URL` to your Render backend URL
   - Redeploy frontend

## Alternative: Local Backend + Vercel Frontend

If Render deployment doesn't work, you can run the backend locally:

### Steps

1. **Run Backend Locally**
   ```bash
   cd Cursor/backend
   python -m venv venv
   source venv/bin/activate  # Windows: venv\Scripts\activate
   pip install -r requirements.txt
   # Configure .env file
   uvicorn app.main:app --host 0.0.0.0 --port 8000
   ```

2. **Expose Backend with ngrok** (for HTTPS)
   ```bash
   # Install ngrok: https://ngrok.com/download
   ngrok http 8000
   # Copy the HTTPS URL (e.g., https://abc123.ngrok.io)
   ```

3. **Deploy Frontend to Vercel**
   - Set `NEXT_PUBLIC_API_BASE_URL` to your ngrok URL
   - Deploy as described above

4. **Keep ngrok Running**
   - Keep the ngrok tunnel active while testing
   - For production, use Render or another hosting service

## Post-Deployment Checklist

- [ ] Backend health check: `https://your-backend-url/api/health`
- [ ] Frontend loads correctly
- [ ] API calls from frontend work
- [ ] CORS is configured correctly
- [ ] Environment variables are set
- [ ] HTTPS is enabled (Vercel and Render provide this automatically)

## Troubleshooting

### CORS Errors
- Ensure `FRONTEND_URL` in backend matches your Vercel URL exactly
- Check that CORS middleware is configured correctly in `app/main.py`

### Environment Variables Not Loading
- Verify all variables are set in Render/Vercel dashboard
- Check variable names match exactly (case-sensitive)
- Restart service after adding variables

### Backend Not Starting
- Check Render logs for errors
- Verify all required environment variables are set
- Check Python version compatibility (3.11+)

### Frontend Build Fails
- Check Vercel build logs
- Verify `NEXT_PUBLIC_API_BASE_URL` is set
- Ensure all dependencies are in `package.json`

## Security Notes

- Never commit `.env` files to Git
- Use Render/Vercel secrets for sensitive values
- Generate a strong `JWT_SECRET_KEY` (32+ characters)
- Keep Azure credentials secure
- Enable HTTPS only (automatic on Vercel/Render)

## Cost Considerations

- **Vercel**: Free tier includes 100GB bandwidth/month
- **Render**: Free tier includes 750 hours/month (sleeps after inactivity)
- **Azure**: Pay-as-you-go for Cosmos DB, OpenAI, Blob Storage

For production, consider:
- Render paid plan (no sleep)
- Azure App Service for backend (better Azure integration)
- Vercel Pro for better performance
