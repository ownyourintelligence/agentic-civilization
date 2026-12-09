# Contributing

This is a developing program and proposition registry. Contributions may address a specific statement, a proposed experiment, the essay, or the tools used to maintain the material. Agreement with the entire framework is not required.

## Discuss a question

Open an issue with the question and enough context for others to understand it. When relevant, identify the proposition and its statement version. Useful contributions include qualifications, objections, counterexamples, supporting evidence, alternative wording and practical experience. Explain the scope and limitations of empirical evidence.

Keep distinctions clear between values, descriptions of the world, working premises, hypotheses and proposed implementations. A widely shared commitment does not establish a causal claim, and disagreement with one statement does not settle a person's position on others.

## Propose a change

1. Explain the problem and the intended improvement in the pull request.
2. Edit the source records or essay as appropriate. See [registry/README.md](registry/README.md) for registry fields and revision rules.
3. Preserve existing proposition identifiers. Increment the statement version when its wording or meaning changes, and allocate a new identifier for a new statement.
4. Regenerate the registry views and run validation:

   ```sh
   python3 scripts/generate.py
   python3 scripts/validate.py
   python3 scripts/generate.py --check
   ```

5. Identify any effects on the three/seven/twelve overview and the essay. The essay is a source snapshot, so changes to the registry do not automatically update its Appendix C.

For an updated Google Doc export, preserve the full wording, tables, links, acknowledgment and figures, and refresh `provenance.json`. Do not commit temporary download URLs or private participant records.

## Participant positions

The shared registry describes propositions. Individual stance profiles are separate, contextual and controlled by their participants. A contribution, repository interaction, project membership or acceptance of a summary must not be treated as assent to other statements or consent to an action.

## Stewardship

Propose governance and licensing arrangements through discussion as the program develops. License terms are still to be selected by the author and maintainers; do not assume that a particular content or software license already applies.
