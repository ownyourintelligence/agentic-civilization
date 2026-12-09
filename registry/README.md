# Agentic Civilization registry

Draft 1 contains 53 propositions with stable identifiers, organized under seven themes. Readers can adopt, qualify, explore, disagree with or leave unanswered each statement.

## Source and generated views

| File | Purpose |
|---|---|
| [statements.json](statements.json) | Authoritative statement text, versions, metadata and seven-theme reading order |
| [overview.json](overview.json) | The three principles and twelve editorial commitments, together with the seven-theme view |
| [statements.csv](statements.csv) | Generated table of the statement records |
| [appendix.md](appendix.md) | Generated, readable list of all propositions |
| [schema.json](schema.json) | JSON Schema for the statement registry |

The three principles, seven themes and twelve commitments provide different ways to understand the program. Their connections are editorial. A participant's agreement is recorded only when expressly given, with their context and qualifications.

The root [essay](../essay.md) is the imported Google Doc snapshot. Its source and export details are recorded in [provenance.json](../provenance.json). The standalone appendix is generated from the registry. Changes can be incorporated into the essay through a subsequent editorial revision.

## Making an update

Edit statement records and theme descriptions in `statements.json`. Edit the three principles or twelve commitments in `overview.json`. Then run these commands from the repository root.

```sh
python3 scripts/generate.py
python3 scripts/validate.py
```

Generation updates `statements.csv`, `appendix.md`, and the shared version, status and theme fields in `overview.json`. All generated content is rendered before files are replaced. Running generation again is safe. A check without file changes is also available.

```sh
python3 scripts/generate.py --check
```

Both commands use the Python standard library. The validator checks record counts, identifier uniqueness, field types, statement roles, thematic references, complete primary-theme coverage and generated-file consistency. Full JSON Schema checking is available with `python3 scripts/validate.py --schema` when the optional `jsonschema` package is installed.

## Identifiers and versions

An AC identifier stays with its statement as topics and display order change. Allocate a new identifier for a new statement. Retain the existing identifier when revising the same proposition, and increase its integer `version` when its wording, incorporated definitions or meaningful qualifications change.

`registryVersion` identifies the collection snapshot. A released snapshot records the statement versions its readers considered. Preserve that history through repository commits and identifiable releases. Editorial tags and labels can be improved separately, with changes to meaning reflected in the statement version.

The registry contains 31 normative statements, 21 descriptive statements and one conceptual statement. Of the normative statements, 29 are commitments. The `core` role marks the seven commitments proposed as foundations for peaceful coexistence and meaningful agency. AC-048 and AC-049 carry the `safeguard` and `service_obligation` roles because they specify duties of services acting for people. The `not_assessed` evidence status describes this registry's assessment work. Sources, reasoning, objections and counterexamples can be proposed with the relevant statement ID, version and context.

## Participation and stewardship

Keep participant responses separate from the public statement records. Each response refers to an exact statement version and records the position, context and qualifications its author chooses to share. Agreement with a summary, participation in a project or use of a service supplies no automatic assent to other statements.

AC-048 and AC-049 identify obligations of services acting for people. These protections apply to the people served regardless of their position on the broader program. AC-015 acknowledges the developmental-assistance contribution from Tim Forstrom and ALICE.

Open licensing is planned for the shared registry. The author and maintainers will select and record its license terms.
