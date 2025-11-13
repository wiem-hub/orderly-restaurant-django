# dashboard/views.py
from django.views.generic import TemplateView, ListView
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.contrib import messages
from django.db.models import Sum, Count

from menu.models import MenuItem, Category
from users.models import User
from reservations.models import Reservation
from orders.models import Order


# Page d'accueil publique
class HomeView(TemplateView):
    template_name = 'home.html'


# Menu client (page jolie)
class MenuClientView(ListView):
    model = MenuItem
    template_name = 'menu_client.html'
    context_object_name = 'items'
    queryset = MenuItem.objects.select_related('category').all()


# URL : /admin-panel/ → Toujours la page de login d'abord
def admin_panel(request):
    # Si l'utilisateur est déjà connecté et est staff → on le laisse entrer
    if request.user.is_authenticated and request.user.is_staff:
        return render_admin_dashboard(request)

    # Sinon → on affiche la page de login
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        user = authenticate(request, username=email, password=password)

        if user is not None and user.is_staff:
            login(request, user)
            return redirect('admin_panel')
        else:
            messages.error(request, "Invalid email or password. Staff only.")

    return render(request, 'admin_login.html')


# Fonction séparée pour le vrai dashboard (plus propre)
@login_required(login_url='/admin-panel/')
def render_admin_dashboard(request):
    has_superuser = User.objects.filter(is_superuser=True).exists()

    # Protection ultime : si quelqu'un essaie de tricher
    if not request.user.is_staff:
        logout(request)
        messages.error(request, "Access denied. Staff only.")
        return redirect('admin_panel')

    # === RÉCUPÉRATION DES DONNÉES ===
    menu_items = MenuItem.objects.select_related('category').all()
    staff = User.objects.exclude(role='customer')
    reservations = Reservation.objects.select_related('user').all()
    orders = Order.objects.select_related('user').prefetch_related('orderitem_set__menu_item').all()

    total_revenue = Order.objects.aggregate(total=Sum('total_price'))['total'] or 0
    total_orders = Order.objects.count()
    top_dish = MenuItem.objects.annotate(sales=Count('orderitem')).order_by('-sales').first()

    # === TRAITEMENT DES ACTIONS POST ===
    if request.method == 'POST':
        action = request.POST.get('action')

        if action == 'add_item':
            name = request.POST['name']
            price = request.POST['price']
            cat_name = request.POST['category']
            photo = request.FILES.get('photo')
            category, _ = Category.objects.get_or_create(name=cat_name)
            MenuItem.objects.create(name=name, price=price, category=category, photo=photo)
            messages.success(request, f"Dish '{name}' added successfully!")

        elif action == 'delete_item':
            item_id = request.POST.get('item_id')
            item = MenuItem.objects.filter(id=item_id).first()
            if item:
                item.delete()
                messages.success(request, "Dish deleted!")

        elif action == 'add_staff':
            email = request.POST['email']
            role = request.POST['role']
            User.objects.create_user(
                username=email,
                email=email,
                password='staff123',
                role=role,
                is_staff=True
            )
            messages.success(request, f"Staff {email} created (password: staff123)")

        elif action == 'approve_res':
            Reservation.objects.filter(id=request.POST['res_id']).update(status='approved')
            messages.success(request, "Reservation approved!")

        elif action == 'reject_res':
            Reservation.objects.filter(id=request.POST['res_id']).update(status='rejected')
            messages.success(request, "Reservation rejected!")

        elif action == 'update_order':
            Order.objects.filter(id=request.POST['order_id']).update(status=request.POST['status'])
            messages.success(request, "Order status updated!")

        return redirect('admin_panel')

    context = {
        'menu_items': menu_items,
        'staff': staff,
        'reservations': reservations,
        'orders': orders,
        'total_revenue': total_revenue,
        'total_orders': total_orders,
        'top_dish': top_dish,
    }

    return render(request, 'admin_panel.html', context)