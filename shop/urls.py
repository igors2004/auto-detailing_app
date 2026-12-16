from django.urls import path

from . import views

urlpatterns = [
    path('sklep/', views.product_list, name='product_list'),
]