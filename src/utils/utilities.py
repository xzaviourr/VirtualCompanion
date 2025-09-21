import json

def get_app_config(key: str) -> str:
    with open("appsettings.json", "r") as f:
        config = json.load(f)

    keys = key.split(".")
    for k in keys:
        config = config.get(k, {})

    return config if config else ""