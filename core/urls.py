from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'cafes', views.CafeViewSet)
router.register(r'orders', views.OrderViewSet, basename='order')
router.register(r'transactions', views.TransactionViewSet, basename='transaction')

cafe_router = DefaultRouter()
cafe_router.register(r'menu-items', views.MenuItemViewSet, basename='cafe-menu-items')
cafe_router.register(r'categories', views.CategoryViewSet, basename='cafe-categories')
cafe_router.register(r'tables', views.TableViewSet, basename='cafe-tables')

urlpatterns = [
    path('', include(router.urls)),
    path('cafes/<slug:cafe_slug>/', include(cafe_router.urls)),
]
