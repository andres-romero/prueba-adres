import re
from io import BytesIO
from pypdf import PdfReader

CUFE_RE = re.compile(r"(\b([0-9a-fA-F]\n*){95,100}\b)")


def extract_cufe_from_text(text: str):
    m = CUFE_RE.search(text or "")
    if not m:
        return None
    return re.sub(r"\s+", "", m.group(1))


def process_uploaded_pdfs(uploaded_files):
   
    results = []

    for f in uploaded_files:
        file_name = f.name
        size_bytes = getattr(f, "size", None) or 0

        try:
            data = f.read()
            bio = BytesIO(data)

            reader = PdfReader(bio)
            pages = len(reader.pages)

            texts = []
            for p in reader.pages:
                texts.append(p.extract_text() or "")
            full_text = "\n".join(texts)

            cufe = extract_cufe_from_text(full_text)

            results.append(
                {
                    "file_name": file_name,
                    "pages": pages,
                    "cufe": cufe,
                    "file_size_bytes": size_bytes,
                    "error": None,
                }
            )
        except Exception as e:
            results.append(
                {
                    "file_name": file_name,
                    "pages": 0,
                    "cufe": None,
                    "file_size_bytes": size_bytes,
                    "error": str(e),
                }
            )

    return results