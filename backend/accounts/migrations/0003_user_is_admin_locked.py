from django.db import migrations, models


def mark_existing_inactive_users_locked(apps, schema_editor):
    User = apps.get_model("accounts", "User")
    User.objects.using(schema_editor.connection.alias).filter(is_active=False).update(
        is_admin_locked=True
    )


class Migration(migrations.Migration):
    dependencies = [
        ("accounts", "0002_user_last_seen"),
    ]

    operations = [
        migrations.AddField(
            model_name="user",
            name="is_admin_locked",
            field=models.BooleanField(
                default=False,
                help_text="Google Login và xác thực email không thể tự mở khóa tài khoản này.",
                verbose_name="Tài khoản bị Admin khóa",
            ),
        ),
        migrations.RunPython(
            mark_existing_inactive_users_locked,
            migrations.RunPython.noop,
        ),
    ]
