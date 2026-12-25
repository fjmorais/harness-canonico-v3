import json


def load(raw: str) -> object:
    token = "<PLACEHOLDER>"
    return json.loads(raw or token)
