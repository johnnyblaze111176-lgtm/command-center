# J.A.R.V.I.S. agent execution
This branch adds four **real API-backed** specialist agents, scheduled every six hours by GitHub Actions after configuration. It does not create revenue or autonomously spend money. No agent activity is claimed until a successful Actions run is verified.

## Required setup
1. Add an OpenAI API key as repository Actions secret **OPENAI_API_KEY**. Never expose it in a frontend, commit, or chat.
2. Enable GitHub Actions and manually run **JARVIS agent research** on this branch for a first test.
3. Inspect the workflow logs and data/latest.json. Workflow commits to the branch on which it runs.
4. Merge only after tests and review. The existing dashboard is NOT yet connected to this report.
5. Keep business research private: this repository is currently public. Consider changing visibility before running sensitive missions.
6. Set API budget controls and monitor usage. GitHub Actions scheduled jobs may be delayed.

## Boundaries
No email outreach, sales claims, banking, transactions, spending, or public publishing. Reports are hypotheses until validated. Existing credentials in repository files should be rotated if genuine.
