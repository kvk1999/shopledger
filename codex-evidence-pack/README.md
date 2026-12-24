# ShopLedger Codex Evidence Pack

Scope: work visible in the current conversation only. This is not an export of other chats or account-wide history. Exact per-message timestamps, token counts, and reasoning-effort telemetry were not exposed; they are marked unavailable in `metadata.json`. Hidden reasoning is not included.

## Work recorded

- Created characterization tests for inventory checks and order cancellation.
- Fixed inventory checking to accept quantities equal to sellable stock and reject quantities above it.
- Fixed cancellation to return committed order quantities to stock once.
- Ran `node --test`: final result was 19 passed, 0 failed. The two correct-behavior regression tests failed before the fix as expected.
- Reproduced through HTTP in a temporary copy: before the fix, the last sellable unit returned 409 and cancellation left stock at 27 rather than restoring 28. After the fix, buying it returned 201; cancellation restored stock to 28; repeat cancellation returned 400 without changing stock.
- Stopped the temporary server and removed the temporary project copy.

## Protected-file evidence

`data/db.json` SHA-256: `5EB8A81A552CA87E4D0A1A5C78AE0312AF93E45CB70F490470A761460C141B09`

`package-lock.json`: absent.

The original `data/db.json` is not included in this pack.

## Included

- `conversation-transcript.md`: visible conversation excerpts and responses from this session
- `metadata.json`: project, verification, capability, and telemetry availability information
- `project-files/`: snapshots of the three changed files
- `build_evidence_pack.py`: reusable pack builder (requires Python)
