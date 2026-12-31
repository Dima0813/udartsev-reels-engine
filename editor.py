"""Local browser editor for the CPU reel renderer. No remote service."""
import argparse
import io
import json
import math
import tempfile
import threading
import time
import webbrowser
import shutil
from urllib.parse import unquote
from assets import import_asset, list_assets, MAX_UPLOAD
from voice import windows_voice, piper_voice
from brief import compile_brief
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from layout import check
from render import render
from scene import build

ROOT = Path(__file__).resolve().parent
LIMIT = 64 * 1024

class EditorServer(ThreadingHTTPServer):
    daemon_threads = True

    def __init__(self, port, work, assets=None):
        self.work = Path(work)
        self.assets = Path(assets) if assets is not None else self.work/'assets'
        self.lock = threading.Lock()
        self.job = {'state': 'idle'}
        super().__init__(('127.0.0.1', port), Handler)
        self.origin = f'http://127.0.0.1:{self.server_port}'

    def start_render(self, spec):
        with self.lock:
            if self.job['state'] == 'rendering':
                raise RuntimeError('A render is already running.')
            self.job = {'state': 'rendering', 'started': time.monotonic()}
        def work():
            try:
                source = self.work / 'scenario.json'
                source.write_text(json.dumps(spec, ensure_ascii=False), encoding='utf-8')
                render(source, self.work / 'reel.mp4', self.assets)
                with self.lock:
                    self.job = {'state': 'ready', 'bytes': (self.work / 'reel.mp4').stat().st_size}
            except Exception as exc:
                with self.lock:
                    self.job = {'state': 'error', 'message': str(exc)}
        threading.Thread(target=work, daemon=True).start()

    def status(self):
        with self.lock:
            result = dict(self.job)
        if result['state'] == 'rendering':
            result['elapsed'] = round(time.monotonic() - result.pop('started'))
        return result

class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass

    def send_data(self, code, body, content_type, attachment=False):
        self.send_response(code)
        self.send_header('Content-Type', content_type)
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('Content-Security-Policy', "default-src 'self'; img-src 'self' blob:; media-src 'self' blob:; object-src 'none'; frame-ancestors 'none'; base-uri 'none'")
        if attachment:
            self.send_header('Content-Disposition', 'attachment; filename="reel.mp4"')
        self.end_headers()
        try:
            self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError):
            pass

    def reply(self, value, code=200):
        self.send_data(code, json.dumps(value, ensure_ascii=False).encode(), 'application/json; charset=utf-8')

    def allowed(self):
        if self.headers.get('Host') != self.server.origin.split('://', 1)[1]:
            self.reply({'error': 'Use the local editor URL.'}, 403)
            return False
        return True

    def do_GET(self):
        if not self.allowed():
            return
        static = {
            '/': ('index.html', 'text/html; charset=utf-8'),
            '/app.js': ('app.js', 'text/javascript; charset=utf-8'),
            '/style.css': ('style.css', 'text/css; charset=utf-8'),
        }
        if self.path in static:
            name, mime = static[self.path]
            self.send_data(200, (ROOT/'editor'/name).read_bytes(), mime)
        elif self.path == '/api/demo':
            self.send_data(200, (ROOT/'demo.json').read_bytes(), 'application/json; charset=utf-8')
        elif self.path == '/api/assets':
            self.reply({'assets':list_assets(self.server.assets)})
        elif self.path == '/api/status':
            self.reply(self.server.status())
        elif self.path == '/api/video':
            with self.server.lock:
                if self.server.job['state'] != 'ready':
                    self.reply({'error':'Video is not ready.'}, 409)
                    return
                data = (self.server.work/'reel.mp4').read_bytes()
            self.send_data(200, data, 'video/mp4', attachment=True)
        else:
            self.reply({'error':'Not found.'}, 404)

    def do_POST(self):
        if not self.allowed():
            return
        if self.headers.get('Origin') != self.server.origin:
            self.reply({'error':'Only the local editor can send requests.'}, 403);return
        if self.path in ('/api/assets/image','/api/assets/video','/api/assets/audio'):
            if self.headers.get_content_type()!='application/octet-stream':self.reply({'error':'Invalid media upload'},400);return
            try:
                length=int(self.headers.get('Content-Length','0'))
                if not 0<length<=MAX_UPLOAD:self.reply({'error':'Media must be smaller than 80 MB'},413);return
                kind=self.path.rsplit('/',1)[1];name=unquote(self.headers.get('X-Media-Name','Imported media'))[:160]
                with tempfile.TemporaryDirectory() as tmp:
                    p=Path(tmp)/'input';remaining=length
                    with p.open('wb') as out:
                        while remaining:
                            chunk=self.rfile.read(min(remaining,1024*1024))
                            if not chunk:raise ValueError('Incomplete upload')
                            out.write(chunk);remaining-=len(chunk)
                    meta=import_asset(self.server.assets,p,kind,name)
                self.reply(meta,201)
            except (ValueError,OSError) as exc:self.reply({'error':str(exc)},400)
            return
        if self.headers.get_content_type() != 'application/json':
            self.reply({'error':'Only JSON requests are accepted.'}, 403);return
        if self.path not in ('/api/preview','/api/render','/api/voice','/api/brief'):
            self.reply({'error':'Not found.'}, 404);return
        try:
            length = int(self.headers.get('Content-Length', '0'))
            if not 0 < length <= LIMIT:
                self.reply({'error':'Scenario is too large or empty.'}, 413)
                return
            data = json.loads(self.rfile.read(length))
            if self.path=='/api/brief':
                self.reply(compile_brief(data['text']));return
            spec = data['spec']
            check(spec)
            if self.path == '/api/voice':
                provider=data.get('provider','windows')
                if provider not in ('piper','windows'):raise ValueError('Unknown voice provider')
                self.reply((piper_voice if provider=='piper' else windows_voice)(spec,self.server.assets));return
            if self.path == '/api/preview':
                at = data.get('at', 0)
                if type(at) not in (int,float) or not math.isfinite(at) or not 0 <= at <= spec['duration']:
                    raise ValueError('Preview time is outside the clip.')
                im = build(spec,self.server.assets)(min(at, spec['duration'] - 1/30))
                im.thumbnail((360,640))
                out = io.BytesIO()
                im.save(out,format='PNG')
                self.send_data(200,out.getvalue(),'image/png')
            else:
                # Check text fit on the finished frame before starting encoding.
                build(spec,self.server.assets)(spec['duration'] - 1/30)
                self.server.start_render(spec)
                self.reply({'state':'rendering'},202)
        except RuntimeError as exc:
            self.reply({'error':str(exc)},409)
        except (ValueError, KeyError, TypeError, AttributeError, IndexError, OverflowError) as exc:
            self.reply({'error':str(exc)},400)

def main():
    parser = argparse.ArgumentParser(description='Local UDARTSEV Reels Editor')
    parser.add_argument('--port', type=int, default=0)
    parser.add_argument('--no-browser', action='store_true')
    ns = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix='reels-editor-') as tmp:
        with EditorServer(ns.port, tmp, ROOT/'assets') as server:
            print(f'Editor: {server.origin}', flush=True)
            print('Keep this window open. Ctrl+C to stop.', flush=True)
            if not ns.no_browser:
                webbrowser.open(server.origin)
            try:
                server.serve_forever()
            except KeyboardInterrupt:
                pass

if __name__ == '__main__':
    main()
