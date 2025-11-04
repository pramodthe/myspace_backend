# My Space Audio API

A FastAPI backend that generates audio using Replicate AI models.

## Setup

1. **Activate virtual environment:**
   ```bash
   source .venv/bin/activate
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables:**
   ```bash
   cp .env.example .env
   ```
   
   Edit `.env` and add your Replicate API token from https://replicate.com/account/api-tokens

4. **Run the server:**
   ```bash
   python run.py
   ```

   Or directly with uvicorn:
   ```bash
   uvicorn main:app --reload
   ```

## API Endpoints

### POST `/generate-audio`
Generate audio from text prompt.

**Request body:**
```json
{
  "prompt": "upbeat electronic music",
  "duration": 10,
  "model": "meta/musicgen-small"
}
```

**Response:**
```json
{
  "success": true,
  "message": "Audio generated successfully",
  "audio_url": "/download-audio/file-id",
  "file_id": "unique-file-id"
}
```

### GET `/download-audio/{file_id}`
Download the generated audio file.

### DELETE `/cleanup-audio/{file_id}`
Clean up temporary audio file.

### GET `/health`
Health check endpoint.

## Available Models

- `meta/musicgen-small` - Fast music generation
- `meta/musicgen-medium` - Better quality music
- `meta/musicgen-large` - Highest quality music (slower)

## Frontend Integration

The API includes CORS support for frontend integration. Make sure to:

1. Update CORS origins in production
2. Handle file cleanup after download
3. Implement proper error handling

## Example Frontend Usage

```javascript
// Generate audio
const response = await fetch('http://localhost:8000/generate-audio', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({
    prompt: 'relaxing ambient music',
    duration: 15
  })
});

const result = await response.json();

if (result.success) {
  // Download the audio file
  const audioUrl = `http://localhost:8000${result.audio_url}`;
  // Use audioUrl in your audio player
}
```