from pydantic_settings import BaseSettings
from dotenv import load_dotenv
import os

load_dotenv()

class Settings(BaseSettings):
    # Строка подключения к БД
    DATABASE_URL: str = os.getenv("DATABASE_URL", "postgresql+asyncpg://postgres:postgres@localhost:5432/auth_db")
    
    # Секретный ключ
    SECRET_KEY: str = os.getenv("SECRET_KEY", "dev-secret-key-change-in-production")
    
    # Настройки сессии (в днях)
    SESSION_EXPIRE_DAYS: int = 7
    
    class Config:
        env_file = ".env"
        extra = "ignore"  
        
settings = Settings()