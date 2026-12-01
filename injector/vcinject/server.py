"""Local web app. Listens on this computer only."""
import base64
import json
import pathlib
import queue
import re
import secrets
import tempfile
import threading
import traceback
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from . import art, build, db, rom
from .common import InjectError, load_config, save_config
from .console import Console

WEB = pathlib.Path(__file__).resolve().parent / "web"
MAX_BODY = 40 * 1024 * 1024


class App:
    def __init__(self):
        self.folder = tempfile.TemporaryDirectory(prefix="vcinject-out-")
        self.roms = {}
        self.uploads = {}
        self.jobs = {}
        self.queue = queue.Queue()
        threading.Thread(target=self._work, daemon=True).start()

    # ROMs and artwork

    def add_rom(self, raw, name):
        game = rom.read(raw, name)
        key = secrets.token_hex(8)
        self.roms[key] = game
        info = {"id": key, "file": name, "crc": game.crc, "code": game.code, "size": len(game.data),
                "title": rom.clean_title(game.stem), "publisher": "", "year": "", "match": "", "how": "",
                "art": [], "warning": ""}
        info["saveName"] = rom.ascii_name(info["title"], game.code or "game")
        try:
            entry, how = db.identify(game)
            if entry:
                info.update(match=entry["name"], how=how, publisher=entry.get("publisher", ""),
                            year=entry.get("year", ""), art=db.art_options(entry["name"]))
                if how == "exact":
                    info["title"] = rom.clean_title(entry["name"])
        except InjectError as error:
            info["warning"] = str(error)
        return info

    def pictures(self, spec):
        found = {}
        for use in ("icon", "banner"):
            chosen = spec.get(use) or {}
            if chosen.get("kind") == "upload":
                if chosen.get("name") in self.uploads:
                    found[use] = (self.uploads[chosen["name"]], "upload")
            elif chosen.get("kind"):
                found[use] = (db.art(chosen["kind"], chosen.get("name", "")), chosen["kind"])
        return found

    def rom(self, spec):
        if spec.get("id") not in self.roms:
            raise InjectError("The injector was restarted. Add the ROM again.")
        return self.roms[spec["id"]]

    def preview(self, spec):
        self.rom(spec)
        title, pictures = spec.get("title") or "", self.pictures(spec)
        icon, banner = build.icon(spec, title, pictures), build.banner(spec, title, pictures)
        return {"icon": _data_url(icon), "banner": _data_url(banner),
                "titleId": build.title_id(self.rom(spec), rom.ascii_name(spec.get("saveName") or ""))}

    # Jobs run one at a time, in order

    def add_job(self, spec, install):
        self.rom(spec)
        key = secrets.token_hex(8)
        self.jobs[key] = {"state": "waiting", "text": "Waiting", "part": None, "ready": False,
                          "spec": spec, "install": bool(install), "host": load_config()["host"]}
        self.queue.put(key)
        return {"job": key}

    def _work(self):
        while True:
            key = self.queue.get()
            job = self.jobs[key]

            def progress(text, part=None):
                job["text"], job["part"] = text, part

            try:
                job["state"] = "running"
                spec = job["spec"]
                name = rom.ascii_name(spec.get("title") or "", rom.ascii_name(spec.get("saveName") or ""))
                out = pathlib.Path(self.folder.name) / key / f"{name}.cia"
                build.build(self.rom(spec), spec, self.pictures(spec), out, progress)
                job["path"], job["size"], job["ready"] = out, out.stat().st_size, True
                if job["install"]:
                    Console(job["host"]).send_and_install(str(out), progress, load_config()["keepCia"])
                job["state"], job["part"] = "done", None
                job["text"] = "Installed on the 3DS" if job["install"] else "Ready"
            except InjectError as error:
                job.update(state="failed", text=str(error), part=None)
            except Exception as error:  # A broken job must not stop the queue
                traceback.print_exc()
                job.update(state="failed", text=f"Unexpected error: {error}", part=None)

    def job(self, key):
        job = self.jobs.get(key)
        if not job:
            raise InjectError("This build no longer exists")
        return {k: job.get(k) for k in ("state", "text", "part", "ready", "size", "install")}


def _data_url(png):
    return "data:image/png;base64," + base64.b64encode(png).decode()


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    app = None

    def log_message(self, *args):
        pass

    def _send(self, data, kind, status=200, extra=()):
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cache-Control", "no-store")
        for name, value in extra:
            self.send_header(name, value)
        self.end_headers()
        self.wfile.write(data)

    def _json(self, value, status=200):
        self._send(json.dumps(value).encode(), "application/json", status)

    def _allowed(self, changes):
        """Only this page may talk to the injector, not other sites open in the browser."""
        port = self.server.server_address[1]
        hosts = {f"127.0.0.1:{port}", f"localhost:{port}"}
        origin = self.headers.get("Origin")
        return (self.headers.get("Host") in hosts
                and (not origin or origin in {f"http://{h}" for h in hosts})
                and (not changes or self.headers.get("X-Requested-With") == "vcinject"))

    def _handle(self, action):
        try:
            action()
        except InjectError as error:
            self._json({"error": str(error)}, 400)
        except (BrokenPipeError, ConnectionResetError):
            self.close_connection = True
        except (ValueError, KeyError, TypeError) as error:
            self._json({"error": f"Invalid request: {error}"}, 400)
        except Exception as error:
            traceback.print_exc()
            self._json({"error": f"Unexpected error: {error}"}, 500)

    def do_GET(self):
        if not self._allowed(False):
            return self._json({"error": "Not allowed"}, 403)
        self._handle(self._get)

    def do_POST(self):
        length = self.headers.get("Content-Length", "")
        if not self._allowed(True) or not length.isdigit() or int(length) > MAX_BODY:
            self.close_connection = True
            return self._json({"error": "Not allowed, or the file is too large"}, 403)
        body = self.rfile.read(int(length))
        self._handle(lambda: self._post(body))

    def _query(self):
        url = urllib.parse.urlsplit(self.path)
        return url.path, {k: v[0] for k, v in urllib.parse.parse_qs(url.query).items()}

    def _get(self):
        path, query = self._query()
        if path == "/":
            return self._send((WEB / "index.html").read_bytes(), "text/html; charset=utf-8")
        if path == "/api/setup":
            return self._json({"options": build.OPTIONS, "saveTypes": build.SAVE_TYPES, "config": load_config()})
        if path == "/api/art":
            return self._send(db.art(query["kind"], query["name"]), "image/png")
        if path == "/api/upload":
            if query.get("name") not in self.app.uploads:
                raise InjectError("This image is gone")
            return self._send(self.app.uploads[query["name"]], "image/png")
        if path == "/api/search":
            return self._json({"names": db.search(query.get("q", "")) if query.get("q", "").strip() else []})
        if path == "/api/options":
            return self._json({"art": db.art_options(query["name"])})
        if path == "/api/job":
            return self._json(self.app.job(query.get("id")))
        if path == "/api/console":
            status = Console(load_config()["host"]).reachable()
            return self._json({"online": bool(status), "access": (status or {}).get("access")})
        if path == "/api/download":
            job = self.app.jobs.get(query.get("id"))
            if not job or not job["ready"]:
                raise InjectError("This .cia is not ready")
            return self._send_file(job["path"])
        self._json({"error": "Not found"}, 404)

    def _send_file(self, path):
        self.send_response(200)
        self.send_header("Content-Type", "application/octet-stream")
        self.send_header("Content-Length", str(path.stat().st_size))
        # ascii_name() already removed quotes and line breaks
        self.send_header("Content-Disposition", f'attachment; filename="{path.name}"')
        self.end_headers()
        with open(path, "rb") as source:
            while chunk := source.read(1 << 20):
                self.wfile.write(chunk)

    def _post(self, body):
        path, query = self._query()
        if path == "/api/rom":
            return self._json(self.app.add_rom(body, pathlib.PurePath(query.get("name", "game.gba")).name))
        if path == "/api/upload":
            key = secrets.token_hex(8)
            self.app.uploads[key] = art.to_png(body)
            return self._json({"kind": "upload", "name": key})
        data = json.loads(body)
        if path == "/api/preview":
            return self._json(self.app.preview(data))
        if path == "/api/build":
            return self._json(self.app.add_job(data["spec"], data.get("install")))
        if path == "/api/remove":
            self.app.roms.pop(data.get("id"), None)
            return self._json({})
        if path == "/api/config":
            if "host" in data and not re.fullmatch(r"[A-Za-z0-9.\-]+(:\d{1,5})?", str(data["host"]).strip()):
                raise InjectError("Type an address such as 3ds.local or 192.168.0.10")
            return self._json(save_config(data))
        self._json({"error": "Not found"}, 404)


def serve(port=8630, ready=lambda url: None):
    Handler.app = App()
    try:
        server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    except OSError:
        server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    server.daemon_threads = True
    url = f"http://127.0.0.1:{server.server_address[1]}/"
    print(f"VC Injector: {url}  (Ctrl+C to close)", flush=True)
    ready(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        Handler.app.folder.cleanup()
