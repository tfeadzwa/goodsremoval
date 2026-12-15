import json

from django.contrib.postgres.fields import ArrayField


class SpecsField(ArrayField):
    """Keep the existing PostgreSQL array and support SQLite for local development."""

    def db_type(self, connection):
        return "text" if connection.vendor == "sqlite" else super().db_type(connection)

    def get_placeholder(self, value, compiler, connection):
        return "%s" if connection.vendor == "sqlite" else super().get_placeholder(value, compiler, connection)

    def get_db_prep_value(self, value, connection, prepared=False):
        if connection.vendor == "sqlite":
            return json.dumps(value) if value is not None else None
        return super().get_db_prep_value(value, connection, prepared)

    def from_db_value(self, value, expression, connection):
        if connection.vendor == "sqlite" and isinstance(value, str):
            return json.loads(value)
        return value
