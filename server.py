from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from urllib.request import Request, urlopen
from urllib.error import URLError
import socket
import os

CHANNELS = {'radiogoose','oldschool','rus','deep','bigroom','rock','phonk','electro','midtempo','dnb','trance','dancecore','harddance','hardstyle','hardcore','relax','hypertechno','dubstep','newyear'}
class Handler(SimpleHTTPRequestHandler):
    def do_GET(self):
        if not self.path.startswith('/radio/'):
            return super().do_GET()
        slug = self.path.split('?', 1)[0].removeprefix('/radio/')
        if slug not in CHANNELS:
            self.send_error(404); return
        for host in ('stream.radiogoose.ru', 'stream4.radiogoose.ru', 'stream3.radiogoose.ru', 'stream5.radiogoose.ru', 'stream1.radiogoose.ru', 'stream2.radiogoose.ru'):
            try:
                req = Request(f'https://{host}/listen/{slug}/play', headers={'User-Agent': 'Mozilla/5.0', 'Accept': '*/*'})
                upstream = urlopen(req, timeout=15)
                self.send_response(200)
                self.send_header('Content-Type', upstream.headers.get('Content-Type', 'audio/mpeg'))
                self.send_header('Cache-Control', 'no-store')
                self.end_headers()
                try:
                    while True:
                        chunk = upstream.read(8192)
                        if not chunk: break
                        self.wfile.write(chunk)
                        self.wfile.flush()
                except (BrokenPipeError, ConnectionResetError, socket.timeout, OSError):
                    pass
                finally:
                    upstream.close()
                return
            except (URLError, TimeoutError, OSError):
                continue
        self.send_error(502, 'Radio stream unavailable')

if __name__ == '__main__':
    ThreadingHTTPServer(('0.0.0.0', int(os.environ.get('PORT', '8000'))), Handler).serve_forever()
