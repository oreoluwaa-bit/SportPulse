import os
from dataclasses import dataclass
from pathlib import Path

@dataclass(frozen=True)
class Settings:
    database: Path
    log_level: str

    @classmethod
    def from_env(cls):
        level = os.getenv('SPORTPULSE_LOG_LEVEL', 'INFO').upper()
        if level not in {'DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL'}:
            raise ValueError('Invalid log level')
        return cls(Path(os.getenv('SPORTPULSE_DATABASE', 'sportpulse.db')), level)
