import json
import os
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse

root = os.path.dirname(os.path.dirname(__file__))
web_dir = os.path.join(root, "web")

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        p = urlparse(self.path).path
        if p == "/" or p == "/index.html":
            fpath = os.path.join(web_dir, "index.html")
            if os.path.exists(fpath):
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.end_headers()
                with open(fpath, "rb") as f:
                    self.wfile.write(f.read())
            else:
                self.send_response(404)
                self.end_headers()
            return
        if p.startswith("/static/"):
            fpath = os.path.join(web_dir, p.replace("/static/", ""))
            if os.path.exists(fpath):
                ct = "text/plain"
                if fpath.endswith(".js"):
                    ct = "application/javascript"
                elif fpath.endswith(".css"):
                    ct = "text/css"
                elif fpath.endswith(".pdf"):
                    ct = "application/pdf"
                self.send_response(200)
                self.send_header("Content-Type", ct)
                self.end_headers()
                with open(fpath, "rb") as f:
                    self.wfile.write(f.read())
            else:
                self.send_response(404)
                self.end_headers()
            return
        if p.startswith("/download/"):
            fpath = os.path.join(root, p.lstrip("/"))
            if os.path.exists(fpath):
                self.send_response(200)
                self.send_header("Content-Type", "application/pdf")
                self.end_headers()
                with open(fpath, "rb") as f:
                    self.wfile.write(f.read())
            else:
                self.send_response(404)
                self.end_headers()
            return
        self.send_response(404)
        self.end_headers()

    def do_POST(self):
        p = urlparse(self.path).path
        if p == "/ask":
            l = int(self.headers.get("Content-Length", "0"))
            body = self.rfile.read(l)
            try:
                data = json.loads(body.decode("utf-8"))
            except Exception:
                data = {}
            q = str(data.get("question", "")).strip()
            default_recipient = os.getenv("DEFAULT_RECIPIENT", "i2311822@continental.edu.pe")
            e = default_recipient
            try:
                from .main import run_pipeline
                res = run_pipeline(q, e)
            except Exception as ex:
                res = {"answer": "Error interno inicializando la canalización.", "email_status": "skipped", "error": str(ex)}
            pdf_path = res.get("pdf_path", "")
            rel_pdf = ""
            if pdf_path and os.path.exists(pdf_path):
                rel_pdf = os.path.relpath(pdf_path, root).replace("\\", "/")
            out = {
                "answer": res.get("answer", ""),
                "email_status": res.get("email_status", ""),
                "pdf_path": rel_pdf,
                "download_url": f"/download/{rel_pdf}" if rel_pdf else "",
                "error": res.get("error", "")
            }
            pay = json.dumps(out).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(pay)))
            self.end_headers()
            self.wfile.write(pay)
            return
        self.send_response(404)
        self.end_headers()

def serve(host="127.0.0.1", port=8000):
    httpd = ThreadingHTTPServer((host, port), Handler)
    httpd.serve_forever()

if __name__ == "__main__":
    serve()
