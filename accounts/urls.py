from django.contrib.auth import views as auth_views
from django.urls import path

from .forms import LoginForm

from . import views

urlpatterns = [
    path(
        'logowanie/',
        auth_views.LoginView.as_view(
            template_name='accounts/login.html',
            authentication_form=LoginForm,
            redirect_authenticated_user=True,
        ),
        name='login',
    ),
    path('wylogowanie/', auth_views.LogoutView.as_view(), name='logout'),
    path('rejestracja/', views.register, name = 'register'),
]