from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from functools import partial
import sys
class Static(SimpleHTTPRequestHandler):
    extensions_map={**SimpleHTTPRequestHandler.extensions_map,'.js':'application/javascript','.json':'application/json','.glb':'model/gltf-binary','.mesh':'application/octet-stream','.rt':'text/plain','.rs':'text/plain','.blood':'text/plain','.woff2':'font/woff2'}
    def list_directory(self,path): self.send_error(404)
    def end_headers(self):
        self.send_header('Cache-Control','no-cache, no-store, must-revalidate')
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('Referrer-Policy','no-referrer')
        self.send_header('Content-Security-Policy',"default-src 'self'; script-src 'self'; img-src 'self' data: blob:; style-src 'self'; object-src 'none'; frame-ancestors 'none'")
        super().end_headers()
    def log_message(self,*args): pass
if __name__=='__main__':
    root=Path(__file__).resolve().parent/'public'
    port=int(sys.argv[1]) if len(sys.argv)>1 else 4826
    httpd=ThreadingHTTPServer(('127.0.0.1',port),partial(Static,directory=str(root)))
    print(f'Voxel Garage   http://127.0.0.1:{port}/', flush=True)
    httpd.serve_forever()

