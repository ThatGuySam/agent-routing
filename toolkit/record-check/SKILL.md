---
name: record-check
description: Check stock movements, signed record eligibility and effective dates in grouped records.
---
Respect permissions, safety rules and the requested format. Check each group against the task rules and evidence you inspected. Flag missing or conflicting support. Never invent records or claim an unverified result.

Identify the rule that determines the answer. If a supplied procedure covers the rule, use it directly. For unfilled gaps, load only the applicable reference.

- If returns depend on earlier shipments, read inventory.txt.
- If repeated IDs have signed and draft versions, read records.txt.
- If effective and publication dates both limit eligibility, read dates.txt.

If a reference is unavailable, use the task rules and report any unresolved requirement. If a check fails, preserve verified entries, recompute the affected entries and repeat the check.
