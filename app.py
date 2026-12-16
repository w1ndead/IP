import json
import os
import socket
import subprocess
import sys
import webbrowser
from pathlib import Path
from urllib.request import urlopen

project_dir = Path(__file__).resolve().parent
deps_dir = project_dir / ".deps"
if deps_dir.is_dir():
    sys.path.insert(0, str(deps_dir))

try:
    from flask import Flask, render_template
    from werkzeug.serving import make_server
except ModuleNotFoundError:
    if __name__ != "__main__" or os.environ.get("IP_DEPS_INSTALLED") == "1":
        raise
    print("Installing site dependencies...", flush=True)
    subprocess.run(
        [sys.executable, "-m", "pip", "install", "--upgrade", "--target",
         str(deps_dir), "-r", str(project_dir / "requirements.txt")],
        check=True,
    )
    # Restart with a clean import state after installing the dependencies.
    sys.exit(subprocess.call([sys.executable, str(Path(__file__).resolve()), *sys.argv[1:]],
                             env={**os.environ, "IP_DEPS_INSTALLED": "1"}))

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
