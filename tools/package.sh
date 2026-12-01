#!/usr/bin/env bash
# Makes the release files in dist/. Run emulator/build.sh first.
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")/.."
rm -rf dist && mkdir -p dist/vc-injector/licenses
cp -r injector/vcinject injector/vc-injector injector/runtime dist/vc-injector/
cp injector/README.md dist/vc-injector/
find dist -name __pycache__ -prune -exec rm -r {} +
cp LICENSE THIRD_PARTY.md docs/licenses/* dist/vc-injector/licenses/
python3 - <<'PY'
import os, pathlib, zipfile
root = pathlib.Path("dist")
with zipfile.ZipFile(root / "vc-injector-linux-x86_64.zip", "w", zipfile.ZIP_DEFLATED) as z:
    for path in sorted((root / "vc-injector").rglob("*")):
        if path.is_file():
            info = zipfile.ZipInfo(str(path.relative_to(root)), (2026, 1, 1, 0, 0, 0))
            info.external_attr = (0o755 if os.access(path, os.X_OK) else 0o644) << 16
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, path.read_bytes())
PY
rm -r dist/vc-injector
echo "| File | Size | SHA-256 |"; echo "| --- | --- | --- |"
for f in dist/*; do printf '| `%s` | %s bytes | `%s` |\n' "$(basename "$f")" "$(stat -c %s "$f")" "$(sha256sum "$f" | cut -d' ' -f1)"; done
