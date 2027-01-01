# Original scope

Branch [`rule_builder_metadata_url_25_1_alt_original_scope`](https://github.com/jmchilton/galaxy/tree/rule_builder_metadata_url_25_1_alt_original_scope) at `3df7aa2333e`, hardened once.

Only the metadata menu is corrected: for remote files it has one entry, "URL", which works. The main branch has one more commit, which also offers the column definitions ("URL", "Genome", "Type" and five more) for remote files. Without it, a removed "URL" column can be added again, but not its definition, and the import stays disabled.
