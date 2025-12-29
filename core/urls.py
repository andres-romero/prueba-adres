from django.urls import path
from .views import home, csv_view, pdf_view

urlpatterns = [
    path("", home, name="home"),
    path("csv/", csv_view, name="csv"),
    path("pdf/", pdf_view, name="pdf"),
]