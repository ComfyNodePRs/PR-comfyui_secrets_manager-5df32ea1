"""Tests for `comfyui_secrets_manager` package."""

import json

import pytest

from src.comfyui_secrets_manager.crypto import encrypt, decrypt, load_or_generate_key


class TestCrypto:
    @pytest.fixture(autouse=True)
    def _setup_temp_data_dir(self, tmp_path, monkeypatch):
        monkeypatch.setattr("src.comfyui_secrets_manager.crypto.get_data_dir", lambda: tmp_path / "sm")

    def test_key_generated_on_first_call(self, tmp_path):
        data_dir = tmp_path / "sm"
        data_dir.mkdir()
        key = load_or_generate_key()
        assert (data_dir / ".key").exists()
        assert len(key) > 0

    def test_key_reused_on_subsequent_calls(self, tmp_path):
        key1 = load_or_generate_key()
        key2 = load_or_generate_key()
        assert key1 == key2

    def test_encrypt_decrypt_roundtrip(self):
        plaintext = "my-super-secret-api-key-12345"
        ciphertext = encrypt(plaintext)
        assert ciphertext != plaintext
        assert decrypt(ciphertext) == plaintext

    def test_encrypt_different_each_time(self):
        plaintext = "same-value"
        assert encrypt(plaintext) != encrypt(plaintext)

    def test_key_file_permissions(self, tmp_path):
        key_path = tmp_path / "sm" / ".key"
        load_or_generate_key()
        assert key_path.stat().st_mode & 0o777 == 0o600


class TestStorage:
    @pytest.fixture(autouse=True)
    def _setup_temp_data_dir(self, tmp_path, monkeypatch):
        monkeypatch.setattr("src.comfyui_secrets_manager.crypto.get_data_dir", lambda: tmp_path / "sm")
        monkeypatch.setattr("src.comfyui_secrets_manager.storage.get_data_dir", lambda: tmp_path / "sm")

    def test_store_and_load_secret(self):
        from src.comfyui_secrets_manager.storage import store_secret, load_secret
        store_secret("my-key", "secret-value")
        assert load_secret("my-key") == "secret-value"

    def test_secret_names_sorted(self):
        from src.comfyui_secrets_manager.storage import store_secret, get_secret_names
        store_secret("zebra", "val1")
        store_secret("alpha", "val2")
        store_secret("middle", "val3")
        assert get_secret_names() == ["alpha", "middle", "zebra"]

    def test_overwrite_secret(self):
        from src.comfyui_secrets_manager.storage import store_secret, load_secret
        store_secret("key", "old")
        store_secret("key", "new")
        assert load_secret("key") == "new"

    def test_load_missing_secret_raises(self):
        from src.comfyui_secrets_manager.storage import load_secret
        with pytest.raises(KeyError, match="not_found"):
            load_secret("not_found")

    def test_delete_secret(self):
        from src.comfyui_secrets_manager.storage import store_secret, load_secret, delete_secret, get_secret_names
        store_secret("del-me", "value")
        assert "del-me" in get_secret_names()
        delete_secret("del-me")
        assert "del-me" not in get_secret_names()
        with pytest.raises(KeyError):
            load_secret("del-me")

    def test_delete_nonexistent_no_error(self):
        from src.comfyui_secrets_manager.storage import delete_secret
        delete_secret("ghost")  # should not raise

    def test_secrets_file_encrypted(self, tmp_path):
        from src.comfyui_secrets_manager.storage import store_secret
        store_secret("check", "plaintext-password")
        path = tmp_path / "sm" / "secrets.enc.json"
        content = path.read_text()
        assert "plaintext-password" not in content
        data = json.loads(content)
        assert "check" in data
        assert data["check"] != "plaintext-password"

    def test_empty_names_when_no_secrets(self):
        from src.comfyui_secrets_manager.storage import get_secret_names
        assert get_secret_names() == []
