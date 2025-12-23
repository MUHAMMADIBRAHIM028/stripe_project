from django.urls import path
from . import views

urlpatterns = [
    path("", views.payment_dashboard, name="payment_dashboard"),
    path("create-checkout-session/", views.create_checkout_session, name="create_checkout_session"),

    # Admin
    path("orders/", views.admin_orders, name="admin_orders"),
    path("orders/<str:payment_intent_id>/", views.order_detail, name="order_detail"),

    path("success/", views.success, name="success"),
    path("cancel/", views.cancel, name="cancel"),
]

