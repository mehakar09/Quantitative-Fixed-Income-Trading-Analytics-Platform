from datetime import datetime

def get_current_timestamp():
    return datetime.utcnow().isoformat()

def format_percentage(value):
    return f"{value:.2f}%"

def format_currency(value):
    return f"${value:.2f}"