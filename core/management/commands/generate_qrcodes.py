from django.core.management.base import BaseCommand
from core.models import Cafe, Table
from django.conf import settings
import qrcode
import os


class Command(BaseCommand):
    help = 'Generate QR codes for all tables'

    def handle(self, *args, **options):
        tables = Table.objects.filter(qr_code='')
        count = 0
        for table in tables:
            url = f"{settings.BASE_URL}/cafe/{table.cafe.slug}/table/{table.table_number}/"
            qr = qrcode.make(url)
            filename = f"{table.cafe.slug}_table_{table.table_number}.png"
            filepath = os.path.join(settings.MEDIA_ROOT, 'qr_codes', filename)
            os.makedirs(os.path.dirname(filepath), exist_ok=True)
            qr.save(filepath)
            table.qr_code = f'qr_codes/{filename}'
            table.save()
            count += 1
            self.stdout.write(f"Generated QR for {table}")
        self.stdout.write(self.style.SUCCESS(f"Generated {count} QR codes"))
