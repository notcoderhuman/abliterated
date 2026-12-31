"""Create two clean private tarballs and retain one only after verifying the contents."""
from pathlib import Path
from tempfile import TemporaryDirectory
import hashlib
import json
import shutil
import subprocess
import tarfile

def main():
    package = Path("packages/forge")
    meta = json.loads((package / "package.json").read_bytes())
    root = json.loads(Path("package.json").read_bytes())
    if meta["version"] != root["version"] or meta["name"] != root["name"]:
        raise ValueError("Inconsistent package identity")
    if meta.get("dependencies") or meta.get("scripts") or meta["license"] != "MIT":
        raise ValueError("Review dependencies, install hooks and licensing")
    expected = {"package.json", "README.md", "LICENSE", "cli.mjs"}
    expected.update("dist/data/hardware/" + name + ".json" for name in ("runtime-matrix", "allocation-fixtures"))
    expected.update("dist/" + stem + ext for stem in ("src/engine/index", "src/engine/profile", "packages/forge/library") for ext in (".js", ".d.ts"))
    npm = shutil.which("npm.cmd") or shutil.which("npm")
    subprocess.run([npm, "run", "build:sdk"], check=True)
    with TemporaryDirectory() as tmp:
        stage = Path(tmp) / "candidate"
        for name in expected:
            dest = stage / name
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes((package / name).read_bytes().replace(b"\r\n", b"\n"))
        def pack():
            result = subprocess.check_output([npm, "pack", "--ignore-scripts", "--offline", "--json"], cwd=stage)
            path = stage / json.loads(result)[0]["filename"]
            with tarfile.open(path) as archive:
                members = archive.getmembers()
                if len(members) != len(expected) or any(not f.isfile() for f in members) or {f.name for f in members} != {"package/" + n for n in expected}:
                    raise ValueError("Unexpected package contents")
            return path.name, path.read_bytes()
        name, blob = pack()
        if pack() != (name, blob):
            raise ValueError("Unstable archive")
    out = Path(".cache/release")
    out.mkdir(parents=True, exist_ok=True)
    (out / name).write_bytes(blob)
    checksum = hashlib.sha256(blob).hexdigest() + "  " + name
    (out / "SHA256SUMS").write_text(checksum + "\n", encoding="ascii")
    print(checksum)

if __name__ == "__main__":
    main()
