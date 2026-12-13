# libros/views.py
from django.contrib.auth.mixins import (
    LoginRequiredMixin,
    PermissionRequiredMixin,
    UserPassesTestMixin,
)
from django.contrib.messages.views import SuccessMessageMixin
from django.shortcuts import get_object_or_404
from django.views.generic import CreateView, DeleteView, DetailView, ListView

from .forms import FormularioResena
from .models import Libro, Resena

from django.db.models import Q  # nuevo


class VistaListaLibros(ListView):
    model = Libro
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
        return context

    def form_valid(self, form):
        if self.libro.resenas.filter(autor=self.request.user).exists():
            form.add_error(None, "Ya escribiste una reseña de este libro.")
            return self.form_invalid(form)
        form.instance.libro = self.libro
        form.instance.autor = self.request.user
        return super().form_valid(form)


class VistaNuevoLibro(PermissionRequiredMixin, CreateView):  # cambia
    model = Libro
    fields = ["titulo", "autor", "precio", "portada"]
    template_name = "libros/nuevo_libro.html"
    permission_required = "libros.add_libro"  # nuevo


class VistaEliminarResena(  # nuevo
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


class VistaBusqueda(ListView):  # nuevo
    context_object_name = "libros"
    template_name = "libros/busqueda.html"

    def get_queryset(self):
        self.consulta = self.request.GET.get("q", "").strip()
        if not self.consulta:
            return Libro.objects.none()
        return Libro.objects.filter(
            Q(titulo__unaccent__icontains=self.consulta)  # cambia
            | Q(autor__unaccent__icontains=self.consulta)  # cambia
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["consulta"] = self.consulta
        return context
