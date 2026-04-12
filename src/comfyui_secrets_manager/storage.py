import json
from pathlib import Path

from .crypto import encrypt, decrypt, get_data_dir


def get_secrets_path() -> Path:
    return get_data_dir() / "secrets.enc.json"


def _ensure_data_dir() -> Path:
    data_dir = get_data_dir()
    data_dir.mkdir(parents=True, exist_ok=True)
    return data_dir


def load_all_secrets() -> dict[str, str]:
    path = get_secrets_path()
    if not path.exists():
        return {}
    return dict(json.loads(path.read_text(encoding="utf-8")))


def get_secret_names() -> list[str]:
    return sorted(load_all_secrets().keys())


def store_secret(name: str, value: str) -> None:
    _ensure_data_dir()
    secrets = load_all_secrets()
    secrets[name] = encrypt(value)
    get_secrets_path().write_text(
        json.dumps(secrets, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )


def load_secret(name: str) -> str:
    secrets = load_all_secrets()
    if name not in secrets:
        raise KeyError(f"Secret '{name}' not found")
    return decrypt(secrets[name])


def delete_secret(name: str) -> None:
    secrets = load_all_secrets()
    if name in secrets:
        del secrets[name]
        get_secrets_path().write_text(
            json.dumps(secrets, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
