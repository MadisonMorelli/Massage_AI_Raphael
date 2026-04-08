from fpdf import FPDF


def clean_text(text):

    return text.encode("latin-1", "ignore").decode("latin-1")


def export_memory_pdf(chat_history):

    if not chat_history:
        return None

    pdf = FPDF()

    pdf.add_page()

    pdf.set_font("Arial", "", 12)

    pdf.multi_cell(0, 8, clean_text("Raphael Study Buddy Chat Log\n\n"))

    for q, a in chat_history:

        pdf.multi_cell(0, 8, clean_text(f"Q: {q}"))

        pdf.multi_cell(0, 8, clean_text(f"A: {a}"))

        pdf.ln(3)

    return pdf.output(dest="S").encode("latin1")