from django import forms


class MultipleFileInput(forms.ClearableFileInput):
    allow_multiple_selected = True


class MultipleFileField(forms.FileField):
    widget = MultipleFileInput

    def clean(self, data, initial=None):
        if data is None:
            return []
        if not isinstance(data, (list, tuple)):
            data = [data]
        return [super().clean(d, initial) for d in data]


class CsvUploadForm(forms.Form):
    file = forms.FileField(label="Archivo (CSV/TXT separado por comas)")

    def clean_file(self):
        f = self.cleaned_data["file"]
        name = (f.name or "").lower()
        if not (name.endswith(".csv") or name.endswith(".txt")):
            raise forms.ValidationError("Solo se permiten archivos .csv o .txt")
        return f


class PdfUploadForm(forms.Form):
    files = MultipleFileField(label="Archivos PDF (puedes seleccionar varios)")

    def clean_files(self):
        files = self.cleaned_data["files"]
        for f in files:
            if not f.name.lower().endswith(".pdf"):
                raise forms.ValidationError(f"Archivo no permitido: {f.name}. Solo PDFs.")
        return files