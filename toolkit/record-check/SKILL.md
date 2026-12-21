---
name: record-check
description: Check stock movements, signed record eligibility and effective dates in grouped records.
---
Identify the rule that determines the answer. Apply it separately to each group. Keep the requested output format. If a supplied procedure already covers the rule, use it directly.

For unfilled gaps, load only the applicable reference.

- If returns depend on earlier shipments, read inventory.txt.
- If repeated IDs have signed and draft versions, read records.txt.
- If effective and publication dates both limit eligibility, read dates.txt.

If a reference is unavailable, use the task rules, check the result against the supplied evidence and flag any unresolved requirement. Do not infer missing records.
