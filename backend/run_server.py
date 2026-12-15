import os
import sys
import socket
import webbrowser
from threading import Timer
import uvicorn

if getattr(sys, 'frozen', False):
    sys.path.insert(0, sys._MEIPASS)

from app.main import app

def get_lan_ip() -> str:
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"

def open_dashboard():
    webbrowser.open("http://127.0.0")

if __name__ == "__main__":
    lan_ip = get_lan_ip()
    print("=" * 60)
    print("HE THONG PHAN TICH THI TRUONG AI (GIAI DOAN 1 -> 7)")
    print(f"• Tren may tinh : http://127.0.0")
    print(f"• Tren Android  : http://{lan_ip}:8000")
    print("=" * 60)
    Timer(2.0, open_dashboard).start()
    uvicorn.run(app, host="0.0.0.0", port=8000)
