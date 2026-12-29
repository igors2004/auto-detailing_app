from django.contrib import admin

from .models import Category, Order, OrderItem, Product


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    search_fields = ("name",)


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "category",
        "price",
        "stock",
        "is_active",
    )
    list_filter = (
        "category",
        "is_active",
    )
    search_fields = (
        "name",
        "description",
    )
    list_editable = (
        "stock",
        "is_active",
    )


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    can_delete = False
    readonly_fields = ("product", "price", "quantity")


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("__str__", "user", "created_at", "status", "order_total")
    list_filter = ("status", "created_at")
    search_fields = ("user__username", "last_name", "email")
    list_editable = ("status",)
    date_hierarchy = "created_at"
    inlines = [OrderItemInline]

    @admin.display(description="wartość (zł)")
    def order_total(self, obj):
        return obj.total()
