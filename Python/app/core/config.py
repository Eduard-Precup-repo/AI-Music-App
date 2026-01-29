from pydantic_settings import BaseSettings, SettingsConfigDict
#from pathlib import Path

class Settings(BaseSettings):
    GROQ_API_KEY: str
    TAVILY_API_KEY: str
    OUTPUT_DIR: str = "C:/AIMusicApp/Python/outputs"
    FFMPEG_DIR: str = "C:/tools/ffmpeg-7.1.1-full_build-shared/bin"

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore"
    )

settings = Settings()