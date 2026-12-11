# LLM assistance log

## Recovery session — 30 October 2026

User requested: audit the existing GitHub repository and complete Part 2 backlog/sprints, working implementation, CI and documentation before proceeding to Part 3.

AI assistance: inspected SRS and Test Plan, existing scaffold, PR and issues; implemented registration, owner-scoped category/transaction/budget flows, report filtering and CSV export, dashboard, admin audit, seed command, migration files, tests, CI relocation and recovery documentation. Prepared backlog synchronization for the repository owner because live issue/branch writes returned HTTP 403.

Validation is recorded in `docs/part2/test-summary.md`. All code in this recovery is AI-assisted and must be reviewed. No teammate is represented as having performed an unobserved action. Earlier prompts are unknown; members must add their actual prompts rather than reconstructing fictitious history.

## Understanding to demonstrate

- Bhuvigna: registration validators, password hashing, session/CSRF flow, owner checks, admin/audit permissions.
- Santosh: Decimal amounts, category/type matching, form-scoped querysets, GET confirmation versus POST deletion, safe CSV text.
- Blason: migrations, PostgreSQL environment, budget inclusive periods and live aggregation, seed idempotency and constraints.
- Vishnu: repository-root workflow discovery, CI working-directory, coverage, dashboard totals, filtered reporting summaries.

These are review responsibilities, not claims that review has already happened. Each member adds their real explanation, code-review findings and PR links before submission.

## Completion pass — 15 November 2026

User requested: review the shared Part 2 conversation and current GitHub backlog, implement missing features, close completed issues and provide Linux terminal commands.

AI assistance: compared the open issues with the merged Django app, implemented report charts and PDF exports, added integration checks for report filtering and admin/audit behavior, and prepared deployment and acceptance updates. See [Part 2 final report draft](part2/final-report.md) for the measured evidence and remaining sign-offs.

Member explanations and owner approvals should be recorded by the people who performed them.

## PR #46 conflict resolution — 11 December 2026

User requested a repository-wide review, resolution of the actual conflicts in PR #46, preservation of both branches' necessary changes, full test execution, and a new PR subject to validation and approvals.

Codex reproduced the merge of `c38b58ef` (PR #46) into `92ff68a` (main). Git reported one content conflict in `README.md`. The resolution retains main's detailed setup and unit-coverage instructions and incorporates the recovery status, developer working directory, optional demo data, and Part 2 references. It links to the dedicated admin setup and uses the current `/django-admin/` route. The automatically merged readiness entries are dated as October evidence and refer readers to the November report for later results.

PR #46's Project importer, duplicate-safe administrator command, regression tests, and historical evidence are retained alongside main's application and CI. The two original commits remain the merge parents. The identity-review document is retained as historical context. No history correction, contributor attribution, or approval was performed on behalf of another person.
