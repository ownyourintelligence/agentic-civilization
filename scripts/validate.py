#!/usr/bin/env python3
"""Validate registry integrity and the consistency of generated views."""

import argparse
from collections import Counter
import json
from pathlib import Path
import sys

from generate import (
    DEFAULT_REGISTRY, load_sources, render_outputs, require, stale_outputs,
    validate_sources,
)


def check_json_schema(directory, registry):
    try:
        import jsonschema
    except ImportError as error:
        raise ValueError("Optional JSON Schema checking requires the jsonschema package.") from error
    with (directory / "schema.json").open(encoding="utf-8") as handle:
        schema = json.load(handle)
    try:
        validator = jsonschema.validators.validator_for(schema)
        validator.check_schema(schema)
        validator(schema).validate(registry)
    except jsonschema.exceptions.SchemaError as error:
        raise ValueError(f"Invalid registry schema: {error.message}") from error
    except jsonschema.exceptions.ValidationError as error:
        location = ".".join(str(part) for part in error.absolute_path) or "registry"
        raise ValueError(f"JSON Schema check at {location}: {error.message}") from error


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--registry-dir", type=Path, default=DEFAULT_REGISTRY)
    parser.add_argument("--schema", action="store_true", help="Also use the optional jsonschema package.")
    args = parser.parse_args()
    try:
        registry, overview = load_sources(args.registry_dir)
        validate_sources(registry, overview)
        stale = stale_outputs(args.registry_dir, render_outputs(registry, overview))
        require(not stale, "Generated files need updating: " + ", ".join(stale))
        if args.schema:
            check_json_schema(args.registry_dir, registry)
        counts = Counter(statement["kind"] for statement in registry["statements"])
        print(f"Validated {len(registry['statements'])} statements in {len(registry['themes'])} themes.")
        print("Kinds: " + ", ".join(f"{name} {count}" for name, count in sorted(counts.items())) + ".")
        print("Identifiers, versions, roles, references and generated views are consistent.")
    except (OSError, ValueError, TypeError) as error:
        print(f"Registry validation failed: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
