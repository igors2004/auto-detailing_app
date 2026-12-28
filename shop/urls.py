from django.urls import path

from . import views

urlpatterns = [
    path('sklep/', views.product_list, name='product_list'),
    path('sklep/produkt/<int:pk>/', views.product_detail, name='product_detail'),
    path('koszyk/', views.cart_detail, name='cart_detail'),
    path('koszyk/dodaj/<int:pk>/', views.cart_add, name='cart_add'),
]