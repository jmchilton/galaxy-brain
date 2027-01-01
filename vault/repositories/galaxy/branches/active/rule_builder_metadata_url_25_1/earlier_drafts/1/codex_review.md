Run via gpt-6.2-sol at high effort.

# Codex review

Codex made one finding about `3df7aa2333e`. Nothing was changed for it.

Its command sandbox doesn't start on this machine, so it got the diff and the files as input. It ran nothing.

Not acted on:

- **"Apply" with nothing chosen throws an error.** True, for every source of rows, and older than this branch. `rule_builder_empty_identifiers_25_1` catches errors thrown by rules (`87d472a0f66`), so it stays there.

<details><summary>Full review</summary>

```json
{
  "coverage": {
    "files_reviewed": [
      "client/src/components/RuleCollectionBuilder.vue",
      "client/src/components/RuleCollectionBuilderMetadata.test.js",
      "client/src/components/RuleBuilder/rule-definitions.js",
      "client/src/components/RuleBuilder/RuleComponent.vue",
      "client/src/components/RuleBuilder/RuleTargetComponent.vue",
      "client/src/components/RuleBuilder/RuleDisplay.vue",
      "client/src/components/Upload/RulesInput.vue",
      "client/src/components/Collections/wizard/useFileSetSources.ts",
      "client/src/components/Collections/BuildFileSetWizard.vue"
    ],
    "notes": ""
  },
  "findings": [
    {
      "severity": "P2",
      "category": "correctness",
      "file": "client/src/components/RuleCollectionBuilder.vue",
      "line": 1098,
      "title": "Applying the single-option URL rule without selecting it throws",
      "detail": "The metadata rule initializes its selection to null, and the editor enables Apply immediately. The single URL option leaves the model at null until the user selects it. Apply saves that null, and the rule evaluator calls indexOf on it. This pre-existing failure remains reachable in the updated remote-files menu. The new test explicitly selects URL before applying.",
      "failure_scenario": "Open the rule builder with a remote file whose URI is gxfiles://test/a.txt. Open Add Column from Metadata and click Apply without first selecting URL. The rule evaluator throws a TypeError and the URL column is not added.",
      "confidence": "certain"
    }
  ]
}
```

</details>
