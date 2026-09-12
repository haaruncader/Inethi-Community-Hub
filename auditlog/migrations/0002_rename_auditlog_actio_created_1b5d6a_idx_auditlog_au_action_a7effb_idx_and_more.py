from django.db import migrations, models


OLD_ACTION = "auditlog_actio_created_1b5d6a_idx"
NEW_ACTION = "auditlog_au_action_a7effb_idx"
OLD_USER = "auditlog_user_created_1a2b3c_idx"
NEW_USER = "auditlog_au_user_id_90f278_idx"


def _index_names(connection, table_name):
    with connection.cursor() as cursor:
        constraints = connection.introspection.get_constraints(cursor, table_name)
    return {name for name, info in constraints.items() if info.get("index")}


def forwards(apps, schema_editor):
    AuditLog = apps.get_model("auditlog", "AuditLog")
    connection = schema_editor.connection
    table = AuditLog._meta.db_table
    existing = _index_names(connection, table)

    # The original 0001 migration created these indexes with fixed names.
    # On some MySQL databases Django/MySQL has already created the indexes
    # under the newer generated names, so a normal RenameIndex fails with
    # MySQL error 1176. Rename only when the old name is actually present;
    # otherwise keep an existing new index or create it if necessary.
    if OLD_ACTION in existing and NEW_ACTION not in existing:
        with connection.cursor() as cursor:
            cursor.execute(
                f"ALTER TABLE {schema_editor.quote_name(table)} "
                f"RENAME INDEX {schema_editor.quote_name(OLD_ACTION)} "
                f"TO {schema_editor.quote_name(NEW_ACTION)}"
            )
    elif NEW_ACTION not in existing:
        schema_editor.add_index(
            AuditLog,
            models.Index(fields=["action", "-created_at"], name=NEW_ACTION),
        )

    existing = _index_names(connection, table)
    if OLD_USER in existing and NEW_USER not in existing:
        with connection.cursor() as cursor:
            cursor.execute(
                f"ALTER TABLE {schema_editor.quote_name(table)} "
                f"RENAME INDEX {schema_editor.quote_name(OLD_USER)} "
                f"TO {schema_editor.quote_name(NEW_USER)}"
            )
    elif NEW_USER not in existing:
        schema_editor.add_index(
            AuditLog,
            models.Index(fields=["user", "-created_at"], name=NEW_USER),
        )


def backwards(apps, schema_editor):
    AuditLog = apps.get_model("auditlog", "AuditLog")
    connection = schema_editor.connection
    table = AuditLog._meta.db_table
    existing = _index_names(connection, table)

    if NEW_ACTION in existing and OLD_ACTION not in existing:
        with connection.cursor() as cursor:
            cursor.execute(
                f"ALTER TABLE {schema_editor.quote_name(table)} "
                f"RENAME INDEX {schema_editor.quote_name(NEW_ACTION)} "
                f"TO {schema_editor.quote_name(OLD_ACTION)}"
            )
    elif OLD_ACTION not in existing:
        schema_editor.add_index(
            AuditLog,
            models.Index(fields=["action", "-created_at"], name=OLD_ACTION),
        )

    existing = _index_names(connection, table)
    if NEW_USER in existing and OLD_USER not in existing:
        with connection.cursor() as cursor:
            cursor.execute(
                f"ALTER TABLE {schema_editor.quote_name(table)} "
                f"RENAME INDEX {schema_editor.quote_name(NEW_USER)} "
                f"TO {schema_editor.quote_name(OLD_USER)}"
            )
    elif OLD_USER not in existing:
        schema_editor.add_index(
            AuditLog,
            models.Index(fields=["user", "-created_at"], name=OLD_USER),
        )


class Migration(migrations.Migration):
    dependencies = [
        ("auditlog", "0001_initial"),
    ]

    operations = [
        migrations.SeparateDatabaseAndState(
            database_operations=[migrations.RunPython(forwards, backwards)],
            state_operations=[
                migrations.RenameIndex(
                    model_name="auditlog",
                    old_name=OLD_ACTION,
                    new_name=NEW_ACTION,
                ),
                migrations.RenameIndex(
                    model_name="auditlog",
                    old_name=OLD_USER,
                    new_name=NEW_USER,
                ),
            ],
        ),
    ]
