from rest_framework import viewsets, permissions
from .models import Cafe, Table, Category, MenuItem, Order, Transaction
from .serializers import (
    CafeSerializer, TableSerializer, CategorySerializer,
    MenuItemSerializer, OrderSerializer, TransactionSerializer
)


class CafeViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Cafe.objects.all()
    serializer_class = CafeSerializer
    lookup_field = 'slug'


class MenuItemViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = MenuItemSerializer

    def get_queryset(self):
        cafe_slug = self.kwargs.get('cafe_slug')
        return MenuItem.objects.filter(cafe__slug=cafe_slug, is_available=True)


class CategoryViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = CategorySerializer

    def get_queryset(self):
        cafe_slug = self.kwargs.get('cafe_slug')
        return Category.objects.filter(cafe__slug=cafe_slug)


class TableViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = TableSerializer

    def get_queryset(self):
        cafe_slug = self.kwargs.get('cafe_slug')
        return Table.objects.filter(cafe__slug=cafe_slug)


class OrderViewSet(viewsets.ModelViewSet):
    serializer_class = OrderSerializer

    def get_permissions(self):
        if self.action == 'create':
            return [permissions.AllowAny()]
        return [permissions.IsAuthenticated()]

    def get_queryset(self):
        user = self.request.user
        if user.is_anonymous:
            return Order.objects.none()
        if hasattr(user, 'manager_profile'):
            return Order.objects.filter(cafe=user.manager_profile.cafe)
        if user.is_superuser:
            return Order.objects.all()
        cafe_slug = self.request.query_params.get('cafe')
        if cafe_slug:
            return Order.objects.filter(cafe__slug=cafe_slug)
        return Order.objects.none()


class TransactionViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = TransactionSerializer
    permission_classes = [permissions.IsAdminUser]

    def get_queryset(self):
        cafe_slug = self.request.query_params.get('cafe')
        if cafe_slug:
            return Transaction.objects.filter(cafe__slug=cafe_slug)
        return Transaction.objects.all()
