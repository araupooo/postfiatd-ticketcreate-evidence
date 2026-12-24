#!/usr/bin/env bash
# Fetch postfiatd at the pinned commit, verify HEAD, and grep anchor
# symbols as spot checks. The greps are anchors only: they do not
# verify every line cited in REPORT.md.
set -euo pipefail
PIN=0085a1ff885d6a446369cf73a4430f75af22be55
WORK="$(mktemp -d)"
git init -q "$WORK"
cd "$WORK"
git remote add origin https://github.com/postfiatorg/postfiatd.git
git fetch -q --depth 1 origin "$PIN"
git checkout -q FETCH_HEAD
HEAD_SHA="$(git rev-parse HEAD)"
echo "$HEAD_SHA"
test "$HEAD_SHA" = "$PIN"
echo "PIN VERIFIED: HEAD == $PIN"
grep -n "CreateTicket::makeTxConsequences" src/xrpld/app/tx/detail/CreateTicket.cpp
grep -n "CreateTicket::preflight" src/xrpld/app/tx/detail/CreateTicket.cpp
grep -n "CreateTicket::preclaim" src/xrpld/app/tx/detail/CreateTicket.cpp
grep -n "CreateTicket::doApply" src/xrpld/app/tx/detail/CreateTicket.cpp
grep -n "TRANSACTION(ttTICKET_CREATE, 10, TicketCreate," include/xrpl/protocol/detail/transactions.macro
grep -n "maxTicketThreshold = 250" src/xrpld/app/tx/detail/CreateTicket.h
grep -n "tecINSUFFICIENT_RESERVE = 141" include/xrpl/protocol/TER.h
grep -n "featureTicketBatch" src/xrpld/app/tx/detail/Transactor.cpp
grep -n "LEDGER_ENTRY(ltTICKET, 0x0054, Ticket, ticket," include/xrpl/protocol/detail/ledger_entries.macro
grep -n "Transactor::ticketDelete" src/xrpld/app/tx/detail/Transactor.cpp
echo "UPSTREAM PIN CHECK PASS"
