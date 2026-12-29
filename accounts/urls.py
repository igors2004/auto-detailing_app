from django.urls import path

from . import views

urlpatterns = [
    path("logowanie/", views.UserLoginView.as_view(), name="login"),
    path("wylogowanie/", views.UserLogoutView.as_view(), name="logout"),
    path("rejestracja/", views.register, name="register"),
]
