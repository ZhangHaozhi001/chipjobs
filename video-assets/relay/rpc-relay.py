# Local CORS relay: forwards JSON-RPC POSTs to real X Layer RPCs via requests (egress-aware).
import json, sys
from http.server import BaseHTTPRequestHandler, HTTPServer
import requests

UPSTREAM = {
    '/rpc1': 'https://rpc.xlayer.tech',
    '/rpc2': 'https://xlayer.drpc.org',
}

class H(BaseHTTPRequestHandler):
    def do_POST(self):
        up = UPSTREAM.get(self.path)
        if not up:
            self.send_response(404); self.end_headers(); return
        body = self.rfile.read(int(self.headers.get('Content-Length', 0)))
        try:
            r = requests.post(up, data=body, headers={'content-type': 'application/json'}, timeout=120)
            data = r.content
        except Exception as e:
            data = json.dumps({'jsonrpc': '2.0', 'id': 1, 'error': {'code': -1, 'message': str(e)}}).encode()
        self.send_response(200)
        self.send_header('content-type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(data)
    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'content-type')
        self.end_headers()
    def log_message(self, *a):
        pass

HTTPServer(('127.0.0.1', 19601), H).serve_forever()
