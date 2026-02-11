from app.schemas.invoice_schema import InvoiceSchema
from pydantic import ValidationError


def run_test():
    print("--- 🧪 Testing Invoice Schema Cleaning ---")

    # Test data mimicking your uploaded PDF format
    sample_data = {
        "invoice_number": "60475",
        "vendor_name": "Morar Inc",
        "total_amount": "8.028,26 €",  # Complex string from PDF
        "date": "11.02.2026"
    }

    try:
        invoice = InvoiceSchema(**sample_data)
        print(f"✅ Cleaned Amount: {invoice.total_amount}")
        print(f"✅ Type: {type(invoice.total_amount)}")
    except ValidationError as e:
        print(f"❌ Validation failed: {e}")


if __name__ == "__main__":
    run_test()
