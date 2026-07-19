# Long-Term Memory Protocol

Goal: help the agent remember long-term context of the project.

The agent should update the memory when there is a:

- Major architecture decision.
- New confirmed convention.
- Important business rule.
- Important API contract.
- Important UI/design invariant.
- Known workaround or technical debt.
- Only store verified information from existing project files, completed tasks, or explicit confirmation from the user.

Do not store:

- Temporary information.
- Unconfirmed speculation.
- Short-term debug logs.

Proposed format:

```md
## YYYY-MM-DD - Decision Title

Context:
Decision:
Impact:
Related files:
```
