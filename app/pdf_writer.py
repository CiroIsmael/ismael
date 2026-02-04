import os

def _escape_text(t: str) -> str:
    return t.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)").replace("\r", "").replace("\t", "    ")

def write_pdf(text: str, path: str) -> None:
    content_lines = _escape_text(text).split("\n")
    y = 760
    lines = []
    for line in content_lines:
        lines.append(f"BT /F1 12 Tf 50 {y} Td ({line}) Tj ET")
        y -= 16
        if y < 50:
            lines.append(f"BT /F1 12 Tf 50 50 Td () Tj ET")
            break
    stream = ("\n".join(lines)).encode("latin-1", errors="ignore")
    objects = []
    objects.append(b"1 0 obj << /Type /Catalog /Pages 2 0 R >> endobj\n")
    objects.append(b"2 0 obj << /Type /Pages /Kids [3 0 R] /Count 1 >> endobj\n")
    objects.append(b"3 0 obj << /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >> endobj\n")
    objects.append(b"4 0 obj << /Type /Font /Subtype /Type1 /BaseFont /Helvetica >> endobj\n")
    objects.append(f"5 0 obj << /Length {len(stream)} >> stream\n".encode("latin-1") + stream + b"\nendstream endobj\n")
    xref = []
    buf = b"%PDF-1.4\n"
    offsets = [0]
    for obj in objects:
        offsets.append(len(buf))
        buf += obj
    xref_start = len(buf)
    xref.append(f"xref\n0 {len(objects)+1}\n0000000000 65535 f \n".encode("latin-1"))
    for off in offsets[1:]:
        xref.append(f"{off:010d} 00000 n \n".encode("latin-1"))
    trailer = f"trailer << /Size {len(objects)+1} /Root 1 0 R >>\nstartxref\n{xref_start}\n%%EOF\n".encode("latin-1")
    data = buf + b"".join(xref) + trailer
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(data)
