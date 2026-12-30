"""
Generates realistic sample PDF resumes in the samples/ directory using pure Python
so students can download or upload real PDFs during the college project demonstration.
"""

from __future__ import annotations

import os
import textwrap
from sample_data import SAMPLE_RESUMES


def _pdf_escape(text: str) -> str:
    ascii_text = (
        text.replace("—", "-")
        .replace("–", "-")
        .replace("•", "-")
        .encode("latin-1", "replace")
        .decode("latin-1")
    )
    return ascii_text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def write_text_pdf(text: str, output_path: str) -> None:
    """Write plain text to a clean, single- or multi-page PDF 1.4 file."""
    wrapped_lines: list[tuple[str, bool]] = []
    for raw_line in text.strip().splitlines():
        stripped = raw_line.strip()
        if not stripped:
            wrapped_lines.append(("", False))
            continue
        is_heading = stripped.isupper() and len(stripped) <= 40
        chunks = textwrap.wrap(stripped, width=88) or [""]
        for chunk in chunks:
            wrapped_lines.append((chunk, is_heading))

    lines_per_page = 48
    pages_lines = [
        wrapped_lines[i : i + lines_per_page]
        for i in range(0, len(wrapped_lines), lines_per_page)
    ] or [[("", False)]]

    objects: list[bytes] = []

    # 1: Catalog, 2: Pages, 3: Helvetica, 4: Helvetica-Bold
    objects.append(b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n")
    page_obj_nums = [5 + idx * 2 for idx in range(len(pages_lines))]
    kids_ref = " ".join(f"{num} 0 R" for num in page_obj_nums)
    objects.append(
        f"2 0 obj\n<< /Type /Pages /Kids [{kids_ref}] /Count {len(pages_lines)} >>\nendobj\n".encode("latin-1")
    )
    objects.append(
        b"3 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj\n"
    )
    objects.append(
        b"4 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold >>\nendobj\n"
    )

    for idx, page_chunk in enumerate(pages_lines):
        page_num = 5 + idx * 2
        content_num = page_num + 1

        stream_cmds = ["BT"]
        y = 752
        for line_text, is_heading in page_chunk:
            if line_text:
                font = "/F2 11 Tf" if is_heading else "/F1 10 Tf"
                stream_cmds.append(f"{font} 1 0 0 1 48 {y} Tm ({_pdf_escape(line_text)}) Tj")
            y -= 14.5
        stream_cmds.append("ET")
        stream_bytes = "\n".join(stream_cmds).encode("latin-1")

        objects.append(
            f"{page_num} 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
            f"/Resources << /Font << /F1 3 0 R /F2 4 0 R >> >> /Contents {content_num} 0 R >>\nendobj\n".encode("latin-1")
        )
        objects.append(
            f"{content_num} 0 obj\n<< /Length {len(stream_bytes)} >>\nstream\n".encode("latin-1")
            + stream_bytes
            + b"\nendstream\nendobj\n"
        )

    pdf_chunks = [b"%PDF-1.4\n"]
    offsets = [0]
    current_offset = len(pdf_chunks[0])

    for obj in objects:
        offsets.append(current_offset)
        pdf_chunks.append(obj)
        current_offset += len(obj)

    xref_offset = current_offset
    xref_lines = [f"xref\n0 {len(offsets)}\n", "0000000000 65535 f \n"]
    for off in offsets[1:]:
        xref_lines.append(f"{off:010d} 00000 n \n")
    xref_bytes = "".join(xref_lines).encode("latin-1")

    trailer = (
        f"trailer\n<< /Size {len(offsets)} /Root 1 0 R >>\nstartxref\n{xref_offset}\n%%EOF\n"
    ).encode("latin-1")

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "wb") as f:
        f.write(b"".join(pdf_chunks) + xref_bytes + trailer)


def generate_all_sample_pdfs(output_dir: str = "samples") -> list[str]:
    """Generate all sample PDF resumes and return their paths."""
    os.makedirs(output_dir, exist_ok=True)
    created: list[str] = []
    for sample in SAMPLE_RESUMES.values():
        path = os.path.join(output_dir, sample["filename"])
        write_text_pdf(sample["text"], path)
        created.append(path)
    return created


if __name__ == "__main__":
    paths = generate_all_sample_pdfs()
    for p in paths:
        print(f"Generated {p}")
