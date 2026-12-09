# Agentic Civilization

**A vision of human agency in shaping the AI-mediated future.**

This repository holds the essay *Toward an Agentic Civilization* and its proposition registry: a developing program for sustained cooperation, peace, prosperity and human flourishing across enduring differences.

The program begins with three central principles:

1. Honor every person's dignity.
2. Expand meaningful human agency.
3. Discover and sustain cooperation across differences.

Seven guiding commitments organize the conversation. A charter of twelve commitments offers a fuller public expression, and 53 detailed propositions can be examined independently. People may adopt, qualify, explore, disagree with or leave statements unanswered. Agreement with a summary does not imply agreement with every associated proposition or consent to a particular undertaking.

## Read and explore

| Material | Location |
| --- | --- |
| Complete essay, including its figures and appendices | [essay.md](essay.md) |
| Readable proposition registry | [registry/appendix.md](registry/appendix.md) |
| Registry data and metadata | [registry/statements.json](registry/statements.json) |
| Tabular registry | [registry/statements.csv](registry/statements.csv) |
| Three principles, seven themes and twelve commitments | [registry/overview.json](registry/overview.json) |
| Registry structure and maintenance guidance | [registry/README.md](registry/README.md) |
| Source document, export revision and figure provenance | [provenance.json](provenance.json) |

The essay was exported from the current [Google Doc](https://docs.google.com/document/d/1BCE371LURBy-2Spa7hVspbTcO-DUn4E433MK4DOMyX4). All eight figures are stored locally under `assets/figures/` so the Markdown remains portable. This is a recorded snapshot; edits to the Google Doc and this repository are not automatically synchronized.

## Maintain the registry

The registry is an initial discussion draft. `registry/statements.json` is the source for its detailed records. Neutral identifiers stay attached to statements as their topics and presentation change. Wording changes require a new statement version. Participant responses belong to the exact wording and version considered and remain separate from the shared registry.

After editing the source records, regenerate and validate the views using Python 3:

```sh
python3 scripts/generate.py
python3 scripts/validate.py
python3 scripts/generate.py --check
```

These commands use the Python standard library. They update registry views; they do not rewrite the essay. When publishing a revised essay, reconcile its Appendix C with the registry and record the new source revision.

## Contribute

Use issues to discuss questions, objections, evidence and alternative formulations. Use pull requests for concrete proposed changes. See [CONTRIBUTING.md](CONTRIBUTING.md). Proposals can engage one part of the program without endorsing the whole framework.

The essay is authored by Travis E. Oliphant with the assistance and contributions acknowledged in its text. Feedback and interest in the program may be expressed by raising issues in this repository or also sent to [teoliphant@gmail.com](mailto:teoliphant@gmail.com).

## Licensing

- **Project material.** The essay, figures, charter, proposition registry (including its data and generated views), and other documentation are licensed under [Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/).
- **Code.** All code in this repository, including the registry generation and validation scripts, is licensed under the [MIT License](https://opensource.org/license/mit).
