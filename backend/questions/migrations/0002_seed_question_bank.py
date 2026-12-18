from django.db import migrations


def load(apps, schema_editor):
    from questions.seeding import seed_questions
    seed_questions(apps.get_model("questions", "QuestionBank"))


class Migration(migrations.Migration):
    dependencies = [("questions", "0001_initial")]
    operations = [migrations.RunPython(load, migrations.RunPython.noop)]
