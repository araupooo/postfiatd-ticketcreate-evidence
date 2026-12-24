# Postfiatd TicketCreate evidence pack

Pinned postfiatd `0085a1ff885d6a446369cf73a4430f75af22be55`. [FAKTA] Every source claim below
was read at that commit in a local checkout and cited by
file and line. [ANALISIS] The harness is a synthetic branch
model of those citations; it does not execute postfiatd.
[ESTIMASI] No live-network quantities are estimated.

Paths: transactors `src/xrpld/app/tx/detail/`, protocol
`include/xrpl/protocol/`, ledger `src/libxrpl/ledger/`.
CreateTicket.cpp/.h and Transactor.cpp/.h are
transactor-detail files unless pathed.

## A1. Transactor, format, flags, feature gate

[FAKTA] `ttTICKET_CREATE` is transaction type 10,
delegatable, gated on `featureTicketBatch`, with
`sfTicketCount` the only format field and required
(`include/xrpl/protocol/detail/transactions.macro:173-183`).
The class is `CreateTicket` (alias `TicketCreate` at
`CreateTicket.h:85`), derives from `Transactor`, uses a
`Custom` consequences factory, and declares
`makeTxConsequences`, `preflight`, `preclaim`, and
`doApply` (`CreateTicket.h:28-83`).
[FAKTA] The feature gate runs before the transactor's own
preflight: `invokePreflight` looks up the transaction
type's feature and returns `temDISABLED` when it is not
enabled (`Transactor.h:416-420`), then flag-mask preflight,
then `T::preflight` (`Transactor.h:422-431`).
`featureTicketBatch` is declared supported, default-yes
(`include/xrpl/protocol/detail/features.macro:102`); that
declaration alone does not establish enablement on any
live network.
[FAKTA] There are no TicketCreate-specific flags:
`CreateTicket` declares no `getFlagsMask` override
(`CreateTicket.h:28-83`), so the base
`Transactor::getFlagsMask` returning `tfUniversalMask`
applies (`Transactor.cpp:303-306`; the header notes the
override is only needed for non-universal flags,
`Transactor.h:211-213,298-299`).
[FAKTA] `makeTxConsequences` reports the number of
sequences consumed as exactly `sfTicketCount`
(`CreateTicket.cpp:29-34`).
[FAKTA] Field numbers: `sfTicketCount` is UINT32 field 40
and `sfTicketSequence` UINT32 field 41
(`include/xrpl/protocol/detail/sfields.macro:108-109`).

## A2. Ticket ledger object

[FAKTA] The ticket object is `ltTICKET` (0x0054) with
required `sfAccount`, `sfOwnerNode`, `sfTicketSequence`,
`sfPreviousTxnID`, and `sfPreviousTxnLgrSeq`
(`include/xrpl/protocol/detail/ledger_entries.macro:132-142`).
[FAKTA] There is no expiration field on the ticket object
in that field list, and `CreateTicket::doApply` sets only
account, ticket sequence, and owner node on the new object
(`CreateTicket.cpp:111-128`); previous-transaction fields
are ledger bookkeeping, not set by the transactor.
[ANALISIS] Tickets therefore do not expire by age in this
code: removal happens only by consumption (A6) or not at
all. The account root carries the count in optional
`sfTicketCount` (`ledger_entries.macro:164`).
[FAKTA] A ticket's ledger index hashes the TICKET
namespace, account, and ticket sequence
(`src/libxrpl/protocol/Indexes.cpp:158-162`).

## A3. Preflight: count bounds

[FAKTA] `minValidCount` is 1, `maxValidCount` is 250, and
`maxTicketThreshold` (maximum tickets held) is also 250
(`CreateTicket.h:33,55,63`). Header comments record the
rationale: 250 tickets cost about one compute-intensive
Payment, and the holding cap is an anti-ledger-stuffing
choice (`CreateTicket.h:35-63`).
[FAKTA] Preflight is a single bounds check: count below 1
or above 250 returns `temINVALID_COUNT`, otherwise
`tesSUCCESS` (`CreateTicket.cpp:36-44`). Zero, 251, and
the uint32 maximum all fail the same check; 1 and 250
pass. `temINVALID_COUNT` is a malformed-class code
(`include/xrpl/protocol/TER.h:121`).

## A4. Preclaim: holding threshold

[FAKTA] Preclaim reads the account root; a missing root
returns `terNO_ACCOUNT` (`CreateTicket.cpp:49-52`).
[FAKTA] Current holdings come from optional
`sfTicketCount`, absent read as 0; added tickets are
`sfTicketCount`; one ticket is credited back when the
TicketCreate itself is sequenced by consuming a ticket
(`CreateTicket.cpp:56-60`). If current + added - consumed
exceeds 250 the result is `tecDIR_FULL`, else
`tesSUCCESS` (`CreateTicket.cpp:68-71`).
[FAKTA] Boundary behaviour: 249 held + 1 passes, 250 + 1
fails, 249 + 2 fails, 0 + 250 passes, and 250 held + 1
passes only when this transaction consumes a ticket
(250 + 1 - 1 = 250, not above threshold). The code
comments that unsigned underflow cannot occur because
added >= 1 and consumed <= 1 (`CreateTicket.cpp:62-67`).
`tecDIR_FULL` = 121 (`TER.h:287`).

## A5. Apply: reserve, sequence allocation, effects

[FAKTA] `doApply` peeks the account root; absence is
`tefINTERNAL` (`CreateTicket.cpp:77-79`).
[FAKTA] Reserve is checked against the prior balance:
`accountReserve(ownerCount + ticketCount)` must not
exceed `mPriorBalance`, else `tecINSUFFICIENT_RESERVE`
(`CreateTicket.cpp:81-91`; code 141 at `TER.h:307`).
The comment states prior balance is used so fees may dip
into reserve (`CreateTicket.cpp:81-83`). Prior balance
exactly equal to reserve passes (the comparison is
strictly less-than).
[FAKTA] The first ticket sequence equals the current
account-root sequence, because transaction machinery
already incremented it; a sanity check returns
`tefINTERNAL` when a non-zero transaction sequence is not
firstTicketSeq - 1, while sequence 0 (ticket-funded
TicketCreate) is accepted (`CreateTicket.cpp:93-105`).
[FAKTA] Tickets are created in a loop with contiguous
sequences firstTicketSeq + i; each object gets
`sfAccount` and `sfTicketSequence`, is inserted, entered
in the owner directory, and stamped with `sfOwnerNode`;
owner-directory insert failure returns `tecDIR_FULL`
(`CreateTicket.cpp:107-129`).
[FAKTA] After the loop, account-root `sfTicketCount`
increases by ticketCount (absent read as 0), owner count
increases by ticketCount via `adjustOwnerCount`, and
root `sfSequence` is set to firstTicketSeq + ticketCount
before returning `tesSUCCESS`
(`CreateTicket.cpp:131-145`). The comment notes
TicketCreate is the only transaction that can raise an
account sequence by more than one
(`CreateTicket.cpp:140-142`).
[ANALISIS] Each ticket thus consumes one future sequence
number and one owner-count reserve slot; creating N
tickets moves the account sequence past all N ticket
sequences at once, which is what makes out-of-order use
possible.

## A6. Ticket use and deletion (generic machinery)

[FAKTA] A transaction carrying `sfTicketSequence` while
`featureTicketBatch` is off is `temMALFORMED` in
`preflight1` (`Transactor.cpp:164-172`).
[FAKTA] With the feature on, a transaction with both a
ticket sequence and a non-zero sequence is
`temSEQ_AND_TICKET` (`Transactor.cpp:500-510`).
[FAKTA] For a ticket-sequenced transaction, a ticket
number at or above the account sequence is retryable
`terPRE_TICKET` (creation may not have hit the ledger),
and a ticket number below the account sequence with no
ticket object in the ledger is `tefNO_TICKET`
(`Transactor.cpp:524-548`).
[FAKTA] Consumption goes through `consumeSeqProxy`:
sequence-proxied transactions increment root sequence by
one; ticket-proxied ones call `ticketDelete`
(`Transactor.cpp:581-599`).
[FAKTA] `ticketDelete` peeks the ticket, removes it from
the owner directory, decrements account-root
`sfTicketCount` (removing the optional field entirely
when it would drop from 1 to zero), decrements owner
count by one, and erases the object; a vanished ticket,
directory-remove failure, missing root, or missing count
field is `tefBAD_LEDGER` (`Transactor.cpp:601-659`).
[ANALISIS] Deletion is therefore consumption-only and
single-ticket: there is no TicketCancel-style transactor
in the transaction macro entries cited here, and no
expiry sweep in the cited code.

## What this does not prove

- The harness is a synthetic branch model of the cited
  lines; it does not execute postfiatd, `accountReserve`
  fee arithmetic, directory paging, or ledger insertion,
  and does not observe a ledger.
- Reserve amounts are modelled as caller-supplied values;
  drop-denominated base/incremental reserve values and
  fee interaction are not computed.
- Amendment enablement (`featureTicketBatch`) on any live
  network is not established; both gate branches are
  documented from source.
- Delegation permission semantics for a delegatable
  TicketCreate are cited at format level only, not
  modelled.
- Batch-transaction inner-ticket rules and invariant
  checkers over ticket counts are out of scope.
