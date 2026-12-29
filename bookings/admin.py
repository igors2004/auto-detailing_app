from django.contrib import admin

from .models import Booking, Service


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ("name", "price", "duration_minutes", "is_active")
    list_filter = ("is_active",)
    search_fields = ("name", "description")
    list_editable = ("is_active",)


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ("start", "service", "user", "car", "status")
    list_filter = ("status", "service")
    search_fields = (
        "user__username",
        "car",
        "phone",
    )
    list_editable = ("status",)
    date_hierarchy = "start"
    readonly_fields = ("end", "price")
