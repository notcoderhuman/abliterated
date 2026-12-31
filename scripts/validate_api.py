"""Check the static API against the source ledgers and public JSON Schemas."""
import hashlib
import json
import subprocess
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path("out/api/v1")


def read(path):
    return json.loads(path.read_bytes())


def main():
    manifest = read(ROOT / "index.json")
    schemas = {}
    for name, path in manifest["schemas"].items():
        schema = read(ROOT / path)
        Draft202012Validator.check_schema(schema)
        schemas[name] = Draft202012Validator(schema).validate
    revision = manifest["revision"]
    assert hashlib.sha256((ROOT / "snapshot.gz").read_bytes()).hexdigest() == revision
    for path in manifest["endpoints"]:
        assert (ROOT / path).is_file()
    index = read(ROOT / "models.json")
    models = {m["id"]: m for m in read(Path("data/models/catalogue.json"))}
    variants = {v["id"]: v for v in read(Path("data/quantizations/variants.json"))}
    for item in index:
        detail = read(ROOT / item["model"])
        inventory = read(ROOT / item["inventory"])
        assert inventory["revision"] == detail["revision"] == revision
        model = models.pop(item["id"])
        assert detail["checkpoint"] == model
        schemas["checkpoint"](model)
        schemas["evidence"](model["abliteration"])
        grouped = {}
        for row in detail["distributions"]:
            schemas["distribution"](row)
            for key in row["variantIds"]:
                assert key not in grouped
                grouped[key] = row["repository"], row["revision"]
        for v in inventory["variants"]:
            assert v == variants.pop(v["id"]) and v["checkpoint_id"] == model["id"]
            assert grouped.pop(v["id"]) == (v["repository"], v["revision"])
            schemas["variant"](v)
        assert not grouped
    assert not models and not variants
    for device in read(ROOT / "hardware.json"):
        schemas["hardware"](device)
    for runtime in read(ROOT / "runtimes.json")["runtimes"]:
        schemas["runtime"](runtime)
    for row in read(ROOT / "compatibility/records.json"):
        schemas["compatibility"](row)
    schemas["profile"](read(Path("data/benchmarks/loq.input.json"))["profile"])
    example = json.loads(subprocess.check_output([
        "node", "scripts/compatibility.mjs", "estimate", "data/benchmarks/loq.input.json"
    ]))
    schemas["compatibility"](example)
    schemas["assessment"](example["estimate"])
    schemas["statistics"](read(ROOT / "statistics.json"))
    print(f"Validated all {len(index)} checkpoint partitions and {len(schemas)} schemas")


if __name__ == "__main__":
    main()
