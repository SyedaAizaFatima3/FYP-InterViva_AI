from django.core.management.base import BaseCommand

from questions.seeding import seed_questions


class Command(BaseCommand):
    help = "Load (or reload) the built-in question bank. Existing questions with identical text are skipped."

    def handle(self, *args, **options):
        created = seed_questions()
        self.stdout.write(self.style.SUCCESS(f"Question bank ready ({created} new questions added)."))
