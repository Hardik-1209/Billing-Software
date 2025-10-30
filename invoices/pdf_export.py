from fpdf import FPDF
import os

def export_invoice_to_pdf(invoice, customer, items, output_dir="invoices"):
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    pdf.cell(200, 10, "INVOICE", ln=True, align="C")
    pdf.ln(10)
    pdf.cell(100, 10, f"Invoice ID: {invoice['id']}", ln=True)
    pdf.cell(100, 10, f"Date: {invoice['date']}", ln=True)
    pdf.cell(100, 10, f"Customer: {customer['name']}", ln=True)
    pdf.cell(100, 10, f"Phone: {customer['phone']}", ln=True)
    if customer.get('email'):
        pdf.cell(100, 10, f"Email: {customer['email']}", ln=True)
    pdf.ln(10)
    pdf.cell(40, 10, "Product", 1)
    pdf.cell(30, 10, "Qty", 1)
    pdf.cell(40, 10, "Price", 1)
    pdf.cell(40, 10, "Total", 1)
    pdf.ln()
    for item in items:
        pdf.cell(40, 10, str(item['name']), 1)
        pdf.cell(30, 10, str(item['quantity']), 1)
        pdf.cell(40, 10, f"{item['price']:.2f}", 1)
        pdf.cell(40, 10, f"{item['quantity']*item['price']:.2f}", 1)
        pdf.ln()
    pdf.ln(5)
    pdf.cell(100, 10, f"Subtotal: {invoice['total']:.2f}", ln=True)
    pdf.cell(100, 10, f"Tax: {invoice.get('tax', 0):.2f}", ln=True)
    pdf.cell(100, 10, f"Discount: {invoice.get('discount', 0):.2f}", ln=True)
    grand_total = invoice['total'] + invoice.get('tax', 0) - invoice.get('discount', 0)
    pdf.cell(100, 10, f"Grand Total: {grand_total:.2f}", ln=True)
    filename = os.path.join(output_dir, f"invoice_{invoice['id']}.pdf")
    pdf.output(filename)
    return filename 