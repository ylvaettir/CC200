from django.urls import path
from . import views

app_name = 'managers'

urlpatterns = [
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('menu/', views.menu_list, name='menu_list'),
    path('menu/add/', views.menu_item_create, name='menu_item_create'),
    path('menu/<int:item_id>/edit/', views.menu_item_edit, name='menu_item_edit'),
    path('menu/<int:item_id>/delete/', views.menu_item_delete, name='menu_item_delete'),
    path('categories/add/', views.category_create, name='category_create'),
    path('orders/', views.orders_list, name='orders_list'),
    path('orders/<int:order_id>/', views.order_detail, name='order_detail'),
    path('orders/<int:order_id>/status/', views.order_update_status, name='order_update_status'),
    path('tables/', views.tables_list, name='tables_list'),
]
