from pydantic_settings import BaseSettings,SettingsConfigDict
from dotenv import load_dotenv
import os






class Settings(BaseSettings):
    MONGODB_URL:str=os.getenv("MONGODB_URL")
    DATABASE_NAME:str = "Capstone_Project"


    model_config=SettingsConfigDict(
        env_file=".env",
        extra="ignore"

    )



settings = Settings()