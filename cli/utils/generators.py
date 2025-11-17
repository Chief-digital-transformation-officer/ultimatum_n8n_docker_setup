"""Generators for passwords, keys, and other random values"""

import secrets
import string
import uuid


def generate_password(length: int = 16) -> str:
    """Генерация безопасного пароля"""
    alphabet = string.ascii_letters + string.digits
    password = ''.join(secrets.choice(alphabet) for _ in range(length))
    return password


def generate_encryption_key() -> str:
    """Генерация encryption key для N8N"""
    return str(uuid.uuid4())


def generate_random_string(length: int = 32) -> str:
    """Генерация случайной строки"""
    alphabet = string.ascii_letters + string.digits
    return ''.join(secrets.choice(alphabet) for _ in range(length))

