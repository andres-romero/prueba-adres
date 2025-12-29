from django.shortcuts import render, redirect
from django.db import transaction

from .forms import CsvUploadForm, PdfUploadForm
from .models import CsvRow, PdfInvoice
from .services.csv_validation import validate_csv_upload
from .services.pdf_extract import process_uploaded_pdfs
from django.core.paginator import Paginator
from django.db.models import Q
from django.db import transaction


def home(request):
    return redirect("csv")


def csv_view(request):
    form = CsvUploadForm(request.POST or None, request.FILES or None)

    context = {
        "form": form,
        "result": None,
    }

    if request.method == "POST" and form.is_valid():
        uploaded_file = form.cleaned_data["file"]
        validation = validate_csv_upload(uploaded_file)

        if validation["global_error"]:
            context["result"] = {
                "ok": False,
                "message": validation["global_error"],
                "errors": [],
                "total_rows": validation["total_rows"],
            }
            return render(request, "core/csv.html", context)

        if not validation["ok"]:
            context["result"] = {
                "ok": False,
                "message": "Se encontraron errores de validación. No se guardó nada en la base de datos.",
                "errors": validation["errors"],
                "total_rows": validation["total_rows"],
            }
            return render(request, "core/csv.html", context)

        rows_to_create = [
            CsvRow(
                source_file=uploaded_file.name,
                col1=r[0],
                col2=r[1],
                col3=r[2],
                col4=r[3],
                col5=r[4],
            )
            for r in validation["rows"]
        ]

        with transaction.atomic():
            CsvRow.objects.bulk_create(rows_to_create)

        context["result"] = {
            "ok": True,
            "message": f"Archivo validado y guardado en SQLite. Filas guardadas: {len(rows_to_create)}",
            "errors": [],
            "total_rows": validation["total_rows"],
        }

    return render(request, "core/csv.html", context)


def pdf_view(request):
    form = PdfUploadForm(request.POST or None, request.FILES or None)
    result = None

    if request.method == "POST" and form.is_valid():
        files = form.cleaned_data["files"]  # lista
        items = process_uploaded_pdfs(files)

        with transaction.atomic():
            for i in items:
                PdfInvoice.objects.create(
                    file_name=i["file_name"],
                    pages=i["pages"],
                    cufe=i["cufe"],
                    file_size_bytes=i["file_size_bytes"],
                )

        result = {
            "ok": True,
            "message": f"Procesamiento finalizado. PDFs guardados: {len(items)}",
            "items": items,
        }

    elif request.method == "POST":
        result = {
            "ok": False,
            "message": "Revisa el formulario. Asegúrate de subir uno o más PDFs válidos.",
            "items": [],
        }

    q = (request.GET.get("q") or "").strip()
    qs = PdfInvoice.objects.all().order_by("-id")

    if q:
        qs = qs.filter(
            Q(file_name__icontains=q) |
            Q(cufe__icontains=q)
        )

    paginator = Paginator(qs, 20)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    return render(request, "core/pdf.html", {
        "form": form,
        "result": result,
        "q": q,
        "page_obj": page_obj,
    })