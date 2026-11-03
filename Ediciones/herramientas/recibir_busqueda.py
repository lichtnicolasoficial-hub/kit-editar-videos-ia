"""Tiny local receiver for image-search results posted from the built-in browser (Bing page JS -> this PC).

Usage: python recibir_busqueda.py <carpeta> [puerto=8765]
Each POST body (JSON {"query": [url, ...]}) is saved as <carpeta>/recibido_<n>.json; then run
buscar_imagenes.py <workdir> <that file> for the numbered sheets. Listens on 127.0.0.1 only.
"""
import json, os, sys
from http.server import BaseHTTPRequestHandler, HTTPServer

OUT = os.path.abspath(sys.argv[1])
os.makedirs(OUT, exist_ok=True)
PORT = int(sys.argv[2]) if len(sys.argv) > 2 else 8765


class H(BaseHTTPRequestHandler):
    def _cors(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "content-type")
        self.send_header("Access-Control-Allow-Private-Network", "true")

    def do_OPTIONS(self):
        self.send_response(204)
        self._cors()
        self.end_headers()

    def do_POST(self):
        body = self.rfile.read(int(self.headers.get("Content-Length", 0)))
        data = json.loads(body)
        n = len([f for f in os.listdir(OUT) if f.startswith("recibido_")]) + 1
        path = os.path.join(OUT, f"recibido_{n}.json")
        json.dump(data, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        self.send_response(200)
        self._cors()
        self.end_headers()
        self.wfile.write(path.encode())
        print("guardado", path, flush=True)

    def do_GET(self):  # pages with a strict CSP block fetch(); an <img src="...?d=<json>"> or a new tab still reaches us
        from urllib.parse import parse_qs, urlparse
        q = parse_qs(urlparse(self.path).query)
        if "d" in q:
            data = json.loads(q["d"][0])
            n = len([f for f in os.listdir(OUT) if f.startswith("recibido_")]) + 1
            path = os.path.join(OUT, f"recibido_{n}.json")
            json.dump(data, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
            print("guardado", path, flush=True)
        self.send_response(200)
        self.send_header("Content-Type", "image/gif")
        self._cors()
        self.end_headers()
        self.wfile.write(b"GIF89a\x01\x00\x01\x00\x80\x00\x00\x00\x00\x00\xff\xff\xff!\xf9\x04\x01\x00\x00\x00\x00,\x00\x00\x00\x00\x01\x00\x01\x00\x00\x02\x02D\x01\x00;")

    def log_message(self, *a):
        pass


HTTPServer(("127.0.0.1", PORT), H).serve_forever()
