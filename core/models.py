from django.db import models

class CsvRow(models.Model):
 
    source_file = models.CharField(max_length=255)

    col1 = models.CharField(max_length=10)
    col2 = models.EmailField(max_length=254)
    col3 = models.CharField(max_length=2)
    col4 = models.IntegerField()
    col5 = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.source_file} - {self.col1}"


class PdfInvoice(models.Model):
    
    file_name = models.CharField(max_length=255)
    pages = models.PositiveIntegerField()
    cufe = models.TextField(null=True, blank=True)
    file_size_bytes = models.BigIntegerField()

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.file_name