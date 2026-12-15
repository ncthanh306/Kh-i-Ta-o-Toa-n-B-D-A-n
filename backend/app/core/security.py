import ipaddress
import socket
from urllib.parse import urlparse

ALLOWED_IMAGE_MIMES = {"image/png", "image/jpeg", "image/webp"}
MAX_IMAGE_SIZE_BYTES = 10 * 1024 * 1024

def validate_safe_url(url: str) -> tuple[bool, str]:
    try:
        parsed = urlparse(url)
        if parsed.scheme not in ("http", "https"):
            return False, "Chi ho tro HTTP hoac HTTPS."
        hostname = parsed.hostname
        if not hostname:
            return False, "URL khong hop le."
        ip_str = socket.gethostbyname(hostname)
        ip = ipaddress.ip_address(ip_str)
        if ip.is_private or ip.is_loopback or ip.is_reserved or ip.is_link_local:
            return False, f"Tu choi truy cap IP noi bo: {ip_str}"
        return True, "OK"
    except Exception as e:
        return False, f"Loi ten mien: {str(e)}"

def validate_image_constraints(content_type: str, size_bytes: int) -> tuple[bool, str]:
    if content_type not in ALLOWED_IMAGE_MIMES:
        return False, "Chi nhan anh PNG, JPEG, WebP."
    if size_bytes > MAX_IMAGE_SIZE_BYTES or size_bytes == 0:
        return False, "Dung luong anh khong hop le (toi da 10MB)."
    return True, "OK"
