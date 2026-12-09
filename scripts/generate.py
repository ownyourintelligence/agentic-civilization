#!/usr/bin/env python3
"""Regenerate the registry's CSV, Markdown appendix and shared overview fields."""

import argparse
import csv
import io
import json
from pathlib import Path
import re
import sys
import tempfile


DEFAULT_REGISTRY = Path(__file__).resolve().parents[1] / "registry"
CSV_FIELDS = [
    "id", "version", "title", "text", "kind", "roles", "primaryTheme",
    "themes", "topics", "scope", "evidenceStatus", "attribution",
]
ALLOWED_ROLES = {
    "commitment", "working_premise", "hypothesis", "conceptual_framework",
    "core", "safeguard", "service_obligation",
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def require_text(value, location):
    require(isinstance(value, str) and bool(value.strip()),
            f"{location} must be a nonempty string.")


def require_string_list(value, location):
    require(isinstance(value, list), f"{location} must be a list.")
    for item in value:
        require_text(item, location)
    require(len(value) == len(set(value)), f"{location} contains duplicates.")


def load_sources(directory):
    with (directory / "statements.json").open(encoding="utf-8") as handle:
        registry = json.load(handle)
    with (directory / "overview.json").open(encoding="utf-8") as handle:
        overview = json.load(handle)
    return registry, overview


def validate_sources(registry, overview):
    """Check types and references required by every generated view."""
    require(isinstance(registry, dict), "statements.json must contain an object.")
    for field in ("title", "registryVersion", "publicationStatus"):
        require_text(registry.get(field), field)
    require(registry["publicationStatus"] in {"draft", "released"},
            "publicationStatus must be draft or released.")
    statements = registry.get("statements")
    themes = registry.get("themes")
    require(isinstance(statements, list) and bool(statements),
            "statements must be a nonempty list.")
    require(isinstance(themes, list) and bool(themes),
            "themes must be a nonempty list.")
    require(type(registry.get("statementCount")) is int,
            "statementCount must be an integer.")
    require(registry["statementCount"] == len(statements),
            "statementCount does not match the number of records.")

    theme_ids = set()
    for theme in themes:
        require(isinstance(theme, dict), "Each theme must be an object.")
        for field in ("id", "label", "guidingCommitment", "explanation"):
            require_text(theme.get(field), f"theme.{field}")
        require(theme["id"] not in theme_ids,
                f"Duplicate theme ID {theme['id']}.")
        theme_ids.add(theme["id"])
        require_string_list(theme.get("statementIds"),
                            f"{theme['id']}.statementIds")

    by_id = {}
    for statement in statements:
        require(isinstance(statement, dict), "Each statement must be an object.")
        identifier = statement.get("id")
        require_text(identifier, "statement.id")
        require(re.fullmatch(r"AC-[0-9]{3,}", identifier) is not None,
                f"Invalid statement ID {identifier}.")
        require(identifier not in by_id, f"Duplicate statement ID {identifier}.")
        by_id[identifier] = statement
        require(type(statement.get("version")) is int and statement["version"] >= 1,
                f"{identifier}.version must be a positive integer.")
        for field in ("title", "text", "kind", "primaryTheme", "evidenceStatus"):
            require_text(statement.get(field), f"{identifier}.{field}")
        for field in ("roles", "themes", "topics", "scope"):
            require_string_list(statement.get(field), f"{identifier}.{field}")
        require(statement["kind"] in {"normative", "descriptive", "conceptual"},
                f"{identifier} has an unrecognized kind.")
        roles = set(statement["roles"])
        require(roles <= ALLOWED_ROLES, f"{identifier} has an unrecognized role.")
        primary_roles = roles & {
            "commitment", "safeguard", "working_premise", "hypothesis", "conceptual_framework"
        }
        require(bool(primary_roles),
                f"{identifier} must identify a statement role.")
        expected_roles = {
            "normative": {"commitment", "safeguard"},
            "descriptive": {"working_premise", "hypothesis"},
            "conceptual": {"conceptual_framework"},
        }
        require(primary_roles <= expected_roles[statement["kind"]],
                f"{identifier} has a role inconsistent with its kind.")
        require("core" not in roles or "commitment" in roles,
                f"{identifier} marks a non-commitment as foundational.")
        require("service_obligation" not in roles or statement["kind"] == "normative",
                f"{identifier} assigns a normative duty to another kind.")
        require(statement["primaryTheme"] in theme_ids,
                f"{identifier} has an unknown primary theme.")
        require(statement["primaryTheme"] in statement["themes"],
                f"{identifier}.themes must include its primary theme.")
        require(set(statement["themes"]) <= theme_ids,
                f"{identifier} refers to an unknown secondary theme.")
        if "attribution" in statement:
            require_text(statement["attribution"], f"{identifier}.attribution")

    listed_ids = []
    for theme in themes:
        for identifier in theme["statementIds"]:
            require(identifier in by_id,
                    f"{theme['id']} refers to missing statement {identifier}.")
            require(by_id[identifier]["primaryTheme"] == theme["id"],
                    f"{identifier} is listed under the wrong primary theme.")
            listed_ids.append(identifier)
    require(len(listed_ids) == len(set(listed_ids)),
            "A statement appears more than once in the primary reading order.")
    require(set(listed_ids) == set(by_id),
            "Every statement must appear in its primary theme's reading order.")

    require(isinstance(overview, dict), "overview.json must contain an object.")
    for field in ("title", "interpretation"):
        require_text(overview.get(field), f"overview.{field}")
    require_string_list(overview.get("principles"), "overview.principles")
    groups = overview.get("charterGroups")
    require(isinstance(groups, list), "overview.charterGroups must be a list.")
    commitment_numbers = []
    for group in groups:
        require(isinstance(group, dict), "Each charter group must be an object.")
        require_text(group.get("heading"), "charter group heading")
        require(isinstance(group.get("commitments"), list),
                "Each charter group must contain a commitments list.")
        for commitment in group["commitments"]:
            require(isinstance(commitment, dict), "Each commitment must be an object.")
            number = commitment.get("number")
            require(type(number) is int and number >= 1,
                    "Charter commitment numbers must be positive integers.")
            commitment_numbers.append(number)
            for field in ("label", "statement"):
                require_text(commitment.get(field), f"charter commitment {number}.{field}")
    require(len(commitment_numbers) == len(set(commitment_numbers)),
            "Charter commitment numbers must be unique.")


def render_csv(registry):
    output = io.StringIO(newline="")
    writer = csv.DictWriter(output, fieldnames=CSV_FIELDS, lineterminator="\n")
    writer.writeheader()
    for statement in registry["statements"]:
        row = {}
        for field in CSV_FIELDS:
            value = statement.get(field, "")
            row[field] = json.dumps(value, ensure_ascii=False) if isinstance(value, list) else value
        writer.writerow(row)
    return output.getvalue()


def render_appendix(registry):
    statements = {statement["id"]: statement for statement in registry["statements"]}
    foundational = [
        statement for statement in registry["statements"]
        if "core" in statement["roles"]
    ]
    paragraphs = [
        "# Appendix C. Proposition registry",
        f"Collection `{registry['registryVersion']}` contains {len(statements)} statements.",
        "Each identifier stays attached to its statement as themes and reading orders change. "
        "Commitments express values. Safeguards specify duties of services acting for people. "
        "Working premises and hypotheses are descriptive claims "
        "open to examination. The conceptual framework organizes the dimensions of agency.",
        "Participants can adopt, qualify, explore, disagree with or leave unanswered any statement. "
        "Each recorded response refers to its exact statement version and the participant's context. "
        "Assent is recorded only when the participant expressly gives it.",
    ]
    if foundational:
        paragraphs.extend([
            "## Proposed foundational core",
            "The following commitments form a proposed foundation for "
            "peaceful coexistence and meaningful agency. The seven guiding commitments "
            "organize the full registry into broad themes; the foundational core identifies "
            "particular propositions within those themes.",
            "| Identifier | Commitment |\n| --- | --- |\n" + "\n".join(
                f"| [{statement['id']}](#{statement['id'].lower()}) | {statement['title']} |"
                for statement in foundational
            ),
            "These foundations are offered for independent consideration, qualification and "
            "revision. Their designation expresses the role proposed for them; it does not "
            "require a universal declaration of assent or agreement with the whole program. "
            "Freedom to disagree does not remove accountability for harm or legitimate commitments.",
            "The `core` role identifies these foundational commitments. "
            "Each entry below makes that designation explicit alongside its other metadata. "
            "The [essay](../essay.md#a-proposed-foundational-core) explains the selection in Section 5.",
        ])
    role_labels = {
        "commitment": "Commitment", "working_premise": "Working premise",
        "hypothesis": "Hypothesis", "conceptual_framework": "Conceptual framework",
        "core": "Foundational core", "safeguard": "Safeguard",
        "service_obligation": "Service obligation",
    }
    for theme in registry["themes"]:
        paragraphs.append(f"## {theme['label']}")
        paragraphs.append(theme["guidingCommitment"])
        for identifier in theme["statementIds"]:
            statement = statements[identifier]
            paragraphs.extend([
                f"### {identifier}",
                f"**{statement['title']}**",
                statement["text"],
                "*" + ". ".join(role_labels[role] for role in statement["roles"])
                + f". Version {statement['version']}.*",
                "Topics — " + ", ".join(statement["topics"])
                + ". Scope — " + ", ".join(statement["scope"]) + ".",
            ])
            if statement.get("attribution"):
                paragraphs.append(statement["attribution"])
    return "\n\n".join(paragraphs) + "\n"


def render_outputs(registry, overview):
    updated_overview = dict(overview)
    for field in ("registryVersion", "publicationStatus", "themes"):
        updated_overview[field] = registry[field]
    return {
        "statements.csv": render_csv(registry),
        "appendix.md": render_appendix(registry),
        "overview.json": json.dumps(updated_overview, ensure_ascii=False, indent=2) + "\n",
    }


def stale_outputs(directory, outputs):
    stale = []
    for name, expected in outputs.items():
        path = directory / name
        if not path.exists() or path.read_bytes() != expected.encode("utf-8"):
            stale.append(name)
    return stale


def write_outputs(directory, outputs):
    # Render and stage every file before replacing any published generated view.
    with tempfile.TemporaryDirectory(prefix=".registry-generated-", dir=directory) as temporary:
        staging = Path(temporary)
        for name, text in outputs.items():
            (staging / name).write_bytes(text.encode("utf-8"))
        for name in outputs:
            (staging / name).replace(directory / name)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--registry-dir", type=Path, default=DEFAULT_REGISTRY)
    parser.add_argument("--check", action="store_true", help="Check generated views without writing files.")
    args = parser.parse_args()
    try:
        registry, overview = load_sources(args.registry_dir)
        validate_sources(registry, overview)
        outputs = render_outputs(registry, overview)
        stale = stale_outputs(args.registry_dir, outputs)
        if args.check:
            require(not stale, "Generated files need updating: " + ", ".join(stale))
            print("Generated registry files are current.")
        else:
            write_outputs(args.registry_dir, outputs)
            print("Generated " + ", ".join(outputs) + ".")
    except (OSError, ValueError, TypeError) as error:
        print(f"Registry generation failed: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
