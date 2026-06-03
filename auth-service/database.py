from beanie import init_beanie
from motor.motor_asyncio import AsyncIOMotorClient
import os
from .models import User

async def init_database():
    """Initialize database connection and Beanie ODM"""
    mongo_uri = os.environ.get("MONGO_URI", "mongodb://localhost:27017")
    database_name = os.environ.get("DATABASE_NAME", "alertify_auth")

    # Create Motor client
    client = AsyncIOMotorClient(mongo_uri)

    # Initialize Beanie with the database
    database = client[database_name]
    await init_beanie(database=database, document_models=[User])

    return database

# Global database instance
db = None

async def get_database():
    """Get database instance"""
    global db
    if db is None:
        db = await init_database()
    return db
