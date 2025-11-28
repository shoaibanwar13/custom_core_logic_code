from django.core.management.base import BaseCommand
from django.db import transaction
from crawl.models import Task  # ✅ works now, since Django loads app configs


class Command(BaseCommand):
    help = "Update storage_house_url in Task.add_data from vividmindai.com to follow4follow.site"

    def handle(self, *args, **options):
        OLD_URL = "https://storagehouse.vividmindai.com/storagehouse/api/upload/"
        NEW_URL = "http://storagehouse.follow4follow.site:8080/storagehouse/api/upload/"
        updated_count = 0

        with transaction.atomic():
            tasks = Task.objects.all()
            for task in tasks:
                add_data = getattr(task, "add_data", None)
                if not add_data or not isinstance(add_data, dict):
                    continue

                storage_url = add_data.get("storage_house_url")
                if storage_url == OLD_URL:
                    add_data["storage_house_url"] = NEW_URL
                    task.add_data = add_data
                    task.save(update_fields=["add_data"])
                    updated_count += 1
                    self.stdout.write(
                        self.style.SUCCESS(
                            f"✅ Updated Task ID {task.id}: {OLD_URL} → {NEW_URL}"
                        )
                    )

        self.stdout.write(
            self.style.SUCCESS(f"\n🎯 Total tasks updated: {updated_count}")
        )
