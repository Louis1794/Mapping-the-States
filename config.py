import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-only-change-me")
    MONGODB_URI = os.environ.get("MONGO_URI", "mongodb://localhost:27017/policy_tracker")
    NEWS_API_KEY = os.environ.get("NEWS_API_KEY")
    CACHE_TTL_SECONDS = 3600
