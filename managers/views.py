from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib import messages
from core.models import Cafe, Category, MenuItem, Order, OrderItem, Table


def is_manager(user):
    return hasattr(user, 'manager_profile') or user.is_superuser


def login_view(request):
    if request.user.is_authenticated:
        return redirect('managers:dashboard')
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('managers:dashboard')
        messages.error(request, 'Invalid credentials')
    else:
        form = AuthenticationForm()
    return render(request, 'managers/login.html', {'form': form})


def logout_view(request):
    logout(request)
    return redirect('managers:login')


@login_required
@user_passes_test(is_manager)
def dashboard(request):
    if request.user.is_superuser:
        return redirect('admin_portal:dashboard')
    cafe = request.user.manager_profile.cafe
    recent_orders = Order.objects.filter(cafe=cafe)[:10]
    menu_count = MenuItem.objects.filter(cafe=cafe).count()
    pending_orders = Order.objects.filter(cafe=cafe, status='pending').count()
    return render(request, 'managers/dashboard.html', {
        'cafe': cafe,
        'recent_orders': recent_orders,
        'menu_count': menu_count,
        'pending_orders': pending_orders,
    })


@login_required
@user_passes_test(is_manager)
def menu_list(request):
    cafe = request.user.manager_profile.cafe
    categories = Category.objects.filter(cafe=cafe).prefetch_related('items')
    return render(request, 'managers/menu_list.html', {
        'cafe': cafe,
        'categories': categories,
    })


@login_required
@user_passes_test(is_manager)
def menu_item_create(request):
    cafe = request.user.manager_profile.cafe
    if request.method == 'POST':
        name = request.POST.get('name')
        price = request.POST.get('price')
        category_id = request.POST.get('category')
        description = request.POST.get('description', '')
        is_available = request.POST.get('is_available') == 'on'
        image = request.FILES.get('image')
        category = get_object_or_404(Category, id=category_id, cafe=cafe)
        item = MenuItem(
            cafe=cafe,
            category=category,
            name=name,
            price=price,
            description=description,
            is_available=is_available,
        )
        if image:
            item.image = image
        item.save()
        messages.success(request, 'Menu item added successfully')
        return redirect('managers:menu_list')
    categories = Category.objects.filter(cafe=cafe)
    return render(request, 'managers/menu_item_form.html', {
        'cafe': cafe,
        'categories': categories,
    })


@login_required
@user_passes_test(is_manager)
def menu_item_edit(request, item_id):
    cafe = request.user.manager_profile.cafe
    item = get_object_or_404(MenuItem, id=item_id, cafe=cafe)
    if request.method == 'POST':
        item.name = request.POST.get('name')
        item.price = request.POST.get('price')
        item.category_id = request.POST.get('category')
        item.description = request.POST.get('description', '')
        item.is_available = request.POST.get('is_available') == 'on'
        image = request.FILES.get('image')
        if image:
            item.image = image
        item.save()
        messages.success(request, 'Menu item updated successfully')
        return redirect('managers:menu_list')
    categories = Category.objects.filter(cafe=cafe)
    return render(request, 'managers/menu_item_form.html', {
        'cafe': cafe,
        'categories': categories,
        'item': item,
    })


@login_required
@user_passes_test(is_manager)
def menu_item_delete(request, item_id):
    cafe = request.user.manager_profile.cafe
    item = get_object_or_404(MenuItem, id=item_id, cafe=cafe)
    item.delete()
    messages.success(request, 'Menu item deleted')
    return redirect('managers:menu_list')


@login_required
@user_passes_test(is_manager)
def category_create(request):
    cafe = request.user.manager_profile.cafe
    if request.method == 'POST':
        name = request.POST.get('name')
        Category.objects.create(cafe=cafe, name=name)
        messages.success(request, 'Category created successfully')
        return redirect('managers:menu_list')
    return render(request, 'managers/category_form.html', {'cafe': cafe})


@login_required
@user_passes_test(is_manager)
def orders_list(request):
    cafe = request.user.manager_profile.cafe
    status_filter = request.GET.get('status', '')
    orders = Order.objects.filter(cafe=cafe)
    if status_filter:
        orders = orders.filter(status=status_filter)
    return render(request, 'managers/orders_list.html', {
        'cafe': cafe,
        'orders': orders,
        'current_status': status_filter,
    })


@login_required
@user_passes_test(is_manager)
def order_detail(request, order_id):
    cafe = request.user.manager_profile.cafe
    order = get_object_or_404(Order, id=order_id, cafe=cafe)
    return render(request, 'managers/order_detail.html', {
        'cafe': cafe,
        'order': order,
    })


@login_required
@user_passes_test(is_manager)
def order_update_status(request, order_id):
    cafe = request.user.manager_profile.cafe
    order = get_object_or_404(Order, id=order_id, cafe=cafe)
    if request.method == 'POST':
        new_status = request.POST.get('status')
        if new_status in dict(Order.STATUS_CHOICES):
            order.status = new_status
            order.save()
            messages.success(request, f'Order status updated to {order.get_status_display()}')
    return redirect('managers:orders_list')


@login_required
@user_passes_test(is_manager)
def tables_list(request):
    cafe = request.user.manager_profile.cafe
    return render(request, 'managers/tables_list.html', {
        'cafe': cafe,
        'tables': Table.objects.filter(cafe=cafe),
    })
