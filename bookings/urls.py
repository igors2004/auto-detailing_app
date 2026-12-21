from django.urls import path 

from . import views

urlpatterns = [
    path('uslugi/', views.service_list, name='service_list'),
    path('rezerwacje/nowa/', views.booking_create, name='booking_create'),
    path('rezerwacje/moje/', views.my_bookings, name='my_bookings'),
    path('rezerwacje/<int:pk>/anuluj/', views.booking_cancel, name='booking_cancel'),
    path('rezerwacje/kalendarz/', views.booking_calendar, name='booking_calendar'),
]