import csv
import re
from io import TextIOWrapper

EMAIL_RE = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")


def validate_csv_upload(uploaded_file):
    
    result = {"ok": False, "errors": [], "rows": [], "total_rows": 0, "global_error": None}

    try:
        wrapper = TextIOWrapper(uploaded_file.file, encoding="utf-8")
        reader = csv.reader(wrapper, delimiter=",")

        for row_num, row in enumerate(reader, start=1):
            if len(row) != 5:
                result["errors"].append(
                    {
                        "row": row_num,
                        "col": "estructura",
                        "value": str(row),
                        "msg": f"Cantidad de columnas inválida: se esperaban 5 y llegaron {len(row)}.",
                    }
                )
                continue

            c1 = row[0].strip()
            c2 = row[1].strip()
            c3 = row[2].strip().upper()
            c4_raw = row[3].strip()
            c5 = row[4]

            # Col 1: entero 3..10 caracteres
            if not (c1.isdigit() and 3 <= len(c1) <= 10):
                result["errors"].append(
                    {"row": row_num, "col": 1, "value": c1, "msg": "Debe ser entero (solo dígitos) de 3 a 10 caracteres."}
                )

            # Col 2: email
            if not EMAIL_RE.match(c2):
                result["errors"].append(
                    {"row": row_num, "col": 2, "value": c2, "msg": "Debe ser un correo electrónico válido."}
                )

            # Col 3: CC o TI
            if c3 not in ("CC", "TI"):
                result["errors"].append(
                    {"row": row_num, "col": 3, "value": c3, "msg": "Solo se permiten los valores 'CC' o 'TI'."}
                )

            # Col 4: entero entre 500000 y 1500000
            try:
                c4 = int(c4_raw)
                if not (500000 <= c4 <= 1500000):
                    result["errors"].append(
                        {"row": row_num, "col": 4, "value": c4_raw, "msg": "Debe estar entre 500000 y 1500000."}
                    )
            except ValueError:
                result["errors"].append(
                    {"row": row_num, "col": 4, "value": c4_raw, "msg": "Debe ser un número entero."}
                )
                c4 = None

            row_has_errors = any(e["row"] == row_num for e in result["errors"])
            if not row_has_errors:
                result["rows"].append((c1, c2, c3, int(c4_raw), c5))

        result["total_rows"] = row_num if "row_num" in locals() else 0
        result["ok"] = len(result["errors"]) == 0 and result["total_rows"] > 0

        if result["total_rows"] == 0:
            result["global_error"] = "El archivo está vacío."

    except UnicodeDecodeError:
        result["global_error"] = "No se pudo leer el archivo en UTF-8. Guárdalo como UTF-8 e intenta de nuevo."
    except Exception as e:
        result["global_error"] = f"Error procesando el archivo: {e}"

    return result