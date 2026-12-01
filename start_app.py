#!/usr/bin/env python3
"""
EcoChat Bio-AI Studio Launcher
Starts local server (port 5200) + Cloudflare Mobile Tunnel + Desktop Shortcut.
"""

import os
import sys
import time
import subprocess
import re
import socket
from pathlib import Path

APP_DIR = Path(__file__).resolve().parent
TOOLS_DIR = Path("E:/AI_Studio/tools")
CLOUDFLARED = TOOLS_DIR / "cloudflared.exe"
URL_FILE = APP_DIR / "mobile_url.txt"
DESKTOP = Path(os.path.expanduser("~")) / "Desktop"

def get_local_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"

def start():
    print("=" * 65)
    print("🌿 STARTING ECOCHAT BIO-DEGRADABLE DUAL AI & VIDEO STUDIO")
    print("=" * 65)

    # 1. Start Server on Port 5200
    server_script = APP_DIR / "server.py"
    server_proc = subprocess.Popen([sys.executable, str(server_script), "5200"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.5)
    print("[✓] EcoChat Server active on http://localhost:5200")

    # Local Wi-Fi IP
    local_ip = get_local_ip()
    wifi_url = f"http://{local_ip}:5200"
    print(f"[✓] Local Wi-Fi Mobile URL: {wifi_url}")

    # 2. Launch Cloudflare Tunnel (log to file so stderr pipe never blocks)
    tunnel_url = None
    if CLOUDFLARED.exists():
        print("[✓] Establishing Cloudflare secure worldwide mobile tunnel...")
        tunnel_log = APP_DIR / "tunnel.log"
        log_f = open(tunnel_log, "w", encoding="utf-8", errors="replace")
        cmd = [str(CLOUDFLARED), "tunnel", "--url", "http://localhost:5200"]
        tunnel_proc = subprocess.Popen(cmd, stdout=log_f, stderr=subprocess.STDOUT)
        
        start_t = time.time()
        while time.time() - start_t < 25:
            time.sleep(0.5)
            try:
                txt = tunnel_log.read_text(encoding="utf-8", errors="replace")
                m = re.search(r'(https://[a-zA-Z0-9-]+\.trycloudflare\.com)', txt)
                if m:
                    tunnel_url = m.group(1)
                    break
            except Exception:
                pass

    if tunnel_url:
        URL_FILE.write_text(tunnel_url.strip(), encoding="utf-8")
        print("=" * 65)
        print("🌍 WORLDWIDE MOBILE ACCESS LIVE (4G/5G/Any Network):")
        print(f"👉 {tunnel_url}")
        print("=" * 65)
    else:
        tunnel_url = wifi_url
        print(f"[!] Tunnel taking longer; local mobile URL: {wifi_url}")

    # 3. Create Desktop Shortcut
    shortcut_path = DESKTOP / "EcoChat Bio-AI Studio.url"
    with open(shortcut_path, "w", encoding="utf-8") as f:
        f.write(f"[InternetShortcut]\nURL=http://localhost:5200\nIconIndex=0\n")
    print(f"[✓] Desktop shortcut created: {shortcut_path}")

    # Keep alive
    return tunnel_url

if __name__ == "__main__":
    url = start()
    print(f"\nApp ready. Open in browser: {url}")
    # Don't exit immediately so processes persist
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        pass
