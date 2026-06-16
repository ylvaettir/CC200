from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from core.models import Cafe, Table, Category, MenuItem, ManagerProfile, Transaction
from django.utils import timezone


class Command(BaseCommand):
    help = 'Set up demo data'

    def handle(self, *args, **options):
        if User.objects.filter(username='admin').exists():
            self.stdout.write('Demo data already exists, skipping...')
            return

        admin = User.objects.create_superuser('admin', 'admin@cc200.com', 'admin123')
        self.stdout.write('Created superuser: admin / admin123')

        cafe = Cafe.objects.create(
            name='Brew & Bean Coffee',
            address='123 Main Street, Downtown',
            phone='+1 555-0100',
            email='hello@brewandbean.com',
            description='Artisanal coffee and fresh pastries in a cozy atmosphere.',
            subscription_active=True,
            subscription_start=timezone.now(),
        )
        self.stdout.write(f'Created cafe: {cafe.name}')

        manager_user = User.objects.create_user('manager', 'manager@brewandbean.com', 'manager123')
        ManagerProfile.objects.create(user=manager_user, cafe=cafe)
        self.stdout.write('Created manager: manager / manager123')

        for i in range(1, 9):
            Table.objects.create(cafe=cafe, table_number=i)
        self.stdout.write('Created 8 tables')

        cat_coffee = Category.objects.create(cafe=cafe, name='Coffee', order=1)
        cat_pastry = Category.objects.create(cafe=cafe, name='Pastries', order=2)
        cat_cold = Category.objects.create(cafe=cafe, name='Cold Drinks', order=3)

        items = [
            (cat_coffee, 'Espresso', 'Double shot espresso', 3.50),
            (cat_coffee, 'Cappuccino', 'Espresso with steamed milk foam', 4.50),
            (cat_coffee, 'Latte', 'Espresso with steamed milk', 4.75),
            (cat_coffee, 'Flat White', 'Smooth espresso with microfoam', 5.00),
            (cat_coffee, 'Mocha', 'Espresso with chocolate and milk', 5.25),
            (cat_coffee, 'Americano', 'Espresso with hot water', 3.75),
            (cat_pastry, 'Croissant', 'Buttery, flaky pastry', 3.50),
            (cat_pastry, 'Blueberry Muffin', 'Fresh-baked muffin with blueberries', 3.75),
            (cat_pastry, 'Chocolate Cookie', 'Double chocolate chip cookie', 2.50),
            (cat_pastry, 'Cheesecake', 'New York style cheesecake', 5.50),
            (cat_cold, 'Iced Latte', 'Chilled latte over ice', 4.75),
            (cat_cold, 'Iced Matcha', 'Matcha green tea with milk', 5.00),
            (cat_cold, 'Fresh Orange Juice', 'Squeezed to order', 4.50),
            (cat_cold, 'Smoothie', 'Mixed berry smoothie', 5.50),
        ]

        for cat, name, desc, price in items:
            MenuItem.objects.create(
                cafe=cafe, category=cat, name=name,
                description=desc, price=price
            )
        self.stdout.write(f'Created {len(items)} menu items')

        Transaction.objects.create(
            cafe=cafe, amount=29.99,
            transaction_type='subscription_fee',
            description='Monthly subscription - June 2026',
            paid=True
        )
        self.stdout.write('Created sample transaction')

        self.stdout.write(self.style.SUCCESS('Demo data setup complete!'))
        self.stdout.write('Admin login:  admin / admin123')
        self.stdout.write('Manager login: manager / manager123')
