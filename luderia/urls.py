from django.urls import path

from luderia.views import inicio

urlpatterns = [
    path("", inicio, name="inicio"),
]
