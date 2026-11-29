from django.conf import settings
from django.core.validators import RegexValidator
from django.db import models

from .crypto import decrypt


class ApiSecret(models.Model):
    name = models.CharField(
        max_length=100,
        unique=True,
        validators=[
            RegexValidator(
                r'^[A-Z][A-Z0-9_]*$',
                'Use uppercase letters, digits and underscores, e.g. GOOGLE_API_KEY.',
            )
        ],
    )
    encrypted_value = models.TextField(editable=False)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    updated_at = models.DateTimeField(auto_now=True)
    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        editable=False,
        on_delete=models.SET_NULL,
        related_name='+',
    )

    class Meta:
        ordering = ['name']
        verbose_name = 'API secret'
        verbose_name_plural = 'API secrets'

    def __str__(self):
        return self.name

    def get_value(self):
        return decrypt(self.encrypted_value)
