import pytest
from sportpulse.config import Settings

def test_settings(monkeypatch):
    monkeypatch.setenv('SPORTPULSE_LOG_LEVEL', 'debug')
    monkeypatch.setenv('SPORTPULSE_DATABASE', 'test.db')
    settings = Settings.from_env()
    assert settings.log_level == 'DEBUG'
    assert settings.database.name == 'test.db'

def test_invalid_level(monkeypatch):
    monkeypatch.setenv('SPORTPULSE_LOG_LEVEL', 'invalid')
    with pytest.raises(ValueError):
        Settings.from_env()
