# 🎵 Lyrics Generation API Endpoints

## 🔑 Setup Required

Add your Gemini API key to your `.env` file:
```env
GEMINI_API_KEY=your_gemini_api_key_here
```

Get your API key from: https://makersuite.google.com/app/apikey

---

## 📝 **NEW LYRICS ENDPOINTS**

### `POST /generate-lyrics`
**Purpose:** Generate song lyrics using Gemini AI

**Request Body:**
```json
{
  "prompt": "A song about chasing dreams in the city",
  "genre": "Pop",
  "mood": "Uplifting",
  "length": "medium",
  "language": "English"
}
```

**Parameters:**
- `prompt` (required): Main theme or topic for the song
- `genre` (optional): Musical genre (Pop, Rock, Jazz, Country, etc.)
- `mood` (optional): Mood of the song (Happy, Sad, Energetic, Romantic, etc.)
- `length` (optional): "short", "medium", or "long"
- `language` (optional): Language for lyrics (default: "English")

**Response:**
```json
{
  "success": true,
  "message": "Lyrics generated successfully",
  "lyrics": "[Verse 1]\nWalking through the neon lights tonight\nDreams are calling, burning bright\nEvery step I take, I feel alive\nIn this city where hopes survive\n\n[Chorus]\nChasing dreams beneath the stars\nNothing's gonna stop me now\nI'll reach beyond, I'll travel far\nMy time is here, my time is now",
  "word_count": 45,
  "character_count": 287
}
```

### `GET /lyrics-themes?genre=Pop`
**Purpose:** Get suggested themes for lyrics generation

**Query Parameters:**
- `genre` (optional): Filter themes by musical genre

**Response:**
```json
{
  "success": true,
  "message": "Retrieved 8 theme suggestions",
  "themes": [
    "Summer romance",
    "Dancing all night",
    "Chasing dreams",
    "Feel-good vibes",
    "Love and heartbreak",
    "Freedom and rebellion",
    "Life's journey",
    "Hope and resilience"
  ]
}
```

---

## 🔄 **Complete Workflow: Lyrics → Audio**

### Step 1: Generate Lyrics
```javascript
const generateLyrics = async (prompt, genre = "", mood = "") => {
  const response = await fetch('http://localhost:8000/generate-lyrics', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ prompt, genre, mood, length: "medium" })
  });
  return await response.json();
};

// Usage
const lyricsResult = await generateLyrics(
  "A song about overcoming challenges", 
  "Rock", 
  "Empowering"
);
```

### Step 2: Generate Audio from Lyrics
```javascript
const generateAudio = async (lyrics, prompt) => {
  const response = await fetch('http://localhost:8000/generate-audio', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ lyrics, prompt })
  });
  return await response.json();
};

// Usage
const audioResult = await generateAudio(
  lyricsResult.lyrics,
  "Rock, Empowering, Electric Guitar"
);
```

### Step 3: Complete Integration
```javascript
const createSongFromPrompt = async (songPrompt, genre, mood) => {
  try {
    // Step 1: Generate lyrics
    const lyricsResponse = await generateLyrics(songPrompt, genre, mood);
    
    if (!lyricsResponse.success) {
      throw new Error('Failed to generate lyrics');
    }
    
    // Step 2: Generate audio from lyrics
    const audioResponse = await generateAudio(
      lyricsResponse.lyrics,
      `${genre}, ${mood}`
    );
    
    if (!audioResponse.success) {
      throw new Error('Failed to generate audio');
    }
    
    return {
      lyrics: lyricsResponse.lyrics,
      audioUrl: audioResponse.audio_url,
      fileId: audioResponse.file_id,
      wordCount: lyricsResponse.word_count
    };
    
  } catch (error) {
    console.error('Error creating song:', error);
    throw error;
  }
};
```

---

## 🎯 **Frontend Integration Examples**

### React Hook for Lyrics Generation
```javascript
import { useState } from 'react';

export const useLyricsGenerator = () => {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const generateLyrics = async (prompt, options = {}) => {
    setLoading(true);
    setError(null);
    
    try {
      const response = await fetch('/api/generate-lyrics', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ prompt, ...options })
      });
      
      const result = await response.json();
      
      if (!result.success) {
        throw new Error(result.message);
      }
      
      return result;
    } catch (err) {
      setError(err.message);
      throw err;
    } finally {
      setLoading(false);
    }
  };

  const getThemes = async (genre = '') => {
    try {
      const response = await fetch(`/api/lyrics-themes?genre=${genre}`);
      const result = await response.json();
      return result.themes;
    } catch (err) {
      console.error('Error fetching themes:', err);
      return [];
    }
  };

  return { generateLyrics, getThemes, loading, error };
};
```

### Vue.js Composition API
```javascript
import { ref } from 'vue';

export function useLyrics() {
  const lyrics = ref('');
  const loading = ref(false);
  const themes = ref([]);

  const generateLyrics = async (prompt, genre, mood) => {
    loading.value = true;
    try {
      const response = await fetch('/api/generate-lyrics', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ prompt, genre, mood })
      });
      
      const result = await response.json();
      lyrics.value = result.lyrics;
      return result;
    } finally {
      loading.value = false;
    }
  };

  const fetchThemes = async (genre) => {
    const response = await fetch(`/api/lyrics-themes?genre=${genre}`);
    const result = await response.json();
    themes.value = result.themes;
  };

  return { lyrics, loading, themes, generateLyrics, fetchThemes };
}
```

---

## 🔧 **Error Handling**

**Common Error Responses:**
```json
{
  "detail": "GEMINI_API_KEY environment variable not set"
}
```

```json
{
  "detail": "Error generating lyrics: API quota exceeded"
}
```

**Status Codes:**
- `200` - Success
- `400` - Bad Request (invalid parameters)
- `500` - Server Error (API key issues, quota exceeded, etc.)

---

## 📊 **Updated Complete API Endpoints**

Your backend now has **11 endpoints** total:

### **Lyrics Generation (NEW)**
- `POST /generate-lyrics` - Generate lyrics with Gemini AI
- `GET /lyrics-themes` - Get theme suggestions

### **Audio Generation**
- `POST /generate-audio` - Generate audio from lyrics

### **Data Management**
- `GET /audio-files` - List all audio files
- `GET /audio-details/{file_id}` - Get specific audio details
- `GET /audio-stats` - Get usage statistics
- `DELETE /delete-audio/{file_id}` - Delete audio file

### **File Access**
- `GET /download-audio/{file_id}` - Download audio file

### **Utility**
- `GET /` - API status
- `GET /health` - Health check
- `GET /docs` - Interactive API documentation

Your my_space app now has complete **lyrics generation + audio generation** capabilities! 🎵✨