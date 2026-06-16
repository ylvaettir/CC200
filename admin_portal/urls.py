from django.urls import path
from . import views

app_name = 'admin_portal'

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('cafes/', views.cafes_list, name='cafes_list'),
    path('cafes/create/', views.cafe_create, name='cafe_create'),
    path('cafes/<int:cafe_id>/', views.cafe_detail, name='cafe_detail'),
    path('cafes/<int:cafe_id>/toggle-subscription/', views.cafe_toggle_subscription, name='cafe_toggle_subscription'),
    path('cafes/<int:cafe_id>/add-manager/', views.cafe_add_manager, name='cafe_add_manager'),
    path('transactions/', views.transactions_list, name='transactions_list'),
    path('transactions/<int:transaction_id>/toggle-paid/', views.transaction_toggle_paid, name='transaction_toggle_paid'),
]
