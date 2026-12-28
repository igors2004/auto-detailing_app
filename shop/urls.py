from django.urls import path

from . import views

urlpatterns = [
    path('sklep/', views.product_list, name='product_list'),
    path('sklep/produkt/<int:pk>/', views.product_detail, name='product_detail'),
    path('koszyk/', views.cart_detail, name='cart_detail'),
    path('koszyk/dodaj/<int:pk>/', views.cart_add, name='cart_add'),
    path('koszyk/zmien/<int:pk>/', views.cart_update, name='cart_update'),
    path('koszyk/usun/<int:pk>/', views.cart_remove, name='cart_remove'),
    path('zamowienie/', views.checkout, name='checkout'),
    path('zamowienia/<int:pk>/', views.order_detail, name='order_detail'),
    path('zamowienia/', views.my_orders, name = 'my_orders'),
]