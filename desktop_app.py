"""Uygulamayı kendi penceresinde açar."""
import os
import socket
import subprocess
import sys
import time
import urllib.request

BASE_PATH = os.path.dirname(os.path.abspath(__file__))
STARTUP_SECONDS = 60
SERVER_FLAG = '--sunucu'


def free_port():
    with socket.socket() as s:
        s.bind(('127.0.0.1', 0))
        return s.getsockname()[1]


def start_streamlit(port):
    options = {}
    if os.name == 'nt':
        options['creationflags'] = subprocess.CREATE_NO_WINDOW
    # .exe içinde "python -m streamlit" yoktur; program kendini sunucu olarak yeniden başlatır
    command = [sys.executable, SERVER_FLAG] if getattr(sys, 'frozen', False) else [sys.executable, '-m', 'streamlit']
    # Tema .streamlit/config.toml içinde; Streamlit onu çalışma klasöründe arar
    return subprocess.Popen(
        [*command, 'run', 'app.py', '--server.headless=true', '--global.developmentMode=false',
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


def run_server():
    """Paketlenmiş programın sunucu kopyası."""
    # Penceresiz .exe'de bu akışlar yoktur, Streamlit ise onlara yazar
    sys.stdout = sys.stdout or open(os.devnull, 'w', encoding='utf-8')
    sys.stderr = sys.stderr or open(os.devnull, 'w', encoding='utf-8')
    from streamlit.web import cli
    sys.argv = ['streamlit', *sys.argv[2:]]
    cli.main()


def main():
    import webview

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
    if SERVER_FLAG in sys.argv[1:2]:
        run_server()
    else:
        main()
