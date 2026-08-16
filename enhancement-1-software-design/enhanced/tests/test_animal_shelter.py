"""Tests for the data-access layer, using a mocked MongoClient.

This way the validation and error handling can be tested on their own.
You can test it without the DB running and verify if an issue is from the client side.
"""

from unittest.mock import patch

import pytest
from pymongo.errors import PyMongoError

from dashboard.animal_shelter import AnimalShelter, DataAccessError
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
def shelter():
    """Setup AnimalShelter with a fake MongoClient."""
    with patch("dashboard.animal_shelter.MongoClient"):
        yield AnimalShelter(FAKE_CONFIG)

def test_read_rejects_non_dict(shelter):
    with pytest.raises(TypeError):
        shelter.read("animal_type Dog")
    # Bad input should never reach the database.
    shelter.collection.find.assert_not_called()


def test_delete_rejects_empty_query(shelter):
    with pytest.raises(ValueError):
        shelter.delete({})
    shelter.collection.delete_many.assert_not_called()


def test_read_failure_raises_data_access_error(shelter):
    shelter.collection.find.side_effect = PyMongoError("boom")
    with pytest.raises(DataAccessError):
        shelter.read({})


def test_read_returns_documents(shelter):
    fake_docs = [{"name": "Rex"}, {"name": "Bella"}]
    shelter.collection.find.return_value = fake_docs
    assert shelter.read({}) == fake_docs