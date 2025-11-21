import os
import sys
import threading
import time
import fitz

def resource_path(name):
    base = getattr(sys, '_MEIPASS', os.path.abspath('.'))
    return os.path.join(base, name)

def run_streamlit(script, port):
    from streamlit.web import cli as stcli
    import sys as _sys
    _sys.argv = [
        'streamlit', 'run', script,
        '--server.port', str(port),
        '--server.headless=true',
        '--browser.gatherUsageStats=false'
    ]
    stcli.main()

def open_ui(url):
    try:
        import webview
        webview.create_window('PDF 合并裁剪工具', url, width=1000, height=800)
        webview.start()
    except Exception:
        import webbrowser
        webbrowser.open(url)
        while True:
            time.sleep(3600)

def main():
    script = resource_path('pdf_tool.py')
    port = int(os.environ.get('PDF_TOOL_PORT', '8501'))
    t = threading.Thread(target=run_streamlit, args=(script, port), daemon=True)
    t.start()
    time.sleep(3)
    url = f'http://127.0.0.1:{port}'
    open_ui(url)

if __name__ == '__main__':
    main()