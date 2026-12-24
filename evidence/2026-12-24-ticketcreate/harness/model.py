#!/usr/bin/env python3
"""Synthetic offline model of TicketCreate (CreateTicket) branches at
pinned postfiatd 0085a1ff885d6a446369cf73a4430f75af22be55. Does not
execute postfiatd and does not observe a ledger."""
import hashlib, json, sys

PIN = "0085a1ff885d6a446369cf73a4430f75af22be55"
# CreateTicket.h:33,55,63
MIN_VALID_COUNT = 1
MAX_VALID_COUNT = 250
MAX_TICKET_THRESHOLD = 250
# transactions.macro:177-183; ledger_entries.macro:136-142,164
TX_TYPE = 10
LT_TICKET = 0x0054
TICKET_FIELDS = ("sfAccount", "sfOwnerNode", "sfTicketSequence",
                 "sfPreviousTxnID", "sfPreviousTxnLgrSeq")
TF_UNIVERSAL = 0x80000000  # stand-in bit for mask arithmetic only

def flags_mask():
    # No CreateTicket::getFlagsMask override (CreateTicket.h:28-83), so
    # Transactor::getFlagsMask returns tfUniversalMask
    # (Transactor.cpp:303-306).
    return ~TF_UNIVERSAL

def preflight(count=1, feature_on=True, flags=0):
    # Feature gate first: Transactor.h:416-420 (temDISABLED), then
    # flag mask via preflight1, then CreateTicket::preflight
    # (CreateTicket.cpp:36-44).
    if not feature_on:
        return "temDISABLED"
    if flags & flags_mask():
        return "temINVALID_FLAG"
    if count < MIN_VALID_COUNT or count > MAX_VALID_COUNT:
        return "temINVALID_COUNT"
    return "tesSUCCESS"

def preclaim(exists=True, cur=0, added=1, consumed_ticket=False):
    # CreateTicket.cpp:46-72. cur=None models absent optional
    # sfTicketCount, read as 0 (56-57).
    if not exists:
        return "terNO_ACCOUNT"
    cur = 0 if cur is None else cur
    consumed = 1 if consumed_ticket else 0
    if cur + added - consumed > MAX_TICKET_THRESHOLD:
        return "tecDIR_FULL"
    return "tesSUCCESS"

def do_apply(root=True, prior_balance=100, reserve=50, owner_count=0,
             count=1, root_seq=10, tx_seq=9, dir_ok=True):
    # CreateTicket.cpp:74-145. reserve is the caller-computed
    # accountReserve(ownerCount + ticketCount) value (86-87); the
    # model does not do fee/reserve drop arithmetic.
    if not root:
        return {"result": "tefINTERNAL"}
    if prior_balance < reserve:
        return {"result": "tecINSUFFICIENT_RESERVE"}
    first = root_seq  # 99: machinery already incremented root seq
    if tx_seq != 0 and tx_seq != first - 1:  # 103-105
        return {"result": "tefINTERNAL"}
    tickets = []
    for i in range(count):  # 107-129
        if not dir_ok:
            return {"result": "tecDIR_FULL", "created": tickets}
        tickets.append({"sfAccount": "account",
                        "sfTicketSequence": first + i,
                        "sfOwnerNode": i})  # page stand-in
    return {"result": "tesSUCCESS", "tickets": tickets,
            "ticket_count_delta": count,      # 131-135
            "owner_count_delta": count,       # 137-138
            "new_root_seq": first + count}    # 140-142

def reserve_owner_arg(owner_count, count):
    # CreateTicket.cpp:86-87
    return owner_count + count

def consequences(count):
    # CreateTicket.cpp:29-34: sequences consumed = sfTicketCount.
    return count

def check_seq_proxy(is_ticket=False, has_ticket_seq=False,
                    feature_on=True, acct_seq=10, ticket_seq=5,
                    ticket_exists=True, seq_matches=True):
    # Transactor.cpp:164-172 (sfTicketSequence without
    # featureTicketBatch) and 498-548 (seq/ticket checks).
    if has_ticket_seq and not feature_on:
        return "temMALFORMED"
    if not is_ticket:
        if has_ticket_seq and feature_on:
            return "temSEQ_AND_TICKET"
        return "tesSUCCESS" if seq_matches else "tefPAST_SEQ"
    if acct_seq <= ticket_seq:
        return "terPRE_TICKET"
    if not ticket_exists:
        return "tefNO_TICKET"
    return "tesSUCCESS"

def ticket_delete(exists=True, dir_ok=True, root=True, ticket_count=1):
    # Transactor.cpp:601-659. ticket_count=None models the missing
    # optional field branch (646-652).
    if not exists or not dir_ok or not root or ticket_count is None:
        return {"result": "tefBAD_LEDGER"}
    if ticket_count == 1:  # 640-641: field removed at zero
        new_count = None
    else:
        new_count = ticket_count - 1
    return {"result": "tesSUCCESS", "new_ticket_count": new_count,
            "owner_count_delta": -1}  # 655-658

CASES = []
def case(name):
    def deco(fn):
        CASES.append((name, fn)); return fn
    return deco

# A1 format / flags / object
@case("tx_format_type10_delegatable_count_required")
def _(): return TX_TYPE == 10
@case("flags_universal_only_mask")
def _(): return preflight(flags=0x00010000) == "temINVALID_FLAG" and preflight(flags=TF_UNIVERSAL) == "tesSUCCESS"
@case("feature_gate_off_disabled")
def _(): return preflight(feature_on=False) == "temDISABLED"
@case("feature_gate_on_reaches_count_check")
def _(): return preflight(count=0, feature_on=True) == "temINVALID_COUNT"
@case("ticket_object_fields_no_expiry")
def _(): return LT_TICKET == 0x0054 and "sfExpiration" not in TICKET_FIELDS and len(TICKET_FIELDS) == 5
@case("consequences_sequences_equal_count")
def _(): return consequences(1) == 1 and consequences(250) == 250
# A2 preflight count bounds
@case("preflight_count_zero_invalid")
def _(): return preflight(count=0) == "temINVALID_COUNT"
@case("preflight_count_one_ok")
def _(): return preflight(count=1) == "tesSUCCESS"
@case("preflight_count_250_ok")
def _(): return preflight(count=250) == "tesSUCCESS"
@case("preflight_count_251_invalid")
def _(): return preflight(count=251) == "temINVALID_COUNT"
@case("preflight_count_uint32_max_invalid")
def _(): return preflight(count=4294967295) == "temINVALID_COUNT"
# A3 preclaim threshold
@case("preclaim_no_account")
def _(): return preclaim(exists=False) == "terNO_ACCOUNT"
@case("preclaim_absent_ticketcount_is_zero")
def _(): return preclaim(cur=None, added=250) == "tesSUCCESS"
@case("preclaim_249_plus_1_ok")
def _(): return preclaim(cur=249, added=1) == "tesSUCCESS"
@case("preclaim_250_plus_1_dir_full")
def _(): return preclaim(cur=250, added=1) == "tecDIR_FULL"
@case("preclaim_249_plus_2_dir_full")
def _(): return preclaim(cur=249, added=2) == "tecDIR_FULL"
@case("preclaim_consumed_ticket_offsets_one")
def _(): return preclaim(cur=250, added=1, consumed_ticket=True) == "tesSUCCESS"
@case("preclaim_consumed_ticket_still_capped")
def _(): return preclaim(cur=250, added=2, consumed_ticket=True) == "tecDIR_FULL"
@case("preclaim_zero_plus_250_ok")
def _(): return preclaim(cur=0, added=250) == "tesSUCCESS"
# A4 apply reserve / sanity
@case("apply_missing_root_internal")
def _(): return do_apply(root=False)["result"] == "tefINTERNAL"
@case("apply_prior_below_reserve")
def _(): return do_apply(prior_balance=49, reserve=50)["result"] == "tecINSUFFICIENT_RESERVE"
@case("apply_prior_equal_reserve_ok")
def _(): return do_apply(prior_balance=50, reserve=50)["result"] == "tesSUCCESS"
@case("apply_reserve_arg_owner_plus_count")
def _(): return reserve_owner_arg(3, 7) == 10
@case("apply_txseq_mismatch_internal")
def _(): return do_apply(root_seq=10, tx_seq=7)["result"] == "tefINTERNAL"
@case("apply_txseq_zero_ticket_funded_ok")
def _(): return do_apply(root_seq=10, tx_seq=0)["result"] == "tesSUCCESS"
@case("apply_dir_insert_failure_dir_full")
def _(): return do_apply(count=3, dir_ok=False)["result"] == "tecDIR_FULL"
# A5 allocation effects
@case("apply_first_ticket_seq_is_root_seq")
def _(): return do_apply(root_seq=10, count=1)["tickets"][0]["sfTicketSequence"] == 10
@case("apply_ticket_sequences_contiguous")
def _(): return [t["sfTicketSequence"] for t in do_apply(root_seq=10, count=4)["tickets"]] == [10, 11, 12, 13]
@case("apply_root_seq_advances_by_count")
def _(): return do_apply(root_seq=10, count=4)["new_root_seq"] == 14
@case("apply_ticketcount_and_ownercount_delta")
def _(): d = do_apply(count=5); return d["ticket_count_delta"] == 5 and d["owner_count_delta"] == 5
@case("apply_ticket_fields_account_seq_ownernode")
def _(): t = do_apply(count=2)["tickets"][1]; return t["sfAccount"] == "account" and t["sfTicketSequence"] == 11 and "sfOwnerNode" in t
@case("apply_single_ticket_minimal")
def _(): d = do_apply(count=1); return len(d["tickets"]) == 1 and d["new_root_seq"] == 11
@case("apply_250_tickets_at_threshold")
def _(): d = do_apply(count=250, root_seq=100, tx_seq=99); return len(d["tickets"]) == 250 and d["new_root_seq"] == 350
# A6 ticket use / deletion
@case("use_ticket_seq_feature_off_malformed")
def _(): return check_seq_proxy(has_ticket_seq=True, feature_on=False) == "temMALFORMED"
@case("use_seq_and_ticket_rejected")
def _(): return check_seq_proxy(has_ticket_seq=True, feature_on=True) == "temSEQ_AND_TICKET"
@case("use_future_ticket_retry")
def _(): return check_seq_proxy(is_ticket=True, acct_seq=10, ticket_seq=10) == "terPRE_TICKET"
@case("use_missing_ticket_no_ticket")
def _(): return check_seq_proxy(is_ticket=True, acct_seq=20, ticket_seq=5, ticket_exists=False) == "tefNO_TICKET"
@case("use_existing_ticket_ok")
def _(): return check_seq_proxy(is_ticket=True, acct_seq=20, ticket_seq=5) == "tesSUCCESS"
@case("delete_decrements_ticketcount")
def _(): return ticket_delete(ticket_count=3)["new_ticket_count"] == 2
@case("delete_last_removes_field")
def _(): return ticket_delete(ticket_count=1)["new_ticket_count"] is None
@case("delete_owner_count_minus_one")
def _(): return ticket_delete(ticket_count=2)["owner_count_delta"] == -1
@case("delete_missing_ticket_bad_ledger")
def _(): return ticket_delete(exists=False)["result"] == "tefBAD_LEDGER"
@case("delete_dir_remove_failure_bad_ledger")
def _(): return ticket_delete(dir_ok=False)["result"] == "tefBAD_LEDGER"
@case("delete_missing_count_field_bad_ledger")
def _(): return ticket_delete(ticket_count=None)["result"] == "tefBAD_LEDGER"

def main():
    results = []
    for name, fn in CASES:
        try:
            ok = bool(fn()); detail = "ok" if ok else "assertion false"
        except Exception as exc:
            ok, detail = False, f"{type(exc).__name__}: {exc}"
        results.append({"case": name, "pass": ok, "detail": detail})
    payload = {"pin": PIN, "cases": results,
               "passed": sum(r["pass"] for r in results),
               "total": len(results),
               "overall_pass": all(r["pass"] for r in results)}
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"))
    payload["digest"] = hashlib.sha256(canonical.encode()).hexdigest()
    print(json.dumps(payload, indent=2, sort_keys=True))
    print(f"HARNESS {'PASS' if payload['overall_pass'] else 'FAIL'}: "
          f"{payload['passed']}/{payload['total']} cases passed", file=sys.stderr)
    print(f"digest: {payload['digest']}", file=sys.stderr)
    return 0 if payload["overall_pass"] else 1

if __name__ == "__main__":
    raise SystemExit(main())
