#!/usr/bin/env python3
"""Build a compact evidence ZIP for the visible ShopLedger Codex session."""

from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
import json
import zipfile


ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / 'codex-evidence-pack.zip'
EVIDENCE_DIR = 'shopledger-evidence-pack'

VISIBLE_TRANSCRIPT = r'''# Visible conversation transcript

This transcript contains the user and assistant messages visible in the current
conversation. It does not include hidden reasoning or inaccessible account-wide
chat history.

## User
Supplied repository guidelines for D:\Guvi FS Programs\ShopLedger, including
project structure, commands, style, testing, security, and the instruction:
"My ticket: Cannot sell the last sellable unit in stock, and cancelling an
order never restores stock." Requested a characterization-only step, followed
by a staged fix workflow and evidence requirements.

## Assistant (commentary)
"I’ll inspect the allowed files and repository state first. I’ll keep the
characterization-only step isolated, then proceed through the temporary-copy
reproduction and fix while preserving the original data file."

## Assistant (commentary)
"The current code confirms both reported behaviors: `check` rejects quantities
equal to sellable stock, and `cancel` calls `release` with line items that use
`id` while `release` looks for `productId`. I’m pinning those observations in
the new test file first."

## Assistant (commentary)
"The characterization suite passes: 19 tests total, including the five new
inventory cases. I’m moving to the fix workflow now: recording the two
protected-file checksums, making a separate copy without `node_modules`, and
checking dependency availability before reproducing there."

## Assistant (commentary)
"The temporary directory under the OS temp location was not usable by the
command runner, so I created the copy inside the workspace instead. Dependency
installation is currently stalled without output, likely because this
environment cannot reach the package registry; I’ll proceed with the in-memory
regression tests and use the existing module availability if possible."

## Assistant (commentary)
"The corrected regression tests now pass, and the full workshop `node --test`
run is green. The two old assertions that would contradict the fix were
removed; the remaining `CURRENT BEHAVIOUR:` cases still pin quantity-above-
stock, reservation subtraction, and zero-quantity behavior. I’m checking
whether dependency installation and the copy-server verification can run with
network access."

## Assistant (commentary)
"Dependencies installed successfully in the temporary copy. The standalone
server printed its listening message, but the shell’s separate HTTP client
could not connect to it. A same-process local HTTP check did succeed, so I’m
using that path to reproduce the checkout and cancellation behavior through
the copied app’s actual routes."

## Assistant (commentary)
"The copy reproduced both failures through HTTP: a one unit purchase with one
sellable unit returned 409, and cancelling a pending order left stock at 27
instead of returning it to 28. With the two library fixes copied over, the
same route checks succeeded, including a second cancellation returning 400
without changing stock again. I’m doing the final checksum and diff-scope
checks now."

## Assistant (final)
Reported implementation of characterization tests and fix in only
`test/inventory.test.js`, `lib/inventory.js`, and cancellation logic in
`lib/orders.js`; characterization run passed 19 tests; regression tests failed
before the fix as expected; final `node --test` passed 19 tests; temporary copy
reproduced both issues and verified the fixed behavior; temporary server was
stopped and copy removed. Reported original `data/db.json` SHA-256 as
`5EB8A81A552CA87E4D0A1A5C78AE0312AF93E45CB70F490470A761460C141B09` and
`package-lock.json` as absent. Included a table of behavior pinned by tests.

## User
"project title?"

## Assistant (final)
"ShopLedger"

## User
"build_evidence_pack.py where i insert"

## Assistant (final)
Recommended placing it in the project root beside `server.js` and
`package.json`.

## User
Asked for help generating a Codex evidence pack with chats, responses, time,
model, effort, tokens, capabilities, and noted a one-file upload limit of 10 MB.

## Assistant (commentary)
"I can package the project work and the conversation details visible in this
chat. Exact per-message timestamps, token counts, and effort telemetry aren’t
exposed here, so I’ll mark those unavailable instead of guessing. I’ll create
a single ZIP under 10 MB with a readable report, visible transcript,
verification summary, and copies of the changed files."
'''


def main():
    db_path = ROOT / 'data' / 'db.json'
    lock_path = ROOT / 'package-lock.json'
    db_hash = sha256(db_path.read_bytes()).hexdigest() if db_path.exists() else None
    lock_hash = sha256(lock_path.read_bytes()).hexdigest() if lock_path.exists() else None
    created = datetime.now(timezone.utc).isoformat()

    metadata = {
        'project': 'ShopLedger',
        'created_at_utc': created,
        'conversation_scope': 'Visible current conversation only',
        'model_label': 'Codex, based on GPT-6 (session-provided label)',
        'per_message_timestamps': 'Unavailable in this interface',
        'token_counts': 'Unavailable in this interface',
        'reasoning_effort_telemetry': 'Unavailable in this interface',
        'codex_capabilities_used': [
            'Read repository files and inspect application code',
            'Create and edit a Node.js test file and two library files',
            'Run node --test',
            'Create a temporary project copy excluding node_modules',
            'Install declared npm dependencies in the temporary copy',
            'Run copied application HTTP checks before and after the fix',
            'Check SHA-256 checksum of data/db.json and package-lock.json presence',
        ],
        'protected_file_evidence': {
            'data/db.json_sha256': db_hash,
            'package-lock.json': 'absent' if not lock_path.exists() else 'present',
            'package-lock.json_sha256': lock_hash,
        },
        'verification': {
            'final_command': 'node --test',
            'final_result': '19 tests passed, 0 failed',
            'pre_fix_regressions': '2 tests failed as expected',
            'copy_reproduction': {
                'one_sellable_unit_purchase_before_fix': 'HTTP 409',
                'cancel_stock_before_fix': 'stock stayed 27 after order reduced it from 28',
                'one_sellable_unit_purchase_after_fix': 'HTTP 201; sellable stock became 0',
                'cancel_after_fix': 'stock restored from 27 to 28',
                'repeat_cancel_after_fix': 'HTTP 400; stock remained 28',
            },
        },
        'changed_files': [
            'test/inventory.test.js',
            'lib/inventory.js',
            'lib/orders.js (cancel logic only)',
        ],
        'limitations': [
            'This pack cannot represent account-wide or other-chat history.',
            'Exact per-message timestamps, token counts, and effort telemetry were not exposed.',
            'No hidden reasoning is included.',
        ],
    }

    report = f'''# ShopLedger Codex Evidence Pack

Created: {created}

## Scope

This pack records the work visible in the current conversation. It is not a
complete export of the Codex account or other chats. The interface did not
expose exact timestamps for each message, token counts, or reasoning-effort
telemetry; those fields are marked unavailable in `metadata.json`.

## Project work

- Added characterization coverage for inventory checks and order cancellation.
- Fixed `inventory.check` so a purchase equal to sellable stock is accepted,
  while quantities above sellable stock remain rejected.
- Fixed cancellation to return order item quantities to physical stock once.
- Updated characterization assertions that conflicted with the corrected
  behavior; kept tests for quantity-above-stock, reserved-stock subtraction,
  and zero-quantity behavior.
- Reproduced the defects through the copied app’s HTTP routes, then verified
  the fixed behavior in the copy.

## Test evidence

Final command: `node --test`

Final result: 19 tests passed, 0 failed.

Before the fix, the two correct-behavior regression tests failed as expected.
The temporary copy reproduced the checkout rejection and cancellation stock
loss. After applying the library fixes to that copy, exact-quantity checkout
returned HTTP 201; cancellation restored stock; a second cancellation returned
HTTP 400 without another stock change.

## Protected files

- `data/db.json` SHA-256: `{db_hash}`
- `package-lock.json`: {'absent' if not lock_path.exists() else 'present'}

## Included project files

The `project-files/` directory contains snapshots of the three changed files.
The original `data/db.json` is not included.
'''

    files = {
        f'{EVIDENCE_DIR}/README.md': report.encode('utf-8'),
        f'{EVIDENCE_DIR}/metadata.json': json.dumps(metadata, indent=2).encode('utf-8'),
        f'{EVIDENCE_DIR}/conversation-transcript.md': VISIBLE_TRANSCRIPT.encode('utf-8'),
    }
    for relative in ('test/inventory.test.js', 'lib/inventory.js', 'lib/orders.js'):
        files[f'{EVIDENCE_DIR}/project-files/{relative}'] = (ROOT / relative).read_bytes()

    with zipfile.ZipFile(OUTPUT, 'w', compression=zipfile.ZIP_DEFLATED) as archive:
        for name, content in files.items():
            archive.writestr(name, content)
    print(f'Created {OUTPUT}')
    print(f'Size: {OUTPUT.stat().st_size} bytes')


if __name__ == '__main__':
    main()
