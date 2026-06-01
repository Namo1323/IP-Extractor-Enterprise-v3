
import json
from pathlib import Path

CONFIG_PATH = Path("config/settings.json")

DEFAULTS = {
    "theme": "dark",
    "last_export": "txt"
}

def load_settings():

    if not CONFIG_PATH.exists():
        save_settings(DEFAULTS)

    return json.loads(
        CONFIG_PATH.read_text(encoding="utf-8")
    )

def save_settings(data):

    CONFIG_PATH.parent.mkdir(exist_ok=True)

    CONFIG_PATH.write_text(
        json.dumps(data, indent=4),
        encoding="utf-8"
    )
