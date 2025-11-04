import google.generativeai as genai
from config import settings
import logging
from typing import Optional

logger = logging.getLogger(__name__)

class LyricsService:
    
    def __init__(self):
        if settings.GEMINI_API_KEY:
            genai.configure(api_key=settings.GEMINI_API_KEY)
            self.model = genai.GenerativeModel('gemini-2.5-flash')
        else:
            self.model = None
            logger.warning("GEMINI_API_KEY not set - lyrics generation will not work")
    
    def generate_lyrics(self, topic: str, description: str = "") -> str:
        """
        Generate song lyrics using Gemini AI
        
        Args:
            topic: Song name or main topic
            description: Additional description or context for the song
        
        Returns:
            Generated lyrics as a string
        """
        if not self.model:
            raise Exception("Gemini API key not configured")
        
        # Build the prompt for Gemini
        system_prompt = self._build_lyrics_prompt(topic, description)
        
        try:
            logger.info(f"Generating lyrics for topic: {topic}")
            
            response = self.model.generate_content(system_prompt)
            
            if response.text:
                lyrics = response.text.strip()
                logger.info(f"Generated lyrics of length: {len(lyrics)} characters")
                return lyrics
            else:
                raise Exception("No lyrics generated from Gemini")
                
        except Exception as e:
            logger.error(f"Error generating lyrics: {str(e)}")
            raise Exception(f"Failed to generate lyrics: {str(e)}")
    
    def _build_lyrics_prompt(self, topic: str, description: str) -> str:
        """Build a simple prompt for lyrics generation"""
        
        base_prompt = f"""
You are a professional songwriter. Create original song lyrics for a song titled "{topic}".

{f"Additional context: {description}" if description else ""}

**Instructions:**
1. Create original, creative lyrics that capture the theme
2. Use proper song structure with clear sections: [Verse 1], [Chorus], [Verse 2], [Chorus], [Bridge], [Chorus]
3. Make the lyrics flow naturally and be singable
4. Include good rhyme schemes
5. Keep the lyrics between 100-500 characters for audio generation compatibility
6. Make the content appropriate for all audiences
7. Be creative and avoid clichés

**Format the output exactly like this:**
[Verse 1]
Your verse lyrics here
Each line on a new line

[Chorus]
Your chorus lyrics here
Each line on a new line

[Verse 2]
Your second verse here

[Chorus]
Repeat the chorus

[Bridge]
Bridge lyrics here

[Chorus]
Final chorus

Please generate the lyrics now:
"""
        
        return base_prompt
    
    def suggest_lyrics_themes(self, genre: str = "") -> list:
        """
        Generate theme suggestions for lyrics based on genre
        """
        if not self.model:
            # Fallback themes if Gemini is not available
            return [
                "Love and relationships",
                "Dreams and aspirations",
                "Overcoming challenges",
                "Friendship and loyalty",
                "Adventure and exploration",
                "Self-discovery",
                "Nostalgia and memories",
                "Hope and inspiration"
            ]
        
        try:
            prompt = f"""
Generate 8 creative and inspiring song theme ideas for {genre if genre else 'contemporary'} music.
Each theme should be:
- Original and engaging
- Suitable for songwriting
- Emotionally resonant
- Brief (2-5 words each)

Format as a simple list, one theme per line, no numbers or bullets:
"""
            
            response = self.model.generate_content(prompt)
            
            if response.text:
                themes = [theme.strip() for theme in response.text.strip().split('\n') if theme.strip()]
                return themes[:8]  # Limit to 8 themes
            else:
                # Fallback if generation fails
                return self._get_fallback_themes(genre)
                
        except Exception as e:
            logger.error(f"Error generating theme suggestions: {str(e)}")
            return self._get_fallback_themes(genre)
    
    def _get_fallback_themes(self, genre: str) -> list:
        """Fallback themes when Gemini is not available"""
        base_themes = [
            "Love and heartbreak",
            "Dreams and ambitions",
            "Freedom and rebellion",
            "Friendship and unity",
            "Life's journey",
            "Hope and resilience",
            "Memories and nostalgia",
            "Self-empowerment"
        ]
        
        genre_specific = {
            "rock": ["Breaking free", "Standing strong", "Wild nights", "Electric energy"],
            "pop": ["Dancing all night", "Summer romance", "Chasing dreams", "Feel-good vibes"],
            "jazz": ["Midnight blues", "Smooth romance", "City lights", "Soulful moments"],
            "country": ["Small town life", "Family values", "Open roads", "Simple pleasures"],
            "hip-hop": ["Street wisdom", "Rising up", "Real talk", "Making moves"],
            "folk": ["Nature's beauty", "Simple truths", "Wandering soul", "Ancient stories"]
        }
        
        if genre.lower() in genre_specific:
            return genre_specific[genre.lower()] + base_themes[:4]
        
        return base_themes

# Create a global instance
lyrics_service = LyricsService()