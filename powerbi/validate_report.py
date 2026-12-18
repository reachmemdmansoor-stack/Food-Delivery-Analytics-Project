"""Validate PBIR files against their public Microsoft JSON schemas."""
import json
from functools import lru_cache
from pathlib import Path
from urllib.request import urlopen

from jsonschema import Draft7Validator
from referencing import Registry, Resource
from referencing.jsonschema import DRAFT7

ROOT = Path(__file__).resolve().parent / "Food Delivery.Report"


@lru_cache(maxsize=None)
def retrieve(uri):
    with urlopen(uri, timeout=30) as response:
        return Resource.from_contents(json.load(response), default_specification=DRAFT7)


def main():
    registry = Registry(retrieve=retrieve)
    failures = []
    count = 0
    for path in [ROOT / "definition.pbir", *sorted((ROOT / "definition").rglob("*.json"))]:
        data = json.loads(path.read_text(encoding="utf-8"))
        schema = retrieve(data["$schema"]).contents
        errors = list(Draft7Validator(schema, registry=registry).iter_errors(data))
        count += 1
        if errors:
            failures.extend((str(path.relative_to(ROOT)), list(e.path), e.message[:240]) for e in errors)
    print(f"Validated {count} files. Errors: {len(failures)}")
    for error in failures[:20]:
        print(error)
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
