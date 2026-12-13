# libros/urls.py
from django.urls import path

from .views import (
    VistaDetalleLibro,
    VistaEliminarResena,
    VistaListaLibros,
    VistaNuevaResena,
    VistaNuevoLibro,
)

urlpatterns = [
    path("", VistaListaLibros.as_view(), name="lista_libros"),
    path("<uuid:pk>/", VistaDetalleLibro.as_view(), name="detalle_libro"),
    path("<uuid:pk>/resena/", VistaNuevaResena.as_view(), name="nueva_resena"),
    path("nuevo/", VistaNuevoLibro.as_view(), name="nuevo_libro"),  # nuevo
    path(  # nuevo
        "resenas/<int:pk>/eliminar/",
        VistaEliminarResena.as_view(),
        name="eliminar_resena",
    ),
]
