from django.contrib import admin
from .models import StripePayment

@admin.register(StripePayment)
class StripePaymentAdmin(admin.ModelAdmin):
    list_display = (
        'payment_intent_id',
        'customer_email',
        'amount',
        'currency',
        'status',
        'created_at',
    )

    list_filter = ('status', 'currency')
    search_fields = ('payment_intent_id', 'customer_email')

    # ✅ ONLY fields that REALLY exist in the model
    readonly_fields = (
        'payment_intent_id',
        'customer_email',
        'amount',
        'currency',
        'product_name',
        'status',
        'created_at',
    )

    ordering = ('-created_at',)

