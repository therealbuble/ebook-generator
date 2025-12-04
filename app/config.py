from pydantic_settings import BaseSettings
from functools import lru_cache

class Settings(BaseSettings):
    # API Configuration
    API_V1_STR: str = "/api/v1"
    PROJECT_NAME: str = "eBook Generator"
    
    # LLM Configuration
    GEMINI_API_KEY: str
    GEMINI_MODEL: str = "gemini-2.5-flash"
    TEMPERATURE: float = 0.7
    MAX_TOKENS: int = 8000
    
    # Vector Store
    CHROMA_PERSIST_DIR: str = "./data/chroma"
    EMBEDDING_MODEL: str = "all-MiniLM-L6-v2"
    
    # Supabase
    SUPABASE_URL: str
    SUPABASE_KEY: str
    SUPABASE_BUCKET: str = "ebooks"
    
    # Generation Settings
    CHAPTERS_MIN: int = 10
    CHAPTERS_MAX: int = 12
    PAGES_PER_CHAPTER: int = 6
    WORDS_PER_PAGE: int = 300
    
    # Retry Configuration
    MAX_RETRIES: int = 3
    RETRY_DELAY: int = 2
    
    # PDF Settings
    PAGE_WIDTH: int = 612  # Letter size
    PAGE_HEIGHT: int = 792
    MARGIN: int = 72
    
    class Config:
        env_file = ".env"
        case_sensitive = True

@lru_cache()
def get_settings() -> Settings:
    return Settings()