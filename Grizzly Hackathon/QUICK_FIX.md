# Quick Fix Guide

## Issues Fixed

1. ✅ Backend now uses OpenAI instead of Gemini
2. ✅ Frontend uses backend by default (secure API key handling)
3. ✅ Backend connection check fixed
4. ✅ Error handling improved

## Required Setup

### 1. Add OpenAI API Key to `.env` file

Add this line to your `.env` file in the project root:

```bash
OPENAI_API_KEY=sk-your-actual-openai-api-key-here
```

**Get your API key from:** https://platform.openai.com/api-keys

### 2. Restart Backend

The backend has been rebuilt with OpenAI support. Restart it:

```powershell
.\start-backend-docker.ps1
```

Or if using Docker directly:

```powershell
docker-compose -f docker-compose.backend.yml restart
```

### 3. Verify Backend is Running

Check that the backend is healthy:

```powershell
curl http://localhost:8000/health
```

Should return: `{"status":"healthy","agent":"AI Task Scheduler Agent","version":"1.0.0"}`

## How It Works Now

1. **Frontend** → Calls `/api/chat` on backend (http://localhost:8000)
2. **Backend** → Uses OpenAI API with key from `.env` file
3. **Response** → Returns AI-generated response to frontend

## Troubleshooting

### "Backend Server Not Running"
- Check Docker is running: `docker ps`
- Restart backend: `.\start-backend-docker.ps1`
- Check logs: `docker-compose -f docker-compose.backend.yml logs`

### "OpenAI API key not configured"
- Add `OPENAI_API_KEY=sk-...` to `.env` file
- Restart backend container
- Check `.env` file is in project root (not in frontend/ui/)

### Still seeing errors?
- Check browser console for detailed error messages
- Check backend logs: `docker-compose -f docker-compose.backend.yml logs -f`
- Verify `.env` file has `OPENAI_API_KEY` set correctly

