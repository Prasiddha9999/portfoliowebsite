from cryptography.fernet import InvalidToken
from django import forms
from django.contrib import admin
from django.core.exceptions import ImproperlyConfigured, ValidationError
from django.utils.decorators import method_decorator
from django.views.decorators.debug import sensitive_post_parameters

from .crypto import encrypt
from .models import ApiSecret

MASK = '••••'


class ApiSecretAdminForm(forms.ModelForm):
    value = forms.CharField(
        widget=forms.PasswordInput(render_value=False),
        required=False,
    )

    class Meta:
        model = ApiSecret
        fields = ['name', 'value', 'description', 'is_active']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance._state.adding:
            self.fields['value'].required = True
        else:
            self.fields['value'].help_text = 'Leave blank to keep the current value.'
        self._encrypted_value = None

    def clean_value(self):
        value = self.cleaned_data['value']
        if value:
            try:
                self._encrypted_value = encrypt(value)
            except ImproperlyConfigured as exc:
                raise ValidationError(str(exc)) from exc
        return value

    def save(self, commit=True):
        if self._encrypted_value:
            self.instance.encrypted_value = self._encrypted_value
        return super().save(commit=commit)


@admin.register(ApiSecret)
class ApiSecretAdmin(admin.ModelAdmin):
    form = ApiSecretAdminForm
    fields = ['name', 'value', 'description', 'is_active', 'updated_at', 'updated_by']
    readonly_fields = ['updated_at', 'updated_by']
    list_display = ['name', 'masked_value', 'is_active', 'updated_at', 'updated_by']
    list_filter = ['is_active']
    search_fields = ['name', 'description']

    def _is_superuser(self, request):
        return request.user.is_active and request.user.is_superuser

    def has_module_permission(self, request):
        return self._is_superuser(request)

    def has_view_permission(self, request, obj=None):
        return self._is_superuser(request)

    def has_add_permission(self, request):
        return self._is_superuser(request)

    def has_change_permission(self, request, obj=None):
        return self._is_superuser(request)

    def has_delete_permission(self, request, obj=None):
        return self._is_superuser(request)

    @method_decorator(sensitive_post_parameters('value'))
    def changeform_view(self, request, object_id=None, form_url='', extra_context=None):
        return super().changeform_view(request, object_id, form_url, extra_context)

    @admin.display(description='Value')
    def masked_value(self, obj):
        try:
            plaintext = obj.get_value()
        except (ImproperlyConfigured, InvalidToken):
            return 'unreadable'
        if len(plaintext) <= 8:
            return MASK
        return MASK + plaintext[-4:]

    def save_model(self, request, obj, form, change):
        obj.updated_by = request.user
        super().save_model(request, obj, form, change)
