from langchain.prompts import PromptTemplate
from langchain.chains import LLMChain
from langchain_google_genai import ChatGoogleGenerativeAI
from pydantic import ValidationError
import json
from typing import Dict, Any
from app.models import OutlineSchema
from app.prompts.outline_prompts import (
    OUTLINE_GENERATION_PROMPT,
    OUTLINE_VALIDATION_PROMPT
)
from app.utils.retry import retry_with_backoff
from app.config import get_settings

settings = get_settings()

class OutlineChain:
    """Chain for generating structured book outlines"""
    
    def __init__(self):
        self.llm = ChatGoogleGenerativeAI(
            model=settings.GEMINI_MODEL,
            temperature=settings.TEMPERATURE,
            google_api_key=settings.GEMINI_API_KEY,
            max_output_tokens=settings.MAX_TOKENS
        )
        
        self.generation_prompt = PromptTemplate(
            input_variables=["title", "description", "target_audience", "tone"],
            template=OUTLINE_GENERATION_PROMPT
        )
        
        self.validation_prompt = PromptTemplate(
            input_variables=["outline"],
            template=OUTLINE_VALIDATION_PROMPT
        )
        
        self.generation_chain = LLMChain(
            llm=self.llm,
            prompt=self.generation_prompt
        )
        
        self.validation_chain = LLMChain(
            llm=self.llm,
            prompt=self.validation_prompt
        )
    
    @retry_with_backoff(max_retries=3)
    async def generate_outline(
        self,
        title: str,
        description: str = "",
        target_audience: str = "general readers",
        tone: str = "professional"
    ) -> OutlineSchema:
        """Generate a validated outline"""
        
        # Generate initial outline
        response = await self.generation_chain.ainvoke({
            "title": title,
            "description": description or f"A comprehensive guide about {title}",
            "target_audience": target_audience,
            "tone": tone
        })
        
        # Extract and clean the response
        raw_outline = response['text'].strip()
        
        # Remove markdown code fences if present
        if raw_outline.startswith("```"):
            raw_outline = raw_outline.split("```")[1]
            if raw_outline.startswith("json"):
                raw_outline = raw_outline[4:]
        
        raw_outline = raw_outline.strip()
        
        # Parse JSON
        try:
            outline_dict = json.loads(raw_outline)
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid JSON response: {e}")
        
        # Validate with Pydantic
        try:
            validated_outline = OutlineSchema(**outline_dict)
        except ValidationError as e:
            # If validation fails, try to fix common issues
            validated_outline = await self._fix_outline(outline_dict, str(e))
        
        # Optional: Run validation chain for quality check
        validation_response = await self.validation_chain.ainvoke({
            "outline": validated_outline.model_dump_json(indent=2)
        })
        
        # Check if validator suggests improvements
        if "corrected" in validation_response['text'].lower():
            # Extract and re-validate
            corrected_json = self._extract_json(validation_response['text'])
            validated_outline = OutlineSchema(**corrected_json)
        
        return validated_outline
    
    async def _fix_outline(self, outline_dict: Dict, error: str) -> OutlineSchema:
        """Attempt to fix validation errors"""
        
        # Common fixes
        if 'chapters' in outline_dict:
            # Ensure chapter count is correct
            chapters = outline_dict['chapters']
            if len(chapters) < 10:
                # Extend chapters
                last_num = len(chapters)
                while len(chapters) < 10:
                    chapters.append({
                        "chapter_number": last_num + 1,
                        "title": f"Additional Topic {last_num + 1}",
                        "subsections": [
                            {"title": "Overview", "key_points": ["Point 1", "Point 2"]},
                            {"title": "Deep Dive", "key_points": ["Point 1", "Point 2"]}
                        ]
                    })
                    last_num += 1
            
            elif len(chapters) > 12:
                # Trim chapters
                chapters = chapters[:12]
            
            outline_dict['chapters'] = chapters
        
        # Ensure required fields
        if 'tone' not in outline_dict:
            outline_dict['tone'] = 'professional'
        
        if 'key_themes' not in outline_dict or len(outline_dict['key_themes']) < 3:
            outline_dict['key_themes'] = [
                "Core concepts",
                "Practical applications",
                "Best practices"
            ]
        
        # Try validation again
        try:
            return OutlineSchema(**outline_dict)
        except ValidationError:
            raise ValueError(f"Could not fix outline validation errors: {error}")
    
    def _extract_json(self, text: str) -> Dict[str, Any]:
        """Extract JSON from text that might contain markdown or other content"""
        
        # Try to find JSON in markdown code blocks
        if "```json" in text:
            parts = text.split("```json")
            if len(parts) > 1:
                json_part = parts[1].split("```")[0]
                return json.loads(json_part.strip())
        
        if "```" in text:
            parts = text.split("```")
            if len(parts) > 1:
                json_part = parts[1]
                return json.loads(json_part.strip())
        
        # Try to find JSON object directly
        start = text.find("{")
        end = text.rfind("}")
        if start != -1 and end != -1:
            return json.loads(text[start:end+1])
        
        raise ValueError("Could not extract JSON from response")