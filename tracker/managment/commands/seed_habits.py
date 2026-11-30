from django.core.management.base import BaseCommand
from tracker.models import Habit

HABITS = [
    ("Morning organization", "🌅", 1),
    ("2h focused study, phone-free", "🎯", 2),
    ("Library deep work (16:00-20:00)", "📚", 3),
    ("No unclaimed time after 12:00", "⏳", 4),
    ("No sugar", "🚫", 5),
    ("No wheat products", "🌾", 6),
    ("Hydration", "💧", 7),
    ("Nightly reflection", "🌙", 8),
]


class Command(BaseCommand):
    help = "Seed default habits"

    def handle(self, *args, **options):
        created = 0
        for name, icon, order in HABITS:
            _, was_created = Habit.objects.get_or_create(
                name=name, defaults={"icon": icon, "order": order}
            )
            created += was_created
        self.stdout.write(self.style.SUCCESS(
            f"Done. {created} new, {Habit.objects.count()} total."))
