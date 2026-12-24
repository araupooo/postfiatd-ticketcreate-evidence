# Claim index — TicketCreate

Pinned postfiatd `0085a1ff885d6a446369cf73a4430f75af22be55`.
Paths: transactors `src/xrpld/app/tx/detail/`, protocol
`include/xrpl/protocol/`. CreateTicket.cpp/.h and
Transactor.cpp/.h are transactor-detail files unless pathed.

| Claim | Citation; harness case | Expected | Status |
|---|---|---|---|
| ttTICKET_CREATE=10 delegatable, sfTicketCount required (A1) | transactions.macro:173-183; tx_format_type10_delegatable_count_required | format | verified |
| No specific flags, universal mask only (A1) | CreateTicket.h:28-83; Transactor.cpp:303-306; flags_universal_only_mask | temINVALID_FLAG | verified |
| featureTicketBatch off (A1) | transactions.macro:179; Transactor.h:416-420; feature_gate_off_disabled | temDISABLED | verified |
| Feature on reaches count check (A1) | Transactor.h:422-431; CreateTicket.cpp:36-44; feature_gate_on_reaches_count_check | temINVALID_COUNT | verified |
| ltTICKET fields, no expiry field (A2) | ledger_entries.macro:132-142; ticket_object_fields_no_expiry | object | verified |
| Consequences = sfTicketCount sequences (A1) | CreateTicket.cpp:29-34; consequences_sequences_equal_count | count | verified |
| Count 0 (A3) | CreateTicket.cpp:39-41; preflight_count_zero_invalid | temINVALID_COUNT | verified |
| Count 1 = minValidCount (A3) | CreateTicket.h:33; CreateTicket.cpp:39-43; preflight_count_one_ok | tesSUCCESS | verified |
| Count 250 = maxValidCount (A3) | CreateTicket.h:55; preflight_count_250_ok | tesSUCCESS | verified |
| Count 251 (A3) | CreateTicket.cpp:39-41; preflight_count_251_invalid | temINVALID_COUNT | verified |
| Count uint32 max (A3) | CreateTicket.cpp:39-41; preflight_count_uint32_max_invalid | temINVALID_COUNT | verified |
| Missing account root (A4) | CreateTicket.cpp:49-52; preclaim_no_account | terNO_ACCOUNT | verified |
| Absent sfTicketCount read as 0 (A4) | CreateTicket.cpp:56-57; ledger_entries.macro:164; preclaim_absent_ticketcount_is_zero | tesSUCCESS | verified |
| 249 held + 1 (A4) | CreateTicket.cpp:68-71; preclaim_249_plus_1_ok | tesSUCCESS | verified |
| 250 held + 1 over threshold (A4) | CreateTicket.h:63; CreateTicket.cpp:68-69; preclaim_250_plus_1_dir_full | tecDIR_FULL | verified |
| 249 held + 2 over threshold (A4) | CreateTicket.cpp:68-69; preclaim_249_plus_2_dir_full | tecDIR_FULL | verified |
| Consumed ticket offsets one (A4) | CreateTicket.cpp:59-68; preclaim_consumed_ticket_offsets_one | tesSUCCESS | verified |
| Consumed ticket still capped (A4) | CreateTicket.cpp:68-69; preclaim_consumed_ticket_still_capped | tecDIR_FULL | verified |
| 0 held + 250 at threshold (A4) | CreateTicket.cpp:68-71; preclaim_zero_plus_250_ok | tesSUCCESS | verified |
| Root vanished in doApply (A5) | CreateTicket.cpp:77-79; apply_missing_root_internal | tefINTERNAL | verified |
| Prior balance below reserve (A5) | CreateTicket.cpp:86-90; apply_prior_below_reserve | tecINSUFFICIENT_RESERVE | verified |
| Prior balance equals reserve (A5) | CreateTicket.cpp:89-90; apply_prior_equal_reserve_ok | tesSUCCESS | verified |
| Reserve arg ownerCount+ticketCount (A5) | CreateTicket.cpp:86-87; apply_reserve_arg_owner_plus_count | sum | verified |
| Tx sequence sanity mismatch (A5) | CreateTicket.cpp:103-105; apply_txseq_mismatch_internal | tefINTERNAL | verified |
| Sequence 0 ticket-funded create (A5) | CreateTicket.cpp:103-105; apply_txseq_zero_ticket_funded_ok | tesSUCCESS | verified |
| Owner-dir insert failure (A5) | CreateTicket.cpp:117-126; apply_dir_insert_failure_dir_full | tecDIR_FULL | verified |
| First ticket seq = root seq (A5) | CreateTicket.cpp:95-99,109; apply_first_ticket_seq_is_root_seq | seq | verified |
| Ticket sequences contiguous (A5) | CreateTicket.cpp:107-114; apply_ticket_sequences_contiguous | seqs | verified |
| Root seq advances by count (A5) | CreateTicket.cpp:140-142; apply_root_seq_advances_by_count | seq | verified |
| TicketCount and owner count +N (A5) | CreateTicket.cpp:131-138; apply_ticketcount_and_ownercount_delta | delta | verified |
| Ticket fields account/seq/ownerNode (A5) | CreateTicket.cpp:111-128; apply_ticket_fields_account_seq_ownernode | fields | verified |
| Single ticket minimal create (A5) | CreateTicket.cpp:107-145; apply_single_ticket_minimal | tesSUCCESS | verified |
| 250 tickets at threshold (A5) | CreateTicket.cpp:107-142; apply_250_tickets_at_threshold | tesSUCCESS | verified |
| sfTicketSequence, feature off (A6) | Transactor.cpp:164-172; use_ticket_seq_feature_off_malformed | temMALFORMED | verified |
| Sequence and ticket both present (A6) | Transactor.cpp:500-510; use_seq_and_ticket_rejected | temSEQ_AND_TICKET | verified |
| Future ticket number retryable (A6) | Transactor.cpp:524-536; use_future_ticket_retry | terPRE_TICKET | verified |
| Missing ticket object (A6) | Transactor.cpp:538-545; use_missing_ticket_no_ticket | tefNO_TICKET | verified |
| Existing ticket usable (A6) | Transactor.cpp:524-548; use_existing_ticket_ok | tesSUCCESS | verified |
| Delete decrements TicketCount (A6) | Transactor.cpp:627-645; delete_decrements_ticketcount | count | verified |
| Delete last removes field (A6) | Transactor.cpp:638-641; delete_last_removes_field | absent | verified |
| Delete owner count -1 (A6) | Transactor.cpp:655-658; delete_owner_count_minus_one | delta | verified |
| Delete vanished ticket (A6) | Transactor.cpp:609-615; delete_missing_ticket_bad_ledger | tefBAD_LEDGER | verified |
| Delete dir-remove failure (A6) | Transactor.cpp:618-625; delete_dir_remove_failure_bad_ledger | tefBAD_LEDGER | verified |
| Delete missing count field (A6) | Transactor.cpp:646-652; delete_missing_count_field_bad_ledger | tefBAD_LEDGER | verified |
