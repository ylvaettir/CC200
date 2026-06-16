from django.urls import path
from . import views

urlpatterns = [
    path('api/cafe/<slug:slug>/', views.cafe_detail, name='cafe-detail'),
    path('api/cafe/<slug:slug>/menu/', views.cafe_menu, name='cafe-menu'),
    path('api/cafe/<slug:slug>/categories/', views.cafe_categories, name='cafe-categories'),
    path('api/cafe/<slug:slug>/table/<int:table_number>/', views.table_info, name='table-info'),
    path('api/cafe/<slug:slug>/order/', views.create_order, name='create-order'),
]
