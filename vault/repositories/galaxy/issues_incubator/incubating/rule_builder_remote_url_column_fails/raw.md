# "URL" in the metadata menu fails for remote files

Seen while the [branch for empty identifiers](../../../branches/active/rule_builder_empty_identifiers_25_1/index.md) was reviewed, and left out of it. It isn't in the Galaxy field guides' list of findings. Evidence: ["Seen on the way" in the second rescope review](../../../branches/active/rule_builder_empty_identifiers_25_1/subagents/rescope_review_2.md).

- For rows that are remote files, **Add Column from Metadata** offers "URL" and "URL (deferred)" (`RuleCollectionBuilder.vue`), but the rule only knows `uri` (`rule-definitions.js`).
- "URL" was run there and always failed with "Unknown metadata type [url]". "URL (deferred)" was only read.
