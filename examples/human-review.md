# Human Review Workflow Example

> **DEMONSTRATION ONLY.** This is an illustrative walkthrough using
> synthetic data. It is **not an enforced software control**: nothing in
> `server.py` blocks publication. The approval step depends on the
> assistant and the people following this process.

## 1. Retrieve verified metrics (MCP)

    get_program_metrics(program="education")

    {"beneficiaries": 300, "expenses": 12000,
     "volunteer_hours": 450, "cost_per_beneficiary": 40.0}

## 2. Draft impact report

**DRAFT - NOT APPROVED FOR PUBLICATION**

> The Education program served 300 beneficiaries with $12,000 in
> expenses and 450 volunteer hours, a cost of $40.00 per beneficiary.

## 3. Flags: missing or unverified information

| Item | Status |
|------|--------|
| Beneficiaries, expenses, volunteer hours, cost per beneficiary | Verified (MCP tool output, synthetic) |
| Outcomes (e.g. test scores) | **Missing** - not in the data; not included |
| Reporting period | **Missing** - not provided |
| Beneficiary counting method | **Unverified** - needs staff confirmation |
| Personal or donor information | None included |

## 4. Approval request

> Please review the draft and flags above. Reply **"APPROVE"** to
> authorize publication or **"DENY"** with reasons. Nothing is published
> until you approve.

**Scenario A - approved**

    Reviewer: APPROVE
    Assistant: Approval recorded. The final text is ready for you to
    publish. Missing items remain listed as limitations.

## 5. Approval denied

**Scenario B - denied**

    Reviewer: DENY - the reporting period is missing.
    Assistant: Understood. The report is not published and stays
    marked DRAFT. I will not add or guess the period. Please supply it
    (and confirm the counting method); I will revise and request
    approval again.

Denial is final for that draft: no publishing, and no workaround.
