# Market requirements: PolicyDesk

Every figure below is marked **[ASSUMED]** until replaced by **[MEASURED]** numbers from live staff interviews and a pilot run.

## Problem & Current Workaround
Employees hunting for a single company rule—such as expense limits, travel claims, or password policy—must dig through scattered policy documents or message HR, IT, or Finance directly. That wastes staff time, interrupts support teams with repeat questions, and produces inconsistent answers depending on who replies.

## Users
| User | Who they are & what they need | Current pain |
| --- | --- | --- |
| Employee | Any staff member who needs a fast, accurate rule with a source link before acting | Wastes time searching long files or waiting for a reply |
| Support agent | HR, IT, Finance, or Facilities staff handling requests who need fewer repeat questions and clean ticket routing | Answers identical policy questions every day and manually re-routes unclear tickets |
| Administrator | Operations or security lead who needs department access control, cost visibility, and an audit trail | Has no central record of who asked what, what documents changed, or how much AI usage costs |

## Intent
Give every employee a cited answer strictly from policy documents they are authorized to read—and when no readable document answers the question, help them draft and confirm a properly routed support ticket instead of guessing.

## Alternatives (Including Doing Nothing)
| Option | Strengths | Weaknesses |
| --- | --- | --- |
| Do nothing | Zero engineering or model cost | Lost employee time, repeat helpdesk load, and inconsistent advice continue |
| Static FAQ page or shared folder search | Low cost and predictable | Still forces employees to skim whole documents; goes stale quickly |
| Buy an off-the-shelf SaaS assistant | Fast initial rollout | Per-seat cost, third-party data residency, and harder integration with custom department permissions |
| Build PolicyDesk | Enforces tenant/department access in SQL before retrieval, caps token spend, and stays auditable | Requires initial engineering and ongoing maintenance cost |

## What Success Looks Like (Pilot Targets)
- At least **60% [ASSUMED]** of pilot questions answered with a valid document and section citation (and verified against a **50-case [ASSUMED]** golden test set before release).
- **30% [ASSUMED]** reduction in repeat policy questions reaching the helpdesk after **1 month [ASSUMED]** of pilot use.
- **0 [ASSUMED]** answers or search results that leak text from a document the user is not allowed to read.

## Stop Conditions (When We Halt or Pivot)
- Fewer than **40% [ASSUMED]** correctly cited answers even after **2 [ASSUMED]** rounds of retrieval and prompt fixes.
- Any cross-tenant or cross-department access leak that cannot be reproduced, blocked, and covered by an automated regression test.
- Monthly model plus hosting cost exceeds the estimated value of staff and helpdesk time saved over **1 month [ASSUMED]**.

## Top 3 Risks That Could Make This Fail
1. **Stale or contradictory policy docs**: Even perfect retrieval fails if the underlying documents are outdated—mitigated by tracking document versions and admin updates.
2. **Low trust in answers**: Staff will ignore the tool and keep messaging people if citations are wrong or missing—mitigated by strict citation checks and returning "not found" instead of guessing.
3. **Unbounded cost or model outage**: Heavy usage or API downtime breaks reliability—mitigated by response caching, monthly tenant token budgets, and passage-only degraded mode.

## Discovery Interview Questions (Target: 5 [ASSUMED] Staff Members)
1. Walk me through the last time you needed to check a company policy—where did you look first, and who did you end up asking?
2. How many minutes **[ASSUMED]** did it take, and how did you verify the rule was still current?
3. What would make you trust (or refuse to use) an automated answer from an internal policy tool?
