# -*- coding: utf-8 -*-
import os
import sys
import time

try:
    from pyngrok import ngrok
except ImportError:
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "pyngrok"])
    from pyngrok import ngrok

print("ngrok tunnel starting...")
print("(Streamlit app must be running at localhost:8501)")
print()

# ngrok authtoken은 코드에 직접 쓰지 않는다.
#   NGROK_AUTHTOKEN=...  (.env·환경변수)
NGROK_AUTHTOKEN = os.getenv("NGROK_AUTHTOKEN")
if not NGROK_AUTHTOKEN:
    print("NGROK_AUTHTOKEN 환경변수가 없습니다. .env 나 셸 환경변수로 설정한 뒤 다시 실행하세요.")
    sys.exit(1)

ngrok.set_auth_token(NGROK_AUTHTOKEN)
tunnel = ngrok.connect(8501, "http")
public_url = tunnel.public_url

print("=" * 55)
print("  Public URL ready!")
print("  " + public_url)
print("=" * 55)
print()
print("Share this URL - anyone can access the app.")
print("Free plan: URL changes after ~2 hours.")
print("Access code: AIPORT2026")
print()
print("Press Ctrl+C to stop the tunnel.")
print()

try:
    while True:
        time.sleep(5)
except KeyboardInterrupt:
    print("\nStopping tunnel...")
    ngrok.disconnect(public_url)
    ngrok.kill()
    print("Tunnel closed.")
