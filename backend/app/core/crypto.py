from cryptography.fernet import Fernet

from app.core.config import get_settings

settings = get_settings()
fernet = Fernet(settings.api_key_encryption_key.encode("utf-8"))


def encrypt_api_key(api_key: str) -> str:
    return fernet.encrypt(api_key.encode("utf-8")).decode("utf-8")


def decrypt_api_key(encrypted_api_key: str) -> str:
    return fernet.decrypt(encrypted_api_key.encode("utf-8")).decode("utf-8")
