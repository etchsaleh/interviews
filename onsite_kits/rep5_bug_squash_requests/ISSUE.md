# Reported problem

One report from a team that uses this copy of requests. It comes with a
minimal reproduction that uses only the public API and a local server; save
the snippet as a file outside `src/` and run it with `python snippet.py` (with
the venv active). It needs no internet connection.

## Uploads from a file hang when the server redirects

**Posting a file object fails with `ReadTimeout` after a 307 redirect;
posting the same data as bytes works**

Our storage service moved its upload endpoint: `POST /upload` now answers
`307 Temporary Redirect` with `Location: /v2/upload`. A 307 tells the client
to repeat the same method with the same body at the new location, and
requests follows it.

Uploads where we pass the contents as `bytes` still work. Uploads where we
pass an open file (`data=open(path, "rb")`), which is how our exporter
streams large reports, now hang until the timeout. Without a timeout they
hang for good. The server log shows the first `POST /upload` arrive and
answer 307, then the `POST /v2/upload` arrive and never finish reading its
body.

```python
import io
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import requests


class Storage(BaseHTTPRequestHandler):
    """/upload answers 307 to /v2/upload, which echoes the body it receives."""

    def do_POST(self):
        if self.path == "/upload":
            self.send_response(307)
            self.send_header("Location", "/v2/upload")
            self.send_header("Content-Length", "0")
            self.end_headers()
            self.rfile.read(int(self.headers["Content-Length"]))
            return
        body = self.rfile.read(int(self.headers["Content-Length"]))
        self.send_response(200)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


server = ThreadingHTTPServer(("127.0.0.1", 0), Storage)
threading.Thread(target=server.serve_forever, daemon=True).start()
url = f"http://127.0.0.1:{server.server_port}/upload"

r = requests.post(url, data=b"report-2026-11.csv contents", timeout=5)
print("bytes:      ", r.status_code, r.content)

r = requests.post(url, data=io.BytesIO(b"report-2026-11.csv contents"), timeout=5)
print("file object:", r.status_code, r.content)
```

Expected:

```
bytes:       200 b'report-2026-11.csv contents'
file object: 200 b'report-2026-11.csv contents'
```

Actual: the first line prints as expected; the second call waits five
seconds and raises
`requests.exceptions.ReadTimeout: HTTPConnectionPool(host='127.0.0.1', port=...): Read timed out. (read timeout=5)`.
