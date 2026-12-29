from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .cart import Cart
from .forms import AddToCartForm, OrderForm
from .models import Category, Order, Product
from .services import OutOfStockError, place_order


def product_list(request):
    categories = Category.objects.all()
    products = Product.objects.filter(is_active=True).select_related("category")

    category_param = request.GET.get("kategoria", "")
    selected_category = int(category_param) if category_param.isdigit() else None

    if selected_category:
        products = products.filter(category_id=selected_category)

    context = {
        "categories": categories,
        "products": products,
        "selected_category": selected_category,
    }
    return render(request, "shop/product_list.html", context)


def product_detail(request, pk):
    product = get_object_or_404(
        Product.objects.select_related("category"), pk=pk, is_active=True
    )
    context = {
        "product": product,
        "form": AddToCartForm(),
        "in_cart": Cart(request).items.get(str(product.pk), 0),
    }
    return render(request, "shop/product_detail.html", context)


@require_POST
def cart_add(request, pk):
    product = get_object_or_404(Product, pk=pk, is_active=True)
    form = AddToCartForm(request.POST)
    if not form.is_valid():
        messages.error(request, "Podaj poprawną ilość.")
    elif Cart(request).add(product, form.cleaned_data["quantity"]):
        messages.success(request, f"Dodano do koszyka: {product.name}.")
    else:
        messages.warning(request, "W magazynie nie ma tylu sztuk tego produktu.")
    return redirect("product_detail", pk=product.pk)


def cart_detail(request):
    return render(request, "shop/cart_detail.html", {"cart": Cart(request)})


@require_POST
def cart_update(request, pk):
    product = get_object_or_404(Product, pk=pk)
    form = AddToCartForm(request.POST)
    if not form.is_valid():
        messages.error(request, "Podaj poprawną ilość.")
    elif Cart(request).update(product, form.cleaned_data["quantity"]):
        messages.success(request, "Zaktualizowano koszyk.")
    else:
        messages.warning(
            request,
            f"W magazynie jest tylko {product.stock} szt. produktu {product.name}.",
        )
    return redirect("cart_detail")


@require_POST
def cart_remove(request, pk):
    product = get_object_or_404(Product, pk=pk)
    Cart(request).remove(product)
    messages.info(request, f"Usunięto z koszyka: {product.name}.")
    return redirect("cart_detail")


@login_required
def checkout(request):
    cart = Cart(request)
    if not len(cart):
        messages.info(request, "Twój koszyk jest pusty.")
        return redirect("product_list")

    if request.method == "POST":
        form = OrderForm(request.POST)
        if form.is_valid():
            try:
                order = place_order(request.user, form, cart)
            except OutOfStockError as error:
                messages.error(request, str(error))
                return redirect("cart_detail")
            cart.clear()
            messages.success(request, f"Dziękujemy! Przyjęliśmy {order}.")
            return redirect("order_detail", pk=order.pk)
    else:
        user = request.user
        form = OrderForm(
            initial={
                "first_name": user.first_name,
                "last_name": user.last_name,
                "email": user.email,
            }
        )

    return render(request, "shop/checkout.html", {"form": form, "cart": cart})


@login_required
def order_detail(request, pk):
    order = get_object_or_404(
        Order.objects.prefetch_related("items__product"), pk=pk, user=request.user
    )
    return render(request, "shop/order_detail.html", {"order": order})


@login_required
def my_orders(request):
    orders = request.user.orders.prefetch_related("items")
    return render(request, "shop/my_orders.html", {"orders": orders})
