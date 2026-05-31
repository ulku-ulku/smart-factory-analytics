"""PDF rapor oluşturucu."""

from datetime import datetime
from io import BytesIO

from fpdf import FPDF


class ReportPDF(FPDF):
    def header(self):
        self.set_font("Helvetica", "B", 14)
        self.cell(0, 10, "Akilli Fabrika Analitik Raporu", align="C", new_x="LMARGIN", new_y="NEXT")
        self.set_font("Helvetica", "", 9)
        self.cell(
            0, 6,
            f"Tarih: {datetime.now().strftime('%d.%m.%Y %H:%M')}",
            align="C", new_x="LMARGIN", new_y="NEXT",
        )
        self.ln(5)

    def footer(self):
        self.set_y(-15)
        self.set_font("Helvetica", "I", 8)
        self.cell(0, 10, f"Sayfa {self.page_no()}", align="C")


def generate_pdf_report(title: str, sections: dict[str, list[str]]) -> bytes:
    pdf = ReportPDF()
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 10, title, new_x="LMARGIN", new_y="NEXT")
    pdf.ln(5)

    for section_title, items in sections.items():
        pdf.set_font("Helvetica", "B", 11)
        pdf.cell(0, 8, section_title, new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "", 10)
        for item in items:
            pdf.multi_cell(0, 6, f"  - {item}")
        pdf.ln(3)

    buffer = BytesIO()
    pdf.output(buffer)
    return buffer.getvalue()
