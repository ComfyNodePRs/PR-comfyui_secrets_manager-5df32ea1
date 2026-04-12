from pathlib import Path

from cryptography.fernet import Fernet


def get_data_dir() -> Path:
    try:
        import folder_paths  # type: ignore[import-not-found]
        return Path(folder_paths.get_user_directory()) / "secrets_manager"
    except (ImportError, AttributeError):
        return Path.home() / ".comfyui" / "secrets_manager"


def get_key_path() -> Path:
    return get_data_dir() / ".key"


def _ensure_data_dir() -> Path:
    data_dir = get_data_dir()
    data_dir.mkdir(parents=True, exist_ok=True)
    return data_dir


def load_or_generate_key() -> bytes:
    key_path = get_key_path()
    _ensure_data_dir()
    if key_path.exists():
        return key_path.read_bytes()
    key = Fernet.generate_key()
    key_path.write_bytes(key)
    key_path.chmod(0o600)
    return key


def get_fernet() -> Fernet:
    return Fernet(load_or_generate_key())


def encrypt(plaintext: str) -> str:
    return get_fernet().encrypt(plaintext.encode()).decode()


def decrypt(ciphertext: str) -> str:
    return get_fernet().decrypt(ciphertext.encode()).decode()
