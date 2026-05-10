from pathlib import Path

import yaml


def load_environment(env_name: str = "qa") -> dict:
    root_dir = Path(__file__).resolve().parent.parent
    env_file = root_dir / "config" / "environments" / f"{env_name}.yaml"

    if not env_file.exists():
        raise FileNotFoundError(f"Environment file not found: {env_file}")

    with env_file.open("r", encoding="utf-8") as file:
        return yaml.safe_load(file)
