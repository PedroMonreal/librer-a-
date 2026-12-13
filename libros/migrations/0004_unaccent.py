# libros/migrations/0004_unaccent.py
from django.contrib.postgres.operations import UnaccentExtension  # nuevo
from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ("libros", "0003_alter_resena_options"),
    ]

    operations = [
        UnaccentExtension(),  # nuevo
    ]
