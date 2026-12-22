# Why the rules are what they are

Read when someone asks for the reasoning, or before loosening a rule. Sources were read on 22 December 2026.

| Rule | Basis | Strength |
| --- | --- | --- |
| Ask for the outcome and list the access needed | [Vanja's test](https://vanja.io/ambitious-with-claude/): on a script with planted crashes, a goal prompt survived 7 of 7 inputs and a "fix this crash" prompt left 2 failing. It cost more and gave larger diffs | One small test by one author |
| Do not grade your own work | [Rieseberg's essay](https://felixrieseberg.com/how-to-be-more-ambitious-a-tutorial-for-humans-with-models/), and research cited by Vanja in which self-review lowered GPT-3.5's score on CommonSenseQA while unit tests helped | The research is on older models |
| Close as unproven when no judge can run | Same test, tools removed: the outside-judge prompt failed all three runs, one of them with invented output | Three runs |
| Practices, not personas | Rieseberg's advice, and an EMNLP 2024 study cited by Vanja: 162 roles, 2,410 questions, no improvement | Reasonable, though a 2026 preprint disputes related work |
| Nouns into verbs | Rieseberg's suggestion. Vanja looked for research on it and found none | Untested. Drop it when it adds nothing |

The research papers were read through Vanja's summary and not opened directly.

## Where the prompts came from

This skill was built from two prompts. The four-question one is Rieseberg's and appears in his essay. The "three levels" one follows his framework but is not in the essay, and its author was not found. Neither is reproduced here because the essay states no licence.
