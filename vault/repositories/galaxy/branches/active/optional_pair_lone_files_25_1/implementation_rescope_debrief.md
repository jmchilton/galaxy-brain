# First expansion

The [first scope evaluation](earlier_drafts/1/scope_evaluation.md) recommended two additions. Both are in, each in a commit of its own. The version before them is the [original scope](alts/original_scope.md).

## All problems with identifiers show before the click

- **Unknown pair indicators, repeated pair indicators and repeated identifiers in a list** are in the list of problems above the table, with the samples they belong to. Before, they came after the click, on an error page that has no way back in the wizards, and repeated identifiers weren't named.
- **Columns that don't exist** too. `rule_builder_empty_identifiers_25_1` makes the same change in the same words, so the two merge more easily.
- **Nothing new is refused.** The form refused the same tables before, only later.
- **Each sample has one message,** for its first problem.

The checks for these cases in the code that builds the request are gone, as the button can't be clicked any more.

## Apply Rules without a list

Rules whose result is a single `paired_or_unpaired` collection now make a lone forward file `unpaired`, as they already did in lists. Before, the collection was stored empty. This is a small change on the server, but not the server check that is planned for `dev`: nothing is refused.

## Not added

- **Lists of pairs on the data landing page** fail on 25.1 to 26.2. [#25489](https://github.com/galaxyproject/galaxy/pull/25489) fixed it on `dev`, so it needs a backport.
- The server check, Galaxy's own workbook and storing in batches, as decided.
