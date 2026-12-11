"""Local test server. Run: python server.py  then open http://localhost:8000
Stands in for the WordPress API. Not for real use: no payment checks."""
import json, re, secrets
from email.parser import BytesParser
from email.policy import default
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / 'data'
(DATA / 'uploads').mkdir(parents=True, exist_ok=True)
(DATA / 'gifts').mkdir(exist_ok=True)


class Handler(SimpleHTTPRequestHandler):
    # Some Windows PCs report the wrong type for these files
    extensions_map = {**SimpleHTTPRequestHandler.extensions_map, '.svg': 'image/svg+xml',
                      '.webp': 'image/webp', '.png': 'image/png', '.css': 'text/css', '.js': 'text/javascript'}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    # Always load fresh files, so a new copy is not hidden by the browser cache
    def end_headers(self):
        self.send_header('Cache-Control', 'no-store')
        super().end_headers()

    def send(self, body, kind='application/json', code=200):
        raw = body.encode() if isinstance(body, str) else json.dumps(body).encode()
        self.send_response(code)
        self.send_header('Content-Type', kind + '; charset=utf-8')
        self.send_header('Content-Length', str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        path = self.path.split('?')[0]
        def load(name):
            return (ROOT / name).read_text(encoding='utf-8')
        if path in ('/', '/birthday', '/birthday/'):
            return self.send(load('index.html'), 'text/html')
        if path in ('/girlfriend', '/girlfriend/'):
            return self.send(load('girlfriend.html'), 'text/html')
        gift = re.fullmatch(r'/s/([a-z0-9]+)/?', path)
        if gift:
            file = DATA / 'gifts' / (gift[1] + '.json')
            data = file.read_text(encoding='utf-8') if file.exists() else '{"error":"missing"}'
            safe = data.replace('<', '\\u003c')
            gf = (DATA / 'gifts' / (gift[1] + '.gf')).exists()
            name, var = ('girlfriend.html', 'OM_GIRLFRIEND_DATA') if gf else ('index.html', 'OM_BIRTHDAY_DATA')
            page = load(name)
            tag = '<script>window.' + var + '=' + safe + ';</script>\n</head>'
            return self.send(page.replace('</head>', tag, 1), 'text/html')
        if path.startswith('/wp-json/'):
            return self.send({'ok': False})
        if path.startswith(('/assets/', '/assets-gf/', '/data/uploads/')) or path == '/local-stubs.js':
            return super().do_GET()
        self.send_error(404)

    def do_POST(self):
        path = self.path.split('?')[0]
        size = int(self.headers.get('Content-Length') or 0)
        if size > 8_000_000:
            return self.send({'error': 'too_large'}, code=413)
        raw = self.rfile.read(size)
        if path.endswith('/upload-photo'):
            head = f"Content-Type: {self.headers['Content-Type']}\r\n\r\n".encode()
            for part in BytesParser(policy=default).parsebytes(head + raw).iter_parts():
                if part.get_param('name', header='content-disposition') == 'image':
                    name = secrets.token_hex(8) + ('.webp' if part.get_content_type() == 'image/webp' else '.jpg')
                    (DATA / 'uploads' / name).write_bytes(part.get_payload(decode=True))
                    url = f"http://{self.headers['Host']}/data/uploads/{name}"
                    return self.send({'success': True, 'data': {'url': url, 'display_url': url}})
            return self.send({'success': False}, code=400)
        try:
            body = json.loads(raw or b'{}')
        except ValueError:
            body = {}
        if path.endswith('/create-order'):
            return self.send({'order_id': 'order_local_' + secrets.token_hex(6), 'amount': 19900, 'key': 'rzp_test_LOCAL'})
        if path.endswith('/create'):
            code = secrets.token_hex(4)
            (DATA / 'gifts' / (code + '.json')).write_text(json.dumps(body.get('data', {})), encoding='utf-8')
            if body.get('product') == 'girlfriend':
                (DATA / 'gifts' / (code + '.gf')).write_text('', encoding='utf-8')
            return self.send({'code': code})
        if path.endswith('/gift-pin'):
            return self.send({'ok': False})
        self.send({'ok': True})


if __name__ == '__main__':
    print('Open http://localhost:8000')
    ThreadingHTTPServer(('127.0.0.1', 8000), Handler).serve_forever()
