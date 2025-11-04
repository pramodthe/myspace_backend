# Deployment Guide

## 🚀 Quick Deployment Options

### 1. **Railway (Recommended - Easy)**
```bash
# Install Railway CLI
npm install -g @railway/cli

# Login and deploy
railway login
railway init
railway up
```

**Environment Variables to Set:**
```
REPLICATE_API_TOKEN=your_token_here
ENVIRONMENT=production
FRONTEND_URL=https://your-frontend-domain.com
```

### 2. **Render**
1. Connect your GitHub repo
2. Set build command: `pip install -r requirements.txt`
3. Set start command: `uvicorn main:app --host 0.0.0.0 --port $PORT`

### 3. **Heroku**
```bash
# Install Heroku CLI
heroku create your-app-name
heroku config:set REPLICATE_API_TOKEN=your_token_here
git push heroku main
```

## 📝 Environment Variables for Production

Create these environment variables in your deployment platform:

```env
# Required
REPLICATE_API_TOKEN=your_replicate_token

# Optional
ENVIRONMENT=production
HOST=0.0.0.0
PORT=8000
DEBUG=False
FRONTEND_URL=https://your-frontend-domain.com
DATABASE_URL=sqlite:///./my_space_audio.db
AUDIO_STORAGE_PATH=audio_files
MAX_FILE_SIZE_MB=50
```

## 🔧 Frontend Configuration

Update your frontend API base URL:

### Development:
```javascript
const API_BASE_URL = 'http://localhost:8000';
```

### Production:
```javascript
const API_BASE_URL = 'https://your-deployed-api.railway.app';
// or
const API_BASE_URL = 'https://your-app-name.herokuapp.com';
// or
const API_BASE_URL = 'https://your-app-name.onrender.com';
```

### Environment-based Configuration:
```javascript
const API_BASE_URL = process.env.NODE_ENV === 'production' 
  ? 'https://your-deployed-api.railway.app'
  : 'http://localhost:8000';
```

## 📁 Files Ready for Deployment

- ✅ `Procfile` - For Heroku/Railway
- ✅ `runtime.txt` - Python version
- ✅ `requirements.txt` - Dependencies
- ✅ `config.py` - Environment configuration
- ✅ Database models and migrations
- ✅ CORS configuration for production

## 🔍 Testing Deployment

After deployment, test these endpoints:
1. `GET /health` - Should return healthy status
2. `GET /` - Should return API running message
3. `GET /docs` - Should show interactive API documentation
4. `POST /generate-audio` - Test audio generation

## 🛠 Troubleshooting

**Common Issues:**
1. **CORS errors:** Add your frontend domain to `FRONTEND_URL` env var
2. **Database errors:** Ensure SQLite file permissions are correct
3. **File storage:** Check `AUDIO_STORAGE_PATH` directory exists
4. **Replicate errors:** Verify `REPLICATE_API_TOKEN` is set correctly

## 📊 Production Monitoring

Monitor these endpoints:
- `/health` - API health
- `/audio-stats` - Usage statistics
- Server logs for errors and performance