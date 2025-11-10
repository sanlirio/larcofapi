from typing import ClassVar

from pydantic_settings import BaseSettings
from sqlalchemy.orm import declarative_base
#from sqlalchemy.ext.declarative import declarative_base

class Settings(BaseSettings):
    """
    Configurações gerais da aplicação.
    """
    API_V1_STR: str = '/api/v1'
    DB_URL: str = 'postgresql+asyncpg://postgres:sjm316@localhost:5432/faculdade'
    DBBaseModel: ClassVar  = declarative_base()
   
    JWT_SECRET: str = '5OTmZGns9VvKgM-vKSM5grUMjvKECt0AUDj3R5m6kHw'
    """import secrets
    token: str = secrets.token_urlsafe(32)
    """
    ALGORITHM: str = 'HS256'
    # 60 minutos * 24 horas * 7 dias = 1 semana
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 8 dias

    class Config:
        case_sensitive = True

settings = Settings()

