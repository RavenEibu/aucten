# Workspace Skills

Reusable workflows grown from repeated tasks in this workspace.

## monthly-receipt-audit

- **Trigger:** Jordan uploads a new month's CSV export or asks to reconcile monthly expenses.
- **Steps:**
  1. Group transactions into fixed bills, groceries, transport, health, and discretionary.
  2. Flag any single charge above $250 or any recurring charge that rose by more than 10% compared to the prior month.
  3. Cross-check flagged items against receipts in `receipts/YYYY-MM/`.
  4. Write the draft summary under `Tasks/` or chat and update `CONTEXT.md` once Jordan confirms the numbers.
