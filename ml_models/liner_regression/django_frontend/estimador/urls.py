from django.urls import path

from . import views

urlpatterns = [
    path("", views.index, name="index"),
    path("api/calcular/", views.calcular, name="calcular"),
    path("api/estado/", views.estado, name="estado"),
]
