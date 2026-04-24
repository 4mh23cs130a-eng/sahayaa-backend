"""
MongoDB Database Connection
Using Motor for async operations
"""

from typing import Optional

from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase

from app.config import settings


class Database:
    """MongoDB database connection manager."""

    _client: Optional[AsyncIOMotorClient] = None
    _db: Optional[AsyncIOMotorDatabase] = None

    @classmethod
    async def connect(cls) -> bool:
        """Establish database connection and report whether ping succeeded."""

        if cls._client is not None:
            try:
                await cls._client.admin.command("ping")
                return True
            except Exception:
                return False

        cls._client = AsyncIOMotorClient(
            settings.mongo_uri,
            serverSelectionTimeoutMS=5000,
            connectTimeoutMS=5000,
        )
        cls._db = cls._client[settings.database_name]

        try:
            await cls._client.admin.command("ping")
            print(f"Connected to MongoDB: {settings.database_name}")
            return True
        except Exception as exc:
            print(f"Failed to connect to MongoDB: {exc}")
            return False

    @classmethod
    async def disconnect(cls) -> None:
        """Close database connection."""

        if cls._client is not None:
            cls._client.close()
            cls._client = None
            cls._db = None
            print("Disconnected from MongoDB")

    @classmethod
    def get_db(cls) -> AsyncIOMotorDatabase:
        """Get database instance."""

        if cls._db is None:
            raise Exception("Database not connected. Call connect() first.")
        return cls._db

    @classmethod
    def get_client(cls) -> AsyncIOMotorClient:
        """Get MongoDB client instance."""

        if cls._client is None:
            raise Exception("Database not connected. Call connect() first.")
        return cls._client


async def get_database() -> AsyncIOMotorDatabase:
    """FastAPI dependency to get the database instance."""

    return Database.get_db()
