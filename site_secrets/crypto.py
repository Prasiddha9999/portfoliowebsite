import os

from cryptography.fernet import Fernet
from django.core.exceptions import ImproperlyConfigured

KEY_ENV_VAR = 'SECRETS_ENCRYPTION_KEY'
GENERATE_HINT = (
    'Generate one with: python -c "from cryptography.fernet import Fernet; '
    'print(Fernet.generate_key().decode())"'
)


def _fernet():
    key = os.environ.get(KEY_ENV_VAR)
    if not key:
        raise ImproperlyConfigured(f'{KEY_ENV_VAR} is not set. {GENERATE_HINT}')
    try:
        return Fernet(key)
    except ValueError as exc:
        raise ImproperlyConfigured(f'{KEY_ENV_VAR} is not a valid Fernet key. {GENERATE_HINT}') from exc


def encrypt(plaintext):
    return _fernet().encrypt(plaintext.encode()).decode()


def decrypt(token):
    return _fernet().decrypt(token.encode()).decode()
