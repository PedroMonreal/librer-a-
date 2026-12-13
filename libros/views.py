# libros/views.py
from django.contrib.auth.mixins import (
    LoginRequiredMixin,
    PermissionRequiredMixin,
    UserPassesTestMixin,
)
from django.contrib.messages.views import SuccessMessageMixin
from django.db.models import Avg, Count, Q
from django.shortcuts import get_object_or_404
from django.views.generic import CreateView, DeleteView, DetailView, ListView

from .forms import FormularioResena
from .models import Libro, Resena


def datos_de_resenas(libro):
    return {
        "resenas": libro.resenas.select_related("autor"),
        "estadisticas": libro.resenas.aggregate(
            promedio=Avg("calificacion"), total=Count("id")
        ),
    }


class VistaListaLibros(ListView):
    queryset = Libro.objects.order_by("titulo").annotate(
        promedio=Avg("resenas__calificacion")
    )
    context_object_name = "libros"
    template_name = "libros/lista_libros.html"


class VistaDetalleLibro(DetailView):
    model = Libro
    context_object_name = "libro"
    template_name = "libros/detalle_libro.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["ya_reseno"] = (
            self.request.user.is_authenticated
            and self.object.resenas.filter(autor=self.request.user).exists()
        )
        context["form"] = FormularioResena()
        context.update(datos_de_resenas(self.object))
        return context


class VistaNuevaResena(LoginRequiredMixin, CreateView):
    model = Resena
    form_class = FormularioResena
    template_name = "libros/detalle_libro.html"
    http_method_names = ["post"]

    def setup(self, request, *args, **kwargs):
        super().setup(request, *args, **kwargs)
        self.libro = get_object_or_404(Libro, pk=kwargs["pk"])

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["libro"] = self.libro
        context.update(datos_de_resenas(self.libro))
        return context

    def form_valid(self, form):
        if self.libro.resenas.filter(autor=self.request.user).exists():
            form.add_error(None, "Ya escribiste una reseña de este libro.")
            return self.form_invalid(form)
        form.instance.libro = self.libro
        form.instance.autor = self.request.user
        return super().form_valid(form)


class VistaNuevoLibro(PermissionRequiredMixin, CreateView):
    model = Libro
    fields = ["titulo", "autor", "precio", "portada"]
    template_name = "libros/nuevo_libro.html"
    permission_required = "libros.add_libro"


class VistaEliminarResena(
    LoginRequiredMixin, UserPassesTestMixin, SuccessMessageMixin, DeleteView
):
    model = Resena
    template_name = "libros/eliminar_resena.html"
    success_message = "Se eliminó la reseña."

    def test_func(self):
        usuario = self.request.user
        return self.get_object().autor == usuario or usuario.has_perm(
            "libros.moderar_resenas"
        )

    def get_success_url(self):
        return self.object.libro.get_absolute_url()


class VistaBusqueda(ListView):
    context_object_name = "libros"
    template_name = "libros/busqueda.html"

    def get_queryset(self):
        self.consulta = self.request.GET.get("q", "").strip()
        if not self.consulta:
            return Libro.objects.none()
        return Libro.objects.filter(
            Q(titulo__unaccent__icontains=self.consulta)
            | Q(autor__unaccent__icontains=self.consulta)
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["consulta"] = self.consulta
        return context
