from django.contrib import admin
from .models import Cafe, Table, Category, MenuItem, Order, OrderItem, Transaction, ManagerProfile


admin.site.register(Cafe)
admin.site.register(Table)
admin.site.register(Category)
admin.site.register(MenuItem)
admin.site.register(Order)
admin.site.register(OrderItem)
admin.site.register(Transaction)
admin.site.register(ManagerProfile)
