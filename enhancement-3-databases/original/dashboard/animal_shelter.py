"""Data access for the AAC animals collection.

Enhanced version of my CS-340 CRUD module. Kept the AnimalShelter class
name and the four CRUD method setup so the dashboard still
calls it the same way. The main changes are tagged with ENHANCEMENT comments
to make it easier to see what I really changed.
"""

import logging

from pymongo import MongoClient
from pymongo.errors import PyMongoError

from dashboard.config import Config

logger = logging.getLogger(__name__)


# ENHANCEMENT: custom exception so a failed database
# call raises instead of returning []. Before, the dashboard
# couldn't tell no results apart from DB down.
class DataAccessError(Exception):
    """Raised when a database operation actually fails."""


class AnimalShelter:
    """CRUD operations for the animals collection."""

    def __init__(self, config: Config):
        """Connect to MongoDB using settings from the env."""
        # ENHANCEMENT: connection info comes from config now
        # instead of credentials hardcoded in the source. Also prevents 
        # possible password breaking issues.
        self.client = MongoClient(
            host=config.mongo_host,
            port=config.mongo_port,
            username=config.mongo_user,
            password=config.mongo_password,
            authSource=config.mongo_db,
            serverSelectionTimeoutMS=5000,
        )

        # ENHANCEMENT: pymongo connects lazily,
        # I want to ensure the env settings are working before anything
        # else happens. This will force a connection to the DB to 
        # ensure that it's working.
        try:
            self.client.admin.command("ping")
        except PyMongoError as e:
            logger.error(f"Could not connect to MongoDB: {e}")
            raise DataAccessError("Could not connect to the database!")

        self.database = self.client[config.mongo_db]

        # The original version defined self.collection but never used it.
        self.collection = self.database[config.mongo_collection]

        logger.info(
            f"Connected to MongoDB database '{config.mongo_db}', "
            f"collection '{config.mongo_collection}'"
        )

    def create(self, data: dict) -> bool:
        """Insert one document. Returns True if the server acknowledged it."""
        # ENHANCEMENT: the old version only checked for
        # empty data, and threw a generic exception. Now I'm checking the type too, 
        # and using ValueError instead of a generic Exception.
        if not isinstance(data, dict) or not data:
            raise ValueError("data must be a non-empty dictionary")
        try:
            return self.collection.insert_one(data).acknowledged
        except PyMongoError as e:
            logger.error(f"Insert failed: {e}")
            raise DataAccessError("Database insert failed!")

    def read(self, query: dict) -> list:
        """Return all documents matching the query. Empty dict returns
        everything. An empty list means no results."""
        if not isinstance(query, dict):
            raise TypeError("query must be a dictionary")
        try:
            return list(self.collection.find(query))
        except PyMongoError as e:
            # ENHANCEMENT: log it and raise DataAccessError.
            logger.error(f"Read failed for query {query}: {e}")
            raise DataAccessError("Database read failed!")

    def update(self, query: dict, update_values: dict) -> int:
        """Update matching documents. Returns how many were modified."""
        if not isinstance(query, dict):
            raise TypeError("query must be a dictionary")
        if not isinstance(update_values, dict) or not update_values:
            raise ValueError("update_values must be a non-empty dictionary")
        try:
            # Still using $set so the whole doc isn't replaced.
            result = self.collection.update_many(query, {"$set": update_values})
            return result.modified_count
        except PyMongoError as e:
            logger.error(f"Update failed for query {query}: {e}")
            raise DataAccessError("Database update failed!")

    def delete(self, query: dict) -> int:
        """Delete matching documents. Returns how many were removed."""
        if not isinstance(query, dict):
            raise TypeError("query must be a dictionary")
        # ENHANCEMENT: delete_many({}) would wipe
        # the whole collection. This shouldn't be allowed with this app. So, I'm
        # having it reject empty query
        if not query:
            raise ValueError("delete requires a non-empty query")
        try:
            return self.collection.delete_many(query).deleted_count
        except PyMongoError as e:
            logger.error(f"Delete failed for query {query}: {e}")
            raise DataAccessError("Database delete failed!")

    def close(self):
        """Close the MongoDB connection."""
        # My old version never closed the connection to the DB. app.py calls this
        # on shutdown now.
        self.client.close()
        logger.info("MongoDB connection closed!")