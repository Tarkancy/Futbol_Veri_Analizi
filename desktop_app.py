import os
import subprocess
import sys
import time
import tkinter as tk
import webview


def start_streamlit():
  base_path = getattr(
      sys, '_MEIPASS', os.path.dirname(os.path.abspath(__file__))
  )
  app_path = os.path.join(base_path, 'app.py')

  cmd = [
      sys.executable,
      '-m',
      'streamlit',
      'run',
      app_path,
      '--server.headless=true',
      '--server.port=8501',
  ]

  # Arka planda konsol penceresi çıkmadan çalıştırma ayarı (Windows)
  startupinfo = None
  if os.name == 'nt':
    startupinfo = subprocess.STARTUPINFO()
    startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW

  return subprocess.Popen(
      cmd,
      stdout=subprocess.DEVNULL,
      stderr=subprocess.DEVNULL,
      startupinfo=startupinfo,
  )


if __name__ == '__main__':
  # 1. Streamlit sunucusunu başlat
  process = start_streamlit()
  time.sleep(2.5)

  # 2. Doğrudan Özel Masaüstü Penceresi Aç
  try:
    window = webview.create_window(
        title='FC StreamAnalytics Pro',
        url='http://localhost:8501',
        width=1280,
        height=800,
        resizable=True,
    )
    webview.start()
  except Exception:
    pass
  finally:
    # Pencere kapatıldığında arka plan sunucusunu sonlandır
    if process:
      process.terminate()