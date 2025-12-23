from django.db import models
from django.utils import timezone

class StripePayment(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('succeeded', 'Succeeded'),
        ('failed', 'Failed'),
        ('refunded', 'Refunded'),
        ('processing', 'Processing'),
        ('canceled', 'Canceled'),
    ]

    payment_intent_id = models.CharField(max_length=255, unique=True)
    checkout_session_id = models.CharField(max_length=255, blank=True, null=True)

    customer_email = models.EmailField(blank=True, null=True)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=10, default='usd')
    product_name = models.CharField(max_length=255, default='Product')

    status = models.CharField(max_length=20, choices=STATUS_CHOICES)
    is_paid = models.BooleanField(default=True)

    stripe_customer_id = models.CharField(max_length=255, blank=True, null=True)

    created_at = models.DateTimeField()
    paid_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        managed = False   # 🔒 VERY IMPORTANT
        db_table = 'stripe_payments'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.payment_intent_id} - {self.amount}"

