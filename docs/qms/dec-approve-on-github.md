---
status: draft
because: [req-person-signs-off, risk-agent-oversteps]
---

# An approval on GitHub permits a merge

We let a person permit a merge by approving the pull request, and let GitHub refuse any other, because an approval names the exact content, can be taken back, and holds whatever an agent or factory does.

Agents that work unattended use a GitHub App of their own, the coordinator too. The rules for the main branch and for `feature/**`:

- One approval by a code owner, and `CODEOWNERS` names a person for every file (`*`). An App cannot approve its own pull request, but it could approve another's, so any approval is not enough.
- A new push cancels the approval.
- The project's `ci` passes.

Only an administrator of the repository, a person, can make, move or delete a version tag (`v*`).

After the approval, a person or the coordinator merges. Dismissing it takes the permission back.

## Alternatives

- **Agents never merge:** simpler, but a chain of tickets then stops at each merge until a person is there.
- **A label or a setting of factory's:** factory would guard itself, and other agents would not be bound.
- **A permission beforehand, for small changes:** a person would agree before seeing the content. We look again when real tickets show which kinds never needed them.

## Consequences

- We let administrators merge without approval, as GitHub lets nobody approve their own work. So an agent that uses a person's account is not bound by this.
- Updates by Renovate are merged by Renovate itself, when `ci` passes and its settings allow it. It may bypass the approval, so only Renovate may push to `renovate/**`: otherwise an agent could add a commit under its name. To be tried.
- `template` brings the rules, `CODEOWNERS` and Renovate's settings.
