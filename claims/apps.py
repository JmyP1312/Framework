from django.apps import AppConfig
from django.db.backends.signals import connection_created


def register_casefold(sender, connection, **kwargs):
    if connection.vendor == "sqlite":
        connection.connection.create_function("CASEFOLD", 1, str.casefold)


class ClaimsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "claims"
    verbose_name = "Страховые заявки"

    def ready(self):
        connection_created.connect(
            register_casefold,
            dispatch_uid="claims.register_casefold",
        )
