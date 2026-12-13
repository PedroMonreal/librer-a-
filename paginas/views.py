from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import ListView, TemplateView

from ordenes.models import Orden


class VistaInicio(TemplateView):
    template_name = "inicio.html"


class VistaAcercaDe(TemplateView):  # nuevo
    template_name = "acerca_de.html"


class VistaMisOrdenes(LoginRequiredMixin, ListView):
    template_name = "mis_ordenes.html"
    context_object_name = "ordenes"

    def get_queryset(self):
        return Orden.objects.filter(
            comprador=self.request.user
        ).select_related(  # cambia
            "libro"
        )
