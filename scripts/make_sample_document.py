"""Build data/samples/er-record-sample.pdf from the made-up text in er-record-sample.json.

Run: `uv run python scripts/make_sample_document.py`. The content is synthetic; no real patient data.
"""

import json
from datetime import UTC, datetime
from pathlib import Path

from fpdf import FPDF

SAMPLES = Path(__file__).resolve().parents[1] / "data" / "samples"


def build(source: Path, target: Path) -> int:
    spec = json.loads(source.read_text(encoding="utf-8"))
    pdf = FPDF(format="letter")
    pdf.set_creation_date(datetime(2026, 12, 1, tzinfo=UTC))  # fixed, so rebuilding gives the same bytes
    pdf.set_title(spec["title"])
    for lines in spec["pages"]:
        pdf.add_page()
        pdf.set_font("Helvetica", "B", 9)
        pdf.cell(0, 6, spec["title"], new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "B", 14)
        pdf.cell(0, 10, lines[0], new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "", 11)
        for line in lines[1:]:
            pdf.multi_cell(0, 7, line, new_x="LMARGIN", new_y="NEXT")
    pdf.output(str(target))
    return len(spec["pages"])


if __name__ == "__main__":
    pages = build(SAMPLES / "er-record-sample.json", SAMPLES / "er-record-sample.pdf")
    print(f"wrote {pages} pages to {SAMPLES / 'er-record-sample.pdf'}")
