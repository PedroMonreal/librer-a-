# ordenes/views.py
from decimal import Decimal
import json

import stripe
from django.conf import settings
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import HttpResponse, HttpResponseBadRequest
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse
from django.utils import timezone
from django.views import View
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from django.views.generic import ListView, TemplateView

from libros.models import Libro

from .models import Orden


def cliente_stripe():
    return stripe.StripeClient(settings.STRIPE_SECRET_KEY)


def _errores_firma_stripe():
    errores = [
        getattr(getattr(stripe, "error", None), "SignatureVerificationError", None),
        getattr(getattr(stripe, "errors", None), "SignatureVerificationError", None),
    ]
    return tuple(err for err in errores if err is not None)


class VistaComprarLibro(LoginRequiredMixin, View):
    http_method_names = ["post"]

    def post(self, request, pk):
        libro = get_object_or_404(Libro, pk=pk)
        orden = Orden.objects.create(
            comprador=request.user, libro=libro, precio=libro.precio
        )
        url_exito = request.build_absolute_uri(reverse("orden_exito"))
        monto_centavos = int((orden.precio * Decimal("100")).quantize(Decimal("1")))
        sesion = cliente_stripe().v1.checkout.sessions.create(
            params={
                "mode": "payment",
                "line_items": [
                    {
                        "price_data": {
                            "currency": "mxn",
                            "unit_amount": monto_centavos,
                            "product_data": {"name": libro.titulo},
                        },
                        "quantity": 1,
                    }
                ],
                "customer_email": request.user.email,
                "client_reference_id": str(orden.id),
                "success_url": url_exito + "?session_id={CHECKOUT_SESSION_ID}",
                "cancel_url": request.build_absolute_uri(libro.get_absolute_url()),
            }
        )
        orden.sesion_stripe = sesion.id
        orden.save()
        return redirect(sesion.url)


class VistaMisOrdenes(LoginRequiredMixin, ListView):
    model = Orden
    template_name = "ordenes/mis_ordenes.html"
    context_object_name = "ordenes"

    def get_queryset(self):
        return Orden.objects.filter(comprador=self.request.user).select_related("libro")


class VistaOrdenExito(LoginRequiredMixin, TemplateView):
    template_name = "ordenes/orden_exito.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        sesion_id = self.request.GET.get("session_id", "")
        context["orden"] = (
            Orden.objects.filter(
                comprador=self.request.user,
                sesion_stripe=sesion_id,
            )
            .select_related("libro")
            .first()
            if sesion_id
            else None
        )
        return context


@csrf_exempt
@require_POST
def webhook_stripe(request):
    payload = request.body
    firma = request.META.get("HTTP_STRIPE_SIGNATURE", "")
    secreto_webhook = getattr(settings, "STRIPE_WEBHOOK_SECRET", "")

    if secreto_webhook:
        try:
            evento = stripe.Webhook.construct_event(payload, firma, secreto_webhook)
        except (ValueError, *_errores_firma_stripe()):
            return HttpResponseBadRequest("Firma o payload inválido")
    else:
        try:
            data = json.loads(payload.decode("utf-8"))
            evento = stripe.Event.construct_from(data, stripe.api_key)
        except (ValueError, UnicodeDecodeError):
            return HttpResponseBadRequest("JSON inválido")

    if evento.type == "checkout.session.completed":
        sesion = evento.data.object.to_dict()
        orden = None
        orden_id = sesion.get("client_reference_id")
        if orden_id:
            orden = Orden.objects.filter(pk=orden_id).first()
        if orden is None and sesion.get("id"):
            orden = Orden.objects.filter(sesion_stripe=sesion["id"]).first()
        if orden and orden.estado != Orden.Estado.PAGADA:
            orden.estado = Orden.Estado.PAGADA
            orden.fecha_pago = timezone.now()
            orden.save()

    return HttpResponse(status=200)
