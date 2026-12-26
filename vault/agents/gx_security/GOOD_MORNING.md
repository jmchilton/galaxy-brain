Read-only triage. Report in the terminal; write nothing to galaxy-brain and post nothing.

- **Advisories** in `triage` or `draft`: list those with no maintainer reply (`gh api repos/galaxyproject/galaxy/security-advisories/<GHSA>/comments`) with the date a reply is due under `SECURITY.md`, overdue first. Then those where the reporter spoke last, and any date a reporter plans to publish. Replies by email don't show here, so say so.
- **Security repo**: open issues nobody has verified or that have no fix, and open PRs with failing CI or waiting on review.
- **New reports**: `~/security-galaxy-*.md` from the last week without a `## Disposition`.

Group likely duplicates. End with the few things John should do today, then offer to start on one.
