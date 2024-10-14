from django.apps import AppConfig


class AssignorConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'assignor'

    def ready(self):
        import assignor.signals  # Import the signals here
