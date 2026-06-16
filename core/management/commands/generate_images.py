from django.core.management.base import BaseCommand
from core.models import MenuItem
from django.conf import settings
from PIL import Image, ImageDraw, ImageFont
import os, random

COLORS = [
    (180, 80, 60), (200, 150, 60), (80, 140, 70), (180, 100, 120),
    (60, 120, 160), (150, 100, 50), (180, 60, 80), (80, 160, 140),
    (120, 80, 160), (200, 120, 50), (70, 130, 100), (160, 90, 100),
    (100, 150, 80), (200, 80, 100),
]


class Command(BaseCommand):
    help = 'Generate placeholder images for menu items'

    def handle(self, *args, **options):
        items = MenuItem.objects.all()
        media_root = settings.MEDIA_ROOT
        img_dir = os.path.join(media_root, 'menu_items')
        os.makedirs(img_dir, exist_ok=True)

        for idx, item in enumerate(items):
            color = COLORS[idx % len(COLORS)]
            img = Image.new('RGB', (400, 300), color)
            draw = ImageDraw.Draw(img)

            try:
                font = ImageFont.truetype("arial.ttf", 28)
            except Exception:
                font = ImageFont.load_default()

            text = item.name[:20]
            bbox = draw.textbbox((0, 0), text, font=font)
            tw = bbox[2] - bbox[0]
            th = bbox[3] - bbox[1]
            x = (400 - tw) // 2
            y = (300 - th) // 2 - 10
            draw.text((x, y), text, fill=(255, 255, 255, 200), font=font)

            draw.text((x, y + th + 5), f"${item.price}", fill=(255, 255, 200), font=font)

            filename = f"item_{item.id}.png"
            filepath = os.path.join(img_dir, filename)
            img.save(filepath)

            item.image = f"menu_items/{filename}"
            item.save()
            self.stdout.write(f"  {item.name} -> {filename}")

        self.stdout.write(self.style.SUCCESS(f"Generated images for {len(items)} items"))
