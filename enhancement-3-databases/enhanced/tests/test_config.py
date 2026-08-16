"""Tests for config"""

import pytest

from dashboard.config import load_config

GOOD_ENV = {
    "MONGO_USER": "test_user",
    "MONGO_PASSWORD": "test_pass",
    "MONGO_HOST": "testhost",
    "MONGO_PORT": "27017",
    "MONGO_DB": "test_db",
    "MONGO_COLLECTION": "test_col",
}

# Using monkeypatch from pytest to make temp changes to the env for testing
def test_load_config_with_complete_env(monkeypatch):
    for key, value in GOOD_ENV.items():
        monkeypatch.setenv(key, value)
    config = load_config()
    assert config.mongo_user == "test_user"
    # Env vars are strings. The port should come back as an int.
    assert config.mongo_port == 27017


def test_missing_vars_raise_with_names(monkeypatch):
    for key in GOOD_ENV:
        monkeypatch.delenv(key, raising=False)
    with pytest.raises(RuntimeError) as excinfo:
        load_config()
    # Should have useful error message
    for key in GOOD_ENV:
        assert key in str(excinfo.value)