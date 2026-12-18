from django.urls import path 

from . import views

urlpatterns = [
    path('uslugi/', views.service_list, name='service_list'),
    path('rezerwacje/nowa/', views.booking_create, name='booking_create'),
]