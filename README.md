# Postfiatd TicketCreate evidence pack

TicketCreate (CreateTicket) transactor rules at a pinned
commit: transaction format and feature gate, universal-only
flags, ticket ledger object fields (no expiration),
preflight TicketCount bounds (1-250), preclaim holding
threshold (250, with consumed-ticket offset), apply
reserve check against prior balance, contiguous ticket
sequence allocation from the account-root sequence,
TicketCount/owner-count/root-sequence effects, and generic
ticket use and deletion machinery (sequence-and-ticket
rejection, future/missing ticket results, consumption-only
deletion).
Evidence: `evidence/2026-12-24-ticketcreate/` (REPORT.md,
INDEX.md, harness/model.py, scripts/verify-upstream-pin.sh,
unedited logs, MANIFEST.sha256, clean-clone transcript
archived in repo; the clean-clone check also runs in
CI). CI: harness, upstream pin, manifest, tamper
detection, clean clone; separate tamper-abort
expected-failure workflow. `ci-evidence.md` at the
repository root archives the verification evidence for
this pack: harness result and digest, manifest and
tamper checks, and clean-clone evidence.
