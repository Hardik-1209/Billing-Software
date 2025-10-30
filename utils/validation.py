import re

def not_empty(value):
    return bool(value and str(value).strip())

def valid_price(value):
    try:
        return float(value) >= 0
    except (ValueError, TypeError):
        return False

def valid_quantity(value):
    try:
        return int(value) >= 0
    except (ValueError, TypeError):
        return False

def valid_phone(value):
    return bool(re.match(r"^\d{10,15}$", str(value)))

def valid_email(value):
    if not value:
        return True  # Email is optional
    return bool(re.match(r"^[\w\.-]+@[\w\.-]+\.\w+$", value)) 