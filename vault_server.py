#!/usr/bin/env python3
"""
Vault Explorer — server locale
Uso: python vault_server.py        (porta default 7777)
     python vault_server.py 9999   (porta custom)
Poi apri Firefox → http://localhost:7777
"""

import http.server
import json
import os
import sys
import urllib.parse
import webbrowser
from pathlib import Path

VAULT_DIR   = Path(__file__).parent
PORT        = int(sys.argv[1]) if len(sys.argv) > 1 else 7777
TEXT_EXTS   = {
    'md','txt','ps1','sh','bash','py','js','ts','cpp','c','h','cs','java',
    'yaml','yml','json','toml','ini','conf','config','css','sql','xml',
    'rb','go','rs','kt','swift','php','lua',
}
SKIP_DIRS   = {'.obsidian', '.git', 'node_modules', '__pycache__', '.idea'}
MAX_CONTENT = 3 * 1024 * 1024   # 3 MB — file più grandi vengono indicizzati senza contenuto

# ───────────────────────���─────────────────────────────────
def scan_vault():
    files = []
    for root, dirs, filenames in os.walk(VAULT_DIR):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
        for fname in sorted(filenames):
            if fname in ('vault-explorer.html', 'vault_server.py', 'vault_server.bat', 'vault_server.sh'):
                continue
            fpath  = Path(root) / fname
            rel    = fpath.relative_to(VAULT_DIR).as_posix()
            ext    = fname.rsplit('.', 1)[-1].lower() if '.' in fname else ''
            try:
                size = fpath.stat().st_size
            except OSError:
                size = 0
            content = ''
            if ext in TEXT_EXTS and size < MAX_CONTENT:
                try:
                    content = fpath.read_text(encoding='utf-8', errors='replace')
                except Exception:
                    pass
            files.append({'name': fname, 'path': rel,
                          'ext': ext, 'size': size, 'content': content})
    return files

# ─────────────────────────────────────────────────────────
class VaultHandler(http.server.BaseHTTPRequestHandler):

    def log_message(self, fmt, *args):
        pass   # log silenzioso

    def _cors(self):
        self.send_header('Access-Control-Allow-Origin', '*')

    def send_json(self, data, status=200):
        body = json.dumps(data, ensure_ascii=False).encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self._cors()
        self.end_headers()
        self.wfile.write(body)

    def send_file(self, fpath, mime):
        try:
            data = Path(fpath).read_bytes()
            self.send_response(200)
            self.send_header('Content-Type', mime)
            self.send_header('Content-Length', str(len(data)))
            self._cors()
            self.end_headers()
            self.wfile.write(data)
        except Exception as e:
            self.send_json({'error': str(e)}, 404)

    def do_OPTIONS(self):
        self.send_response(204)
        self._cors()
        self.send_header('Access-Control-Allow-Methods', 'GET, POST')
        self.end_headers()

    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        path   = parsed.path.rstrip('/')

        if path == '/api/save':
            length  = int(self.headers.get('Content-Length', 0))
            body    = self.rfile.read(length)
            try:
                data    = json.loads(body.decode('utf-8'))
                rel     = data.get('path', '')
                content = data.get('content', '')
                if not rel:
                    self.send_json({'error': 'path mancante'}, 400)
                    return
                target = (VAULT_DIR / rel).resolve()
                # Safety: must stay inside vault dir
                if not str(target).startswith(str(VAULT_DIR.resolve())):
                    self.send_json({'error': 'path non autorizzato'}, 403)
                    return
                target.write_text(content, encoding='utf-8')
                # Update in-memory index entry (content)
                self.send_json({'ok': True, 'path': rel})
            except Exception as e:
                self.send_json({'error': str(e)}, 500)
        else:
            self.send_response(404)
            self.end_headers()

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        path   = parsed.path.rstrip('/')
        params = urllib.parse.parse_qs(parsed.query)

        if path in ('', '/'):
            self.send_file(VAULT_DIR / 'vault-explorer.html', 'text/html; charset=utf-8')

        elif path == '/api/index':
            files = scan_vault()
            self.send_json({'files': files, 'vault': VAULT_DIR.name,
                            'total': len(files)})

        elif path == '/api/file':
            rel = params.get('p', [''])[0]
            try:
                content = (VAULT_DIR / rel).read_text(encoding='utf-8', errors='replace')
                self.send_json({'content': content, 'path': rel})
            except Exception as e:
                self.send_json({'error': str(e)}, 404)

        else:
            self.send_response(404)
            self.end_headers()


# ─────────────────────────────────────────────────────────
if __name__ == '__main__':
    url = f'http://localhost:{PORT}'
    print(f'  Vault Explorer  →  {url}')
    print(f'  Vault dir       →  {VAULT_DIR}')
    print(f'  Ctrl+C per fermare\n')
    try:
        server = http.server.HTTPServer(('127.0.0.1', PORT), VaultHandler)
        webbrowser.open(url)
        server.serve_forever()
    except KeyboardInterrupt:
        print('\nServer fermato.')
    except OSError as e:
        print(f'Errore porta {PORT}: {e}')
        print(f'Prova: python vault_server.py 8888')
