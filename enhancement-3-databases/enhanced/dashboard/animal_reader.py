"""Read-only data access for the AAC animals collection.

New file for the CS-499 database enhancement. The dashboard only ever
reads, but my old AnimalShelter class also gave it the ability to create, update, and
delete anyway. This class replaces it with just the operations the
dashboard actually uses. This also matches the read-only database account
it connects as. I wanted to follow least privilege in the code and in the database.
"""

import logging

from pymongo import MongoClient
from pymongo.errors import PyMongoError

from dashboard.config import Config

logger = logging.getLogger(__name__)


# Moved over from my old animal_shelter module. Same idea as before, a
# failed database call raises instead of returning [] so the dashboard
# can tell no results apart from the DB being down.
class DataAccessError(Exception):
    """Raised when a database operation actually fails."""


# Return only the fields needed by the dashboard and exclude MongoDB's _id field.
DASHBOARD_FIELDS = {
    "_id": 0,
    "animal_id": 1,
    "name": 1,
    "animal_type": 1,
    "breed": 1,
    "color": 1,
    "sex_upon_outcome": 1,
    "age_upon_outcome": 1,
    "outcome_type": 1,
    "location_lat": 1,
    "location_long": 1,
}


class AnimalReader:
    """Read operations for the animals collection."""

    def __init__(self, config: Config):
        """Connect to MongoDB using settings from the env."""
        # Same connection setup as my old module.
        # Connect with the dashboard's collection-scoped read-only account.
        self.client = MongoClient(
            host=config.mongo_host,
            port=config.mongo_port,
            username=config.mongo_user,
            password=config.mongo_password,
            authSource=config.mongo_db,
            serverSelectionTimeoutMS=5000,
        )

        # pymongo connects lazily, I want to know the env settings are
        # good before anything else happens. This forces a connection.
        try:
            self.client.admin.command("ping")
        except PyMongoError as e:
            logger.error(f"Could not connect to MongoDB: {e}")
            raise DataAccessError("Could not connect to the database!")

        self.database = self.client[config.mongo_db]
        self.collection = self.database[config.mongo_collection]

        logger.info(
            f"Connected to MongoDB database '{config.mongo_db}', "
            f"collection '{config.mongo_collection}'"
        )

    def find_animals(self, query: dict) -> list:
        """Return matching documents with only the dashboard fields.
        Empty dict returns everything. An empty list means no results."""
        if not isinstance(query, dict):
            raise TypeError("query must be a dictionary")
        try:
            # Apply the fixed dashboard projection to every find.
            return list(self.collection.find(query, DASHBOARD_FIELDS))
        except PyMongoError as e:
            logger.error(f"Read failed for query {query}: {e}")
            raise DataAccessError("Database read failed!")

    def get_breed_summary(self, query: dict, limit: int = 10) -> list:
        """Count animals by breed for the given filter, biggest first.

        Returns a list with at most limit rows.
        """
        if not isinstance(query, dict):
            raise TypeError("query must be a dictionary")

        # Aggregate breed counts in MongoDB and return at most limit summary rows.
        pipeline = [
            {"$match": query},
            {"$group": {"_id": "$breed", "count": {"$sum": 1}}},
            # The second sort key keeps ties in a steady order.
            {"$sort": {"count": -1, "_id": 1}},
            {"$limit": limit},
        ]
        try:
            return list(self.collection.aggregate(pipeline))
        except PyMongoError as e:
            logger.error(f"Breed summary failed for query {query}: {e}")
            raise DataAccessError("Database aggregation failed!")

    def close(self):
        """Close the MongoDB connection."""
        self.client.close()
        logger.info("MongoDB connection closed!")