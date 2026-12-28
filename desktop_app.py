"""Uygulamayı kendi penceresinde açar."""
import os
import socket
import subprocess
import sys
import time
import urllib.request

import webview

BASE_PATH = os.path.dirname(os.path.abspath(__file__))
STARTUP_SECONDS = 60


def free_port():
    with socket.socket() as s:
        s.bind(('127.0.0.1', 0))
        return s.getsockname()[1]


def start_streamlit(port):
    options = {}
    if os.name == 'nt':
        options['creationflags'] = subprocess.CREATE_NO_WINDOW
    # Tema .streamlit/config.toml içinde; Streamlit onu çalışma klasöründe arar
    return subprocess.Popen(
        [sys.executable, '-m', 'streamlit', 'run', 'app.py', '--server.headless=true',
         f'--server.port={port}', '--server.address=127.0.0.1'],
        cwd=BASE_PATH, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, **options)


def wait_until_ready(process, port):
    deadline = time.time() + STARTUP_SECONDS
    while time.time() < deadline:
        if process.poll() is not None:
            return False
        try:
            with urllib.request.urlopen(f'http://127.0.0.1:{port}/_stcore/health', timeout=1):
                return True
        except OSError:
            time.sleep(0.2)
    return False


def main():
    port = free_port()
    process = start_streamlit(port)
    try:
        if not wait_until_ready(process, port):
            sys.exit('Uygulama başlatılamadı. "python -m streamlit run app.py" ile hatayı görebilirsin.')
        webview.settings['ALLOW_DOWNLOADS'] = True  # PDF ve CSV indirme
        webview.create_window('Futbol Analiz Stüdyosu', f'http://127.0.0.1:{port}', width=1360, height=860)
        webview.start()
    finally:
        process.terminate()


if __name__ == '__main__':
    main()
