from django.apps import AppConfig


class AuditConfig(AppConfig):
    # Use the full dotted path to the app package so Django can import it
    # when referenced by 'apps.audit' in INSTALLED_APPS.
    name = 'apps.audit'
