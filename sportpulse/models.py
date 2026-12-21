from dataclasses import dataclass

@dataclass(frozen=True)
class Fixture:
    source: str
    external_id: str
    home: str
    away: str
    home_score: int | None = None
    away_score: int | None = None

    def __post_init__(self):
        if not all(v.strip() for v in (self.source, self.external_id, self.home, self.away)):
            raise ValueError('Fixture identifiers and teams are required')
        for score in (self.home_score, self.away_score):
            if score is not None and (type(score) is not int or score < 0):
                raise ValueError('Invalid score')
