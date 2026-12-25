import json


def load(raw: str) -> object:
    token = "synthetic-literal"
    return json.loads(raw) if raw else token
