#!/usr/bin/env python3
"""End-to-end proof: settle / cancel-refund / deadline-auto-refund / unpaid-expiry."""
import json, time, urllib.request
B = "http://127.0.0.1:8791"
ev = {}
def api(path, body=None):
    req = urllib.request.Request(B + path, data=json.dumps(body).encode() if body else None,
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=90) as r:
        return json.loads(r.read())
def bal():
    return api("/api/state")["balances"]
def show(tag, q):
    print(tag, q["state"], "invoice=", q.get("invoice_status"), "hash=", q["payment_hash"][:18], flush=True)

ev["balances_start"] = bal(); print("start", ev["balances_start"])

# 1) settle path: ask 3 CKB -> pay (held) -> answer -> Paid, expert +3
q = api("/api/ask", {"asker": "fan-01", "price_ckb": 3, "deadline_s": 3600,
                     "question": "How do hold invoices escrow a payment?"})
show("ask1", q)
q = api("/api/pay", {"id": q["id"]}); show("pay1", q); assert q["state"] == "held"
ev["held_balances"] = bal(); print("held", ev["held_balances"])
q = api("/api/answer", {"id": q["id"], "answer": "Funds lock in the TLC until the preimage settles."})
show("answer1", q); assert q["state"] == "answered" and q["invoice_status"] == "Paid"
ev["settle"] = {k: q[k] for k in ("id", "payment_hash", "state", "invoice_status")}

# 2) cancel path: cancellation is only allowed BEFORE payment (open invoice).
# Once held, the asker cannot unilaterally cancel; only the deadline refunds.
q = api("/api/ask", {"asker": "fan-02", "price_ckb": 2, "deadline_s": 3600, "question": "Will you refund me?"})
q = api("/api/cancel", {"id": q["id"]}); show("cancel2-open", q)
assert q["state"] == "refunded" and q["invoice_status"] == "Cancelled"
ev["cancel"] = ev["cancel_before_pay"] = {k: q[k] for k in ("id", "payment_hash", "state", "invoice_status")}

# 3) deadline path: ask 1 CKB, deadline 25s -> pay -> wait -> auto refund on poll
q = api("/api/ask", {"asker": "fan-03", "price_ckb": 1, "deadline_s": 25, "question": "Answer in 25 seconds?"})
q = api("/api/pay", {"id": q["id"]}); show("pay3", q); assert q["state"] == "held"
# held escrow must reject unilateral cancellation (deadline is the only refund)
import urllib.error
try:
    api("/api/cancel", {"id": q["id"]}); raise AssertionError("held cancel was not rejected")
except urllib.error.HTTPError as e:
    assert e.code == 400, e.code
    print("held-cancel correctly rejected HTTP 400", flush=True)
ev["held_cancel_rejected"] = True
for _ in range(30):
    time.sleep(3)
    st = api("/api/state")
    q = next(x for x in st["questions"] if x["id"] == q["id"])
    show("poll3", q)
    if q["state"] == "refunded":
        break
assert q["state"] == "refunded", q
ev["deadline_refund"] = {k: q.get(k) for k in ("id", "payment_hash", "state", "invoice_status", "refund_reason")}

# 4) unpaid expiry: invoice expiry 20s, never pay -> Expired
q = api("/api/ask", {"asker": "fan-04", "price_ckb": 1, "deadline_s": 3600,
                     "invoice_expiry_s": 20, "question": "Never paid."})
for _ in range(20):
    time.sleep(3)
    st = api("/api/state")
    q = next(x for x in st["questions"] if x["id"] == q["id"])
    show("poll4", q)
    if q["state"] == "expired":
        break
assert q["state"] == "expired", q
ev["unpaid_expiry"] = {k: q[k] for k in ("id", "payment_hash", "state", "invoice_status")}

ev["balances_end"] = bal(); print("end", ev["balances_end"])
assert ev["balances_end"]["expert"]["local_ckb"] == ev["balances_start"]["expert"]["local_ckb"] + 3
assert ev["balances_end"]["asker"]["local_ckb"] == ev["balances_start"]["asker"]["local_ckb"] - 3
json.dump(ev, open("e2e-evidence.json", "w"), indent=1)
print("ALL PASS")
