# Performance challenges after the rescope

Run via opus.

Head `d9e8be76016`. **No problem found, and nothing to change.** What is new adds no queries, no requests and no noticeable work. The [earlier debrief](earlier_drafts/1/performance_challenges_debrief.md) covers the rest.

## Grouping (measured)

`_unset_repeated_initial_data`, called directly with made-up inputs of 50 options each. Best of 300 runs on a busy machine.

| Data inputs | Grouping | `json.dumps` of the same inputs |
| --- | --- | --- |
| 2 | 1.5 µs | 66 µs |
| 20 | 11 µs | 697 µs |
| 200 | 84 µs | 6,805 µs |

- It reads only dictionaries that are already built, so it can't reach the database.
- The version suggested in the [review](thermo_nuclear_review.md) takes the same time (1.5, 11 and 89 µs).

## The extra key

- **No query** (read): `match.implicit_conversion` is a constant on a match that already exists.
- **Size** (measured): 29 bytes for each converted option, and nothing for the others. A page of 50 converted options grows from 6.5 to 7.9 kB, or from 829 to 866 bytes with gzip. The largest page has 500 options, so at most about 15 kB more before compression.
- This also holds for tool forms.

## The note (read)

It is a computed text from values the form already has. It sends no request and no event, so it can't start a reload.

## Not done

No server, database, API or browser test was run. No query-count test was added, because nothing new can send a query.
