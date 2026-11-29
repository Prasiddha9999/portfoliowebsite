import logging
import os

from cryptography.fernet import InvalidToken
from django.core.exceptions import ImproperlyConfigured
from django.db import DatabaseError

from .crypto import decrypt
from .models import ApiSecret

logger = logging.getLogger(__name__)


def get_secret(name, default=None):
    try:
        token = (
            ApiSecret.objects.filter(name=name, is_active=True)
            .values_list('encrypted_value', flat=True)
            .first()
        )
    except DatabaseError:
        token = None
    if token:
        try:
            return decrypt(token)
        except (ImproperlyConfigured, InvalidToken) as exc:
            logger.error('Cannot decrypt stored secret %s: %r', name, exc)
    return os.environ.get(name) or default
