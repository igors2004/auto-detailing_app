from django.shortcuts import render

from .models import Category, Product


def product_list(request):
    categories = Category.objects.all()
    products = Product.objects.filter(is_active=True).select_related('category')

    category_param = request.GET.get('kategoria', '')
    selected_category = int(category_param) if category_param.isdigit() else None

    if selected_category:
        products = products.filter(category_id=selected_category)

    context = {
        'categories': categories,
        'products': products,
        'selected_category': selected_category,
    }
    return render(request, 'shop/product_list.html', context)