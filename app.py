import json
import sys
from pathlib import Path
from flask import Flask, render_template
import socket
import webbrowser
from urllib.request import urlopen
from werkzeug.serving import make_server

project_dir = Path(__file__).resolve().parent
if (project_dir / ".deps").is_dir():
    sys.path.append(str(project_dir / ".deps"))


app = Flask(__name__)
checklist_path = project_dir / "data" / "checklist.json"
with checklist_path.open(encoding="utf-8") as file:
    sections = json.load(file)


@app.get("/")
def index():
    return render_template("index.html", sections=sections)


if __name__ == "__main__":
    url = "http://127.0.0.1:5000/"
    try:
        with urlopen(url, timeout=2) as response:
            running = b'id="checklist-title"' in response.read()
    except OSError:
        running = False

    if running:
        webbrowser.open(url)
    else:
        with make_server("0.0.0.0", 5000, app, threaded=True) as server:
            print(url, flush=True)
            try:
                addresses = socket.getaddrinfo(socket.gethostname(), 5000, socket.AF_INET, socket.SOCK_STREAM)
            except OSError:
                addresses = []
            for address in sorted({entry[4][0] for entry in addresses}):
                if not address.startswith("127."):
                    print(f"Network: http://{address}:5000/", flush=True)
            webbrowser.open(url)
            try:
                server.serve_forever()
            except KeyboardInterrupt:
                pass
