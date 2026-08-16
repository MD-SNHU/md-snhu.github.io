"""Tests for the read-only data-access layer, using a mocked MongoClient.

The validation and error handling are tested without requiring a running
database. The database enhancement adds tests for the fixed projection
and the aggregation pipeline.
"""

from unittest.mock import patch

import pytest
from pymongo.errors import PyMongoError

from dashboard.animal_reader import (AnimalReader, DASHBOARD_FIELDS,
                                     DataAccessError)
from dashboard.config import Config

FAKE_CONFIG = Config(
    mongo_user="test_user",
    mongo_password="test_pass",
    mongo_host="testhost",
    mongo_port=27017,
    mongo_db="test_db",
    mongo_collection="test_col",
)


@pytest.fixture
def reader():
    """Setup AnimalReader with a fake MongoClient."""
    with patch("dashboard.animal_reader.MongoClient"):
        yield AnimalReader(FAKE_CONFIG)


def test_find_rejects_non_dict(reader):
    with pytest.raises(TypeError):
        reader.find_animals("animal_type Dog")
    # Bad input should never reach the database.
    reader.collection.find.assert_not_called()


def test_find_applies_dashboard_projection(reader):
    # Verify that every find uses the fixed dashboard projection.
    query = {"animal_type": "Dog"}
    reader.find_animals(query)
    reader.collection.find.assert_called_once_with(query, DASHBOARD_FIELDS)


def test_find_returns_documents(reader):
    fake_docs = [{"name": "Rex"}, {"name": "Bella"}]
    reader.collection.find.return_value = fake_docs
    assert reader.find_animals({}) == fake_docs


def test_find_failure_raises_data_access_error(reader):
    reader.collection.find.side_effect = PyMongoError("boom")
    with pytest.raises(DataAccessError):
        reader.find_animals({})


def test_breed_summary_rejects_non_dict(reader):
    with pytest.raises(TypeError):
        reader.get_breed_summary("animal_type Dog")
    reader.collection.aggregate.assert_not_called()


def test_breed_summary_pipeline_shape(reader):
    # The pipeline should match on the query it was given and stop at
    # the limit. Checking the stages that matter instead of the whole
    # pipeline word for word.
    query = {"animal_type": "Dog"}
    reader.get_breed_summary(query, limit=10)

    pipeline = reader.collection.aggregate.call_args.args[0]
    assert pipeline[0] == {"$match": query}
    assert pipeline[-1] == {"$limit": 10}


def test_breed_summary_returns_rows(reader):
    fake_rows = [{"_id": "Labrador Retriever Mix", "count": 12},
                 {"_id": "Newfoundland", "count": 3}]
    reader.collection.aggregate.return_value = fake_rows
    assert reader.get_breed_summary({}) == fake_rows


def test_breed_summary_failure_raises_data_access_error(reader):
    reader.collection.aggregate.side_effect = PyMongoError("boom")
    with pytest.raises(DataAccessError):
        reader.get_breed_summary({})