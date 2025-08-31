from flask import Blueprint, request, jsonify, send_file
from models import db, Customer, Invoice, InvoiceItem
from fpdf import FPDF
import os
from datetime import datetime

routes = Blueprint('routes', __name__)

# Ensure invoices folder exists
if not os.path.exists("invoices"):
    os.makedirs("invoices")

# -------------------- Generate Invoice --------------------
@routes.route('/generate_invoice', methods=['POST'])
def generate_invoice():
    try:
        data = request.get_json()

        # Validate input
        if not data or 'customer' not in data or 'products' not in data:
            return jsonify({"message": "Invalid input!"}), 400

        customer_data = data['customer']
        products_data = data['products']

        if not products_data or len(products_data) == 0:
            return jsonify({"message": "Add at least one product!"}), 400

        # Save Customer
        customer = Customer(
            name=customer_data.get('name'),
            email=customer_data.get('email'),
            phone=customer_data.get('phone'),
            address=customer_data.get('address')
        )
        db.session.add(customer)
        db.session.commit()

        # Generate Invoice
        invoice_number = f"INV{datetime.now().strftime('%Y%m%d%H%M%S')}"
        grand_total = sum(p['quantity'] * p['price'] for p in products_data)

        invoice = Invoice(
            invoice_number=invoice_number,
            customer_id=customer.id,
            total_amount=grand_total
        )
        db.session.add(invoice)
        db.session.commit()

        # Save Invoice Items
        for p in products_data:
            item = InvoiceItem(
                invoice_id=invoice.id,
                product_name=p['name'],
                quantity=p['quantity'],
                price=p['price'],
                total=p['quantity'] * p['price']
            )
            db.session.add(item)
        db.session.commit()

        # -------------------- Create PDF --------------------
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Arial", 'B', 16)
        pdf.cell(0, 10, "Invoice", ln=True, align="C")

        pdf.set_font("Arial", '', 12)
        pdf.ln(10)
        pdf.cell(0, 10, f"Invoice No: {invoice_number}", ln=True)
        pdf.cell(0, 10, f"Date: {datetime.now().strftime('%d-%m-%Y')}", ln=True)
        pdf.ln(10)
        pdf.cell(0, 10, f"Customer Name: {customer.name}", ln=True)
        pdf.cell(0, 10, f"Email: {customer.email}", ln=True)
        pdf.cell(0, 10, f"Phone: {customer.phone}", ln=True)
        pdf.multi_cell(0, 10, f"Address: {customer.address}")
        pdf.ln(10)

        pdf.set_font("Arial", 'B', 12)
        pdf.cell(80, 10, "Product", border=1)
        pdf.cell(30, 10, "Qty", border=1)
        pdf.cell(40, 10, "Price", border=1)
        pdf.cell(40, 10, "Total", border=1)
        pdf.ln()

        pdf.set_font("Arial", '', 12)
        for item in products_data:
            total = item['quantity'] * item['price']
            pdf.cell(80, 10, item['name'], border=1)
            pdf.cell(30, 10, str(item['quantity']), border=1)
            pdf.cell(40, 10, f"${item['price']:.2f}", border=1)
            pdf.cell(40, 10, f"${total:.2f}", border=1)
            pdf.ln()

        pdf.ln(5)
        pdf.set_font("Arial", 'B', 12)
        pdf.cell(150, 10, "Grand Total:", align='R')
        pdf.cell(40, 10, f"${grand_total:.2f}", border=1)

        # Save PDF file
        file_path = f"invoices/{invoice_number}.pdf"
        pdf.output(file_path)

        return jsonify({
            "message": "Invoice generated successfully!",
            "invoice_path": file_path,
            "invoice_number": invoice_number
        })

    except Exception as e:
        print("Error:", e)
        return jsonify({"message": "Failed to generate invoice!", "error": str(e)}), 500

# -------------------- Download Invoice --------------------
@routes.route('/download_invoice/<invoice_number>', methods=['GET'])
def download_invoice(invoice_number):
    file_path = f"invoices/{invoice_number}.pdf"
    if os.path.exists(file_path):
        return send_file(file_path, as_attachment=True)
    return jsonify({"message": "Invoice not found!"}), 404
