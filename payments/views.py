from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse, HttpResponseForbidden
from django.conf import settings
from .models import StripePayment
import stripe
import json

stripe.api_key = settings.STRIPE_SECRET_KEY

# ===============================
# CONSTANTS
# ===============================
USD_TO_PKR = 280  # static rate (display only)


# ===============================
# PUBLIC PAYMENT PAGE
# ===============================
def payment_dashboard(request):
    return render(request, 'dashboard.html', {
        'stripe_public_key': settings.STRIPE_PUBLISHABLE_KEY
    })


# ===============================
# CREATE CHECKOUT SESSION
# ===============================
def create_checkout_session(request):
    if request.method != "POST":
        return HttpResponseForbidden()

    try:
        data = json.loads(request.body.decode("utf-8"))
    except Exception:
        return JsonResponse({"error": "Invalid JSON"}, status=400)

    plan = data.get("plan")

    if plan == "premium":
        product_name = "Premium Plan"
        unit_amount = 5000
    elif plan == "basic":
        product_name = "Basic Plan"
        unit_amount = 2000
    else:
        return JsonResponse({"error": "Invalid plan"}, status=400)

    domain = "http://3.239.115.151:8000"

    session = stripe.checkout.Session.create(
        payment_method_types=["card"],
        mode="payment",
        line_items=[{
            "price_data": {
                "currency": "usd",
                "product_data": {"name": product_name},
                "unit_amount": unit_amount,
            },
            "quantity": 1,
        }],
        success_url=f"{domain}/success/",
        cancel_url=f"{domain}/cancel/",
    )

    return JsonResponse({"sessionId": session.id})


# ===============================
# ADMIN: ORDERS LIST
# ===============================
@login_required
def admin_orders(request):
    if not request.user.is_staff:
        return HttpResponseForbidden("Admins only")

    payments = StripePayment.objects.all().order_by("-created_at")
    return render(request, "admin_orders.html", {"payments": payments})


# ===============================
# ADMIN: ORDER DETAIL (POPUP JSON)
# ===============================
@login_required
def order_detail(request, payment_intent_id):
    if not request.user.is_staff:
        return HttpResponseForbidden("Admins only")

    payment = get_object_or_404(StripePayment, payment_intent_id=payment_intent_id)

    stripe_data = {}
    stripe_usd_amount = 0
    customer_email = None
    customer_name = None
    receipt_url = None

    try:
        # 1️⃣ Retrieve PaymentIntent
        pi = stripe.PaymentIntent.retrieve(payment.payment_intent_id)
        stripe_usd_amount = (pi.amount or 0) / 100

        # 2️⃣ Retrieve Charge (THIS IS THE KEY FIX)
        if pi.latest_charge:
            ch = stripe.Charge.retrieve(pi.latest_charge)

            receipt_url = ch.receipt_url
            customer_email = ch.billing_details.email
            customer_name = ch.billing_details.name

        stripe_data = {
            "id": pi.id,
            "amount": stripe_usd_amount,
            "currency": pi.currency.upper() if pi.currency else None,
            "status": pi.status,
            "receipt_email": customer_email,
            "customer_name": customer_name,
            "receipt_url": receipt_url,
        }

    except Exception as e:
        return JsonResponse({"error": f"Stripe error: {str(e)}"}, status=500)

    # ===============================
    # DB DATA + PKR CONVERSION
    # ===============================
    usd_amount = float(payment.amount) if payment.amount and payment.amount > 0 else stripe_usd_amount
    pkr_amount = round(usd_amount * USD_TO_PKR, 2) if usd_amount else None

    return JsonResponse({
        "db": {
            "payment_intent_id": payment.payment_intent_id,
            "customer_email": payment.customer_email or customer_email,
            "amount": usd_amount,
            "amount_pkr": pkr_amount,
            "currency": payment.currency.upper() if payment.currency else stripe_data.get("currency"),
            "status": payment.status,
            "created_at": payment.created_at.isoformat() if payment.created_at else None,
            "checkout_session_id": payment.checkout_session_id,
            "product_name": payment.product_name,
        },
        "stripe": stripe_data
    })


# ===============================
# SUCCESS / CANCEL
# ===============================
def success(request):
    return render(request, "success.html")


def cancel(request):
    return render(request, "cancel.html")
