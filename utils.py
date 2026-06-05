import random
import string
import hashlib
from datetime import datetime, date
from typing import Optional, Dict, Any
import re

def generate_invoice(prefix: str = "") -> str:
    """
    Generate random invoice ID (maksimal 16 karakter)
    Format: 4 huruf acak + tanggal (YYMMDD) + jam (HHMMSS)
    Contoh: ABCD2410151430 (14 karakter)
    """
    if prefix:
        random_part = prefix.upper()[:4]  # Maksimal 4 karakter
    else:
        random_part = ''.join(random.choices(string.ascii_uppercase, k=4))
    
    # Gunakan 6 digit tanggal (YYMMDD) + 6 digit waktu (HHMMSS) = total 16 karakter
    date_part = datetime.now().strftime('%y%m%d%H%M%S')  # 12 digit
    return f"{random_part}{date_part}"  # Total 4+12=16 karakter
def generate_barcode() -> str:
    """
    Generate random barcode 13 digit (simulasi)
    Format: 13 digit angka random
    """
    return ''.join(random.choices(string.digits, k=13))

def hash_password(password: str) -> str:
    """
    Hash password menggunakan MD5 (sesuai dengan database existing)
    Note: MD5 tidak aman untuk production, tapi karena legacy system pakai MD5
    """
    return hashlib.md5(password.encode()).hexdigest()

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verifikasi password dengan hash MD5"""
    return hash_password(plain_password) == hashed_password

def format_currency(amount: int) -> str:
    """Format integer ke format Rupiah"""
    return f"Rp {amount:,:}".replace(",", ".")

def calculate_ppn(amount: int, rate: int = 10) -> int:
    """Hitung PPN (default 10%)"""
    return int(amount * rate / 100)

def calculate_discount(amount: int, discount_percent: int) -> int:
    """Hitung diskon dalam persen"""
    return int(amount * discount_percent / 100)

def calculate_profit(selling_price: int, buying_price: int, qty: int = 1) -> int:
    """Hitung keuntungan"""
    return (selling_price - buying_price) * qty

def validate_email(email: str) -> bool:
    """Validasi format email"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def validate_phone(phone: str) -> bool:
    """Validasi nomor telepon (minimal 10 digit, hanya angka dan +,-,spasi)"""
    cleaned = re.sub(r'[\s\-\(\)\+]', '', phone)
    return cleaned.isdigit() and len(cleaned) >= 10

def format_date(date_obj: Optional[date]) -> str:
    """Format date object ke string DD/MM/YYYY"""
    if date_obj:
        return date_obj.strftime('%d/%m/%Y')
    return ""

def parse_date(date_string: str) -> Optional[date]:
    """Parse string tanggal dengan berbagai format"""
    formats = ['%Y-%m-%d', '%d/%m/%Y', '%d-%m-%Y', '%Y%m%d']
    for fmt in formats:
        try:
            return datetime.strptime(date_string, fmt).date()
        except ValueError:
            continue
    return None

def generate_report_id(report_type: str) -> str:
    """Generate ID untuk laporan"""
    date_part = datetime.now().strftime('%Y%m%d')
    time_part = datetime.now().strftime('%H%M%S')
    return f"RPT_{report_type}_{date_part}_{time_part}"

def clean_string(text: str) -> str:
    """Bersihkan string dari spasi berlebih dan uppercase"""
    if not text:
        return ""
    return " ".join(text.strip().split())

def truncate_string(text: str, max_length: int = 50, suffix: str = "...") -> str:
    """Potong string jika melebihi batas"""
    if len(text) <= max_length:
        return text
    return text[:max_length - len(suffix)] + suffix

def calculate_stock_value(stock: int, buy_price: int) -> int:
    """Hitung nilai total stok (HPP)"""
    return stock * buy_price

def is_valid_barcode(barcode: str) -> bool:
    """Validasi barcode (minimal 8 digit, maksimal 20 digit)"""
    return barcode and barcode.isdigit() and 8 <= len(barcode) <= 20

def get_current_timestamp() -> datetime:
    """Get current datetime untuk createdDate/modifiedDate"""
    return datetime.now()

def safe_divide(a: int, b: int, default: int = 0) -> float:
    """Safe division (menghindari ZeroDivisionError)"""
    if b == 0:
        return default
    return a / b

def calculate_average_price(total_price: int, total_qty: int) -> int:
    """Hitung harga rata-rata"""
    if total_qty == 0:
        return 0
    return total_price // total_qty

def generate_member_code() -> str:
    """Generate kode member (format: 5 digit zero-padded)"""
    import time
    random_num = random.randint(1, 99999)
    return str(random_num).zfill(5)

def get_transaction_status_text(status: str) -> str:
    """Convert status code ke text"""
    status_map = {
        '1': 'Lunas',
        '2': 'Hutang',
        '3': 'Dibatalkan',
        'Y': 'Aktif',
        'N': 'Tidak Aktif'
    }
    return status_map.get(status, 'Unknown')

def is_stock_sufficient(stock: int, requested_qty: int) -> bool:
    """Cek apakah stok cukup"""
    return stock >= requested_qty

def calculate_total_with_tax(subtotal: int, tax_rate: int = 10, discount: int = 0) -> Dict[str, int]:
    """
    Hitung total dengan pajak dan diskon
    Return: {
        'subtotal': int,
        'discount_amount': int,
        'after_discount': int,
        'tax_amount': int,
        'total': int
    }
    """
    discount_amount = calculate_discount(subtotal, discount)
    after_discount = subtotal - discount_amount
    tax_amount = calculate_ppn(after_discount, tax_rate)
    total = after_discount + tax_amount
    
    return {
        'subtotal': subtotal,
        'discount_amount': discount_amount,
        'after_discount': after_discount,
        'tax_amount': tax_amount,
        'total': total
    }

def validate_qty(qty: int, min_qty: int = 1, max_qty: int = 9999) -> bool:
    """Validasi quantity"""
    return min_qty <= qty <= max_qty

def format_barcode_for_display(barcode: str) -> str:
    """Format barcode untuk display (kelompok 4 digit)"""
    if not barcode:
        return ""
    return ' '.join(barcode[i:i+4] for i in range(0, len(barcode), 4))

def generate_sku(product_name: str, category_id: int) -> str:
    """
    Generate SKU dari nama produk dan category
    Format: CATXXX-NAMA (max 20 chars)
    """
    clean_name = clean_string(product_name).upper().replace(" ", "")[:10]
    return f"CAT{str(category_id).zfill(3)}-{clean_name}"






















