from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from core.models import Cafe, Table, Category, MenuItem, Order, Transaction, ManagerProfile
from django.contrib.auth.models import User
from django.db.models import Count, Sum
from django.utils import timezone


def is_admin(user):
    return user.is_superuser


@login_required
@user_passes_test(is_admin)
def dashboard(request):
    total_cafes = Cafe.objects.count()
    active_cafes = Cafe.objects.filter(subscription_active=True).count()
    total_orders = Order.objects.count()
    total_revenue = Transaction.objects.filter(paid=True).aggregate(Sum('amount'))['amount__sum'] or 0
    recent_cafes = Cafe.objects.all()[:10]
    return render(request, 'admin_portal/dashboard.html', {
        'total_cafes': total_cafes,
        'active_cafes': active_cafes,
        'total_orders': total_orders,
        'total_revenue': total_revenue,
        'recent_cafes': recent_cafes,
    })


@login_required
@user_passes_test(is_admin)
def cafes_list(request):
    cafes = Cafe.objects.annotate(
        total_orders=Count('orders'),
        total_managers=Count('managers')
    )
    return render(request, 'admin_portal/cafes_list.html', {'cafes': cafes})


@login_required
@user_passes_test(is_admin)
def cafe_detail(request, cafe_id):
    cafe = get_object_or_404(Cafe, id=cafe_id)
    orders = Order.objects.filter(cafe=cafe)[:20]
    transactions = Transaction.objects.filter(cafe=cafe)
    return render(request, 'admin_portal/cafe_detail.html', {
        'cafe': cafe,
        'orders': orders,
        'transactions': transactions,
    })


@login_required
@user_passes_test(is_admin)
def cafe_create(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        address = request.POST.get('address', '')
        phone = request.POST.get('phone', '')
        email = request.POST.get('email', '')
        cafe = Cafe.objects.create(name=name, address=address, phone=phone, email=email)
        messages.success(request, f'Cafe "{cafe.name}" created successfully')
        return redirect('admin_portal:cafe_detail', cafe_id=cafe.id)
    return render(request, 'admin_portal/cafe_form.html')


@login_required
@user_passes_test(is_admin)
def cafe_toggle_subscription(request, cafe_id):
    cafe = get_object_or_404(Cafe, id=cafe_id)
    cafe.subscription_active = not cafe.subscription_active
    if cafe.subscription_active:
        cafe.subscription_start = timezone.now()
    cafe.save()
    messages.success(request, f'Subscription {"activated" if cafe.subscription_active else "deactivated"} for {cafe.name}')
    return redirect('admin_portal:cafe_detail', cafe_id=cafe.id)


@login_required
@user_passes_test(is_admin)
def cafe_add_manager(request, cafe_id):
    cafe = get_object_or_404(Cafe, id=cafe_id)
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        email = request.POST.get('email', '')
        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists')
        else:
            user = User.objects.create_user(username=username, password=password, email=email)
            ManagerProfile.objects.create(user=user, cafe=cafe)
            messages.success(request, f'Manager "{username}" created for {cafe.name}')
            return redirect('admin_portal:cafe_detail', cafe_id=cafe.id)
    return render(request, 'admin_portal/manager_form.html', {'cafe': cafe})


@login_required
@user_passes_test(is_admin)
def transactions_list(request):
    transactions = Transaction.objects.all()
    cafe_filter = request.GET.get('cafe')
    if cafe_filter:
        transactions = transactions.filter(cafe__id=cafe_filter)
    return render(request, 'admin_portal/transactions_list.html', {
        'transactions': transactions,
        'cafes': Cafe.objects.all(),
    })


@login_required
@user_passes_test(is_admin)
def transaction_toggle_paid(request, transaction_id):
    transaction = get_object_or_404(Transaction, id=transaction_id)
    transaction.paid = not transaction.paid
    transaction.save()
    messages.success(request, f'Transaction marked as {"paid" if transaction.paid else "unpaid"}')
    return redirect('admin_portal:transactions_list')
