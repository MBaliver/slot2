"""Client for 3dsDL, the Wi-Fi file server and installer running on the 3DS."""
import http.client
import json
import os
import posixpath
import time
import urllib.parse
import zlib

from .common import InjectError

HEADERS = {"X-Requested-With": "3dsDL"}


class Console:
    def __init__(self, host):
        host = host.strip().removeprefix("http://").strip("/")
        self.host, _, port = host.partition(":")
        if not self.host:
            raise InjectError("Type the 3DS address first")
        self.port = int(port) if port.isdigit() else 80

    def _request(self, method, path, body=None, headers=None, timeout=15):
        connection = http.client.HTTPConnection(self.host, self.port, timeout=timeout)
        try:
            connection.request(method, path, body=body, headers={**HEADERS, **(headers or {})})
            response = connection.getresponse()
            return response.status, response.read()
        finally:
            connection.close()

    def _form(self, route, /, timeout=60, **fields):
        status, data = self._request("POST", route, urllib.parse.urlencode(fields).encode(),
                                     {"Content-Type": "application/x-www-form-urlencoded"}, timeout)
        if status >= 400:
            raise InjectError(f"3dsDL refused the request ({status}): {data[:200].decode('utf-8', 'replace')}")
        return json.loads(data or b"{}")

    def status(self, timeout=5):
        code, data = self._request("GET", "/api/status", timeout=timeout)
        if code != 200:
            raise InjectError("Something other than 3dsDL answered at this address")
        return json.loads(data)

    def reachable(self):
        try:
            return self.status(timeout=3)
        except (OSError, ValueError, http.client.HTTPException, InjectError):
            return None

    def authorize(self, progress):
        progress("Looking for the 3DS")
        try:
            status = self.status()
        except (OSError, http.client.HTTPException, ValueError):
            raise InjectError(f"3dsDL was not found at {self.host}. Open it on the 3DS and check the address.")
        if status.get("access") != "allowed":
            # Any listing makes the console ask
            self._request("GET", "/api/list?path=%2F")
            progress("Choose Allow on the 3DS")
        deadline = time.monotonic() + 120
        while time.monotonic() < deadline:
            access = self.status().get("access")
            if access == "allowed":
                return
            if access == "denied":
                raise InjectError("Access was denied on the 3DS. Open 3dsDL again to be asked once more.")
            time.sleep(1.5)
        raise InjectError("Nobody chose Allow on the 3DS")

    def upload(self, local, remote, progress):
        total = os.path.getsize(local)
        crc = 0
        folder = ""
        for part in posixpath.dirname(remote).strip("/").split("/"):
            folder += "/" + part
            try:
                self._form("/api/folder", path=folder)
            except InjectError:
                pass  # Already there
        connection = http.client.HTTPConnection(self.host, self.port, timeout=120)
        try:
            connection.putrequest("PUT", f"/api/file?path={urllib.parse.quote(remote, safe='')}&replace=1")
            for name, value in HEADERS.items():
                connection.putheader(name, value)
            connection.putheader("Content-Length", str(total))
            connection.endheaders()
            sent = 0
            with open(local, "rb") as source:
                while chunk := source.read(64 * 1024):
                    connection.send(chunk)
                    crc = zlib.crc32(chunk, crc)
                    sent += len(chunk)
                    progress("Sending to the 3DS", sent / total)
            response = connection.getresponse()
            body = response.read()
            if response.status >= 400:
                raise InjectError(f"3dsDL could not save the file ({response.status}): "
                                  f"{body[:200].decode('utf-8', 'replace')}")
        finally:
            connection.close()
        progress("Checking the copy")
        hashes = self._form("/api/hash", path=posixpath.dirname(remote), names=posixpath.basename(remote))["hashes"]
        if list(hashes.values())[0] != f"{crc:08x}":
            raise InjectError("The file arrived damaged on the 3DS. Try again.")

    def install(self, remote, progress):
        before = self.status().get("resultSeq")
        answer = self._form("/api/install", paths=remote)
        if not answer.get("count"):
            raise InjectError("3dsDL did not accept the file for installation")
        progress("Installing on the 3DS")
        deadline = time.monotonic() + 600
        while time.monotonic() < deadline:
            time.sleep(2)
            try:
                status = self.status()
            except (OSError, http.client.HTTPException, ValueError):
                continue  # 3dsDL does not answer while it is busy
            if status.get("state") != "installing" and status.get("resultSeq") != before:
                if not status.get("resultOk"):
                    raise InjectError(f"The 3DS could not install it: {status.get('result') or 'unknown error'}")
                return
        raise InjectError("The 3DS did not confirm the installation. Check its screen.")

    def send_and_install(self, cia, progress, keep=False):
        try:
            self.authorize(progress)
            # A folder of its own, so that cleaning up never removes the user's files
            remote = "/cias/vc-injector/" + os.path.basename(cia)
            self.upload(cia, remote, progress)
            self.install(remote, progress)
            if not keep:
                progress("Cleaning up")
                try:
                    self._form("/api/delete", path=remote)
                except (OSError, http.client.HTTPException, InjectError):
                    pass  # Installed all the same
        except (OSError, http.client.HTTPException) as error:
            raise InjectError(f"The connection with the 3DS was lost ({error})")
