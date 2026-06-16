from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from core.models import Cafe, Table, MenuItem, Order, OrderItem
from core.serializers import CafeSerializer, MenuItemSerializer, OrderSerializer


@api_view(['GET'])
@permission_classes([AllowAny])
def cafe_detail(request, slug):
    try:
        cafe = Cafe.objects.get(slug=slug)
        if not cafe.subscription_active:
            return Response({'error': 'Cafe is not active'}, status=403)
        serializer = CafeSerializer(cafe)
        return Response(serializer.data)
    except Cafe.DoesNotExist:
        return Response({'error': 'Cafe not found'}, status=404)


@api_view(['GET'])
@permission_classes([AllowAny])
def cafe_menu(request, slug):
    try:
        cafe = Cafe.objects.get(slug=slug)
        if not cafe.subscription_active:
            return Response({'error': 'Cafe is not active'}, status=403)
        items = MenuItem.objects.filter(cafe=cafe, is_available=True).select_related('category')
        serializer = MenuItemSerializer(items, many=True)
        return Response(serializer.data)
    except Cafe.DoesNotExist:
        return Response({'error': 'Cafe not found'}, status=404)


@api_view(['GET'])
@permission_classes([AllowAny])
def cafe_categories(request, slug):
    try:
        cafe = Cafe.objects.get(slug=slug)
        if not cafe.subscription_active:
            return Response({'error': 'Cafe is not active'}, status=403)
        from core.models import Category
        categories = Category.objects.filter(cafe=cafe).prefetch_related('items')
        data = []
        for cat in categories:
            items = MenuItem.objects.filter(category=cat, is_available=True)
            data.append({
                'id': cat.id,
                'name': cat.name,
                'items': MenuItemSerializer(items, many=True).data
            })
        return Response(data)
    except Cafe.DoesNotExist:
        return Response({'error': 'Cafe not found'}, status=404)


@api_view(['GET'])
@permission_classes([AllowAny])
def table_info(request, slug, table_number):
    try:
        cafe = Cafe.objects.get(slug=slug)
        if not cafe.subscription_active:
            return Response({'error': 'Cafe is not active'}, status=403)
        table = Table.objects.get(cafe=cafe, table_number=table_number)
        return Response({
            'table_id': table.id,
            'table_number': table.table_number,
            'cafe': cafe.name,
            'cafe_slug': cafe.slug,
        })
    except (Cafe.DoesNotExist, Table.DoesNotExist):
        return Response({'error': 'Table not found'}, status=404)


@api_view(['POST'])
@permission_classes([AllowAny])
def create_order(request, slug):
    try:
        cafe = Cafe.objects.get(slug=slug)
        if not cafe.subscription_active:
            return Response({'error': 'Cafe is not active'}, status=403)
    except Cafe.DoesNotExist:
        return Response({'error': 'Cafe not found'}, status=404)

    table_id = request.data.get('table_id')
    customer_name = request.data.get('customer_name', '')
    notes = request.data.get('notes', '')
    items_data = request.data.get('items', [])

    if not items_data:
        return Response({'error': 'No items in order'}, status=400)

    table = None
    if table_id:
        try:
            table = Table.objects.get(id=table_id, cafe=cafe)
        except Table.DoesNotExist:
            return Response({'error': 'Table not found'}, status=404)

    total_price = 0
    order = Order.objects.create(
        cafe=cafe,
        table=table,
        customer_name=customer_name,
        notes=notes,
        status='pending',
        total_price=0
    )

    for item_data in items_data:
        menu_item_id = item_data.get('menu_item_id')
        quantity = item_data.get('quantity', 1)
        try:
            menu_item = MenuItem.objects.get(id=menu_item_id, cafe=cafe, is_available=True)
            unit_price = menu_item.price
            OrderItem.objects.create(
                order=order,
                menu_item=menu_item,
                item_name=menu_item.name,
                quantity=quantity,
                unit_price=unit_price
            )
            total_price += unit_price * quantity
        except MenuItem.DoesNotExist:
            continue

    if total_price == 0:
        order.delete()
        return Response({'error': 'No valid items found'}, status=400)

    order.total_price = total_price
    order.save()

    return Response(OrderSerializer(order).data, status=status.HTTP_201_CREATED)
