import re


def parse_quote_request(text):

    text = text.upper()

    # detectar código producto
    code_pattern = r"\b\d{2}[A-Z]{2}\d{2}\b"
    code_match = re.search(code_pattern, text)

    product_code = None
    if code_match:
        product_code = code_match.group(0)

    # detectar cantidad
    qty_pattern = r"\b\d+\b"
    qty_match = re.search(qty_pattern, text)

    quantity = 1
    if qty_match:
        quantity = int(qty_match.group(0))

    return {
        "product_code": product_code,
        "quantity": quantity
    }