from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True
    dependencies = []
    operations = [
        migrations.CreateModel(
            name="QuestionBank",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("text", models.TextField()),
                ("category", models.CharField(choices=[("technical", "Technical"), ("coding", "Coding"), ("hr", "HR"), ("behavioral", "Behavioral"), ("general", "General"), ("communication", "Communication Skills")], db_index=True, max_length=20)),
                ("difficulty", models.CharField(choices=[("beginner", "Beginner"), ("intermediate", "Intermediate"), ("advanced", "Advanced")], db_index=True, max_length=15)),
                ("job_role", models.CharField(db_index=True, help_text='Use "General" for any role', max_length=80)),
                ("industry", models.CharField(db_index=True, default="Information Technology", max_length=80)),
                ("keywords", models.JSONField(default=list, help_text="Concepts a strong answer is expected to mention")),
                ("key_points", models.JSONField(default=list, help_text="Outline of what a strong answer covers")),
                ("tags", models.JSONField(blank=True, default=list)),
                ("is_active", models.BooleanField(default=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
            ],
            options={"ordering": ["job_role", "category", "difficulty", "id"],
                     "indexes": [models.Index(fields=["job_role", "category", "difficulty"], name="questions_q_job_rol_idx")]},
        ),
    ]
