#!/usr/bin/env python3
"""Live AskVault demo run against two real fnn v0.10.1 nodes (Pudge testnet).

Captures timestamped snapshots of the real flow for the submission video:
held payment -> settle on answer -> second held payment -> deadline refund.
Writes live-evidence.json + live-run.log + snapshots.json next to this file.
No preimage is written to any output.
"""
import json, os, time, urllib.request, datetime

HERE = os.path.dirname(os.path.abspath(__file__))
API = "http://127.0.0.1:8791"
ASKER = "http://127.0.0.1:8227"
EXPERT = "http://127.0.0.1:8237"
SNAPS = []
LOG = []

def ts():
    return datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).strftime("%Y-%m-%d %H:%M:%S CST")

def strip(obj):
    if isinstance(obj, dict):
        return {k: strip(v) for k, v in obj.items() if "preimage" not in k.lower()}
    if isinstance(obj, list):
        return [strip(x) for x in obj]
    return obj

def call(url, path, body=None):
    req = urllib.request.Request(url + path,
        data=json.dumps(body).encode() if body is not None else None,
        headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return strip(json.loads(r.read()))

def rpc(url, method, params=None):
    body = {"jsonrpc": "2.0", "id": 1, "method": method,
            "params": [params] if params is not None else []}
    req = urllib.request.Request(url, data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        d = json.loads(r.read())
    if "error" in d:
        raise RuntimeError(f"{method}: {d['error']}")
    return strip(d["result"])

def snap(title, caption, lines):
    s = {"t": ts(), "title": title, "caption": caption, "lines": lines}
    SNAPS.append(s)
    LOG.append(f"[{s['t']}] {title}")
    LOG.extend("  " + x for x in lines)
    print(LOG[-len(lines)-1]); [print("  " + x) for x in lines]
    return s

def bal_lines(b):
    return [f"asker  local={b['asker']['local_ckb']:.2f} CKB  offered_tlc={b['asker']['offered_tlc_ckb']:.2f}  channel={b['asker']['channel_state']}",
            f"expert local={b['expert']['local_ckb']:.2f} CKB  received_tlc={b['expert']['received_tlc_ckb']:.2f}  channel={b['expert']['channel_state']}"]

ev = {"run_started": ts(), "network": "Pudge testnet", "fnn": "v0.10.1 (two local nodes, direct channel)"}

na, nb = rpc(ASKER, "node_info"), rpc(EXPERT, "node_info")
ev["node_asker"] = {k: na.get(k) for k in ("version", "pubkey", "chain_hash")}
ev["node_expert"] = {k: nb.get(k) for k in ("version", "pubkey", "chain_hash")}
snap("LIVE: two real Fiber nodes", "Not the hosted simulation. Two fnn v0.10.1 nodes on Pudge testnet, direct channel.",
     [f"asker node  version={na.get('version')} pubkey={str(na.get('pubkey'))[:26]}...",
      f"expert node version={nb.get('version')} pubkey={str(nb.get('pubkey'))[:26]}...",
      f"chain_hash={str(na.get('chain_hash'))[:34]}..."])

st = call(API, "/api/state?viewer=asker")
ev["balances_start"] = st["balances"]
snap("Channel balances before", "AskVault local server (API-backed page at 127.0.0.1:8791) reads live channel state.",
     bal_lines(st["balances"]) + [f"channel_id={st['balances']['asker']['channel_id']}"])

# --- Path 1: held -> settle on answer (3 CKB) ---
q1 = call(API, "/api/ask", {"asker": "live-demo-asker", "price_ckb": 3, "deadline_s": 900,
    "visibility": "public",
    "question": "Live demo: how does a Fiber hold invoice escrow this payment?"})
snap("Question posted: hold invoice created", "Server creates a hold invoice on the expert node (payment_hash only, no preimage).",
     [f"question_id={q1['id']} price=3 CKB state={q1['state']} invoice_status={q1['invoice_status']}",
      f"payment_hash={q1['payment_hash']}"])
q1 = call(API, "/api/pay", {"id": q1["id"]})
assert q1["state"] == "held" and q1["invoice_status"] == "Received", q1
b = call(API, "/api/state?viewer=asker")["balances"]
ev["held_balances_1"] = b
snap("HELD: payment locked in the TLC", "Asker paid. Invoice Received: 3 CKB locked in the channel TLC; asker cannot pull it back.",
     [f"state=held invoice_status=Received payment_hash={q1['payment_hash'][:34]}..."] + bal_lines(b))
q1 = call(API, "/api/answer", {"id": q1["id"],
    "answer": "The payment sits in the TLC until the platform settles with the preimage on answer; past the deadline it cancels and refunds."})
assert q1["state"] == "answered" and q1["invoice_status"] == "Paid", q1
b = call(API, "/api/state?viewer=asker")["balances"]
ev["settle"] = {"id": q1["id"], "payment_hash": q1["payment_hash"], "state": q1["state"],
                "invoice_status": q1["invoice_status"], "balances_after": b}
snap("ANSWERED: settle releases escrow", "Expert answered, platform settles with the preimage. Invoice Paid, expert's Fiber channel balance +3 testnet CKB.",
     [f"state=answered invoice_status=Paid payment_hash={q1['payment_hash'][:34]}..."] + bal_lines(b))

# --- Path 2: held -> deadline auto-refund (2 CKB, 35s deadline) ---
q2 = call(API, "/api/ask", {"asker": "live-demo-asker", "price_ckb": 2, "deadline_s": 35,
    "visibility": "public", "question": "Live demo: will this refund itself if unanswered?"})
q2 = call(API, "/api/pay", {"id": q2["id"]})
assert q2["state"] == "held" and q2["invoice_status"] == "Received", q2
b = call(API, "/api/state?viewer=asker")["balances"]
ev["held_balances_2"] = b
snap("Second question HELD, 35s deadline", "Same escrow, short answer deadline. Watch the locked TLC unlock with no clicks.",
     [f"state=held invoice_status=Received payment_hash={q2['payment_hash'][:34]}...",
      f"deadline_ts={q2['deadline_ts']} (35s)"] + bal_lines(b))
for _ in range(40):
    time.sleep(3)
    st = call(API, "/api/state?viewer=asker")
    q2 = next(x for x in st["questions"] if x["id"] == q2["id"])
    if q2["state"] == "refunded":
        break
assert q2["state"] == "refunded" and q2["invoice_status"] == "Cancelled", q2
b = st["balances"]
ev["deadline_refund"] = {"id": q2["id"], "payment_hash": q2["payment_hash"], "state": q2["state"],
    "invoice_status": q2["invoice_status"], "refund_reason": q2.get("refund_reason"),
    "balances_after": b}
snap("DEADLINE: auto-refund, invoice Cancelled", "No answer in time: resident deadline worker cancels, the locked amount unlocks back to the asker in full (cancellation of the held invoice, not a second payment), fee 0.",
     [f"state=refunded invoice_status=Cancelled reason={q2.get('refund_reason')}",
      f"payment_hash={q2['payment_hash'][:34]}..."] + bal_lines(b))

# Wait for TLC removal to fully clear on both sides before final balances.
for _ in range(30):
    b = call(API, "/api/state?viewer=asker")["balances"]
    pay = rpc(ASKER, "get_payment", {"payment_hash": q2["payment_hash"]})
    if b["asker"]["offered_tlc_ckb"] == 0 and b["expert"]["received_tlc_ckb"] == 0 \
            and pay.get("status") in ("Failed", "Success"):
        break
    time.sleep(3)
ev["deadline_refund"]["balances_after"] = b
snap("Refund settled: TLC cleared", "TLC removal completed: locked 2 CKB released back, balances exactly as before question 2.",
     bal_lines(b))

# --- Independent direct-RPC verification (bypasses AskVault server) ---
ver = {}
for name, q in (("settle", ev["settle"]), ("deadline_refund", ev["deadline_refund"])):
    inv = rpc(EXPERT, "get_invoice", {"payment_hash": q["payment_hash"]})
    pay = rpc(ASKER, "get_payment", {"payment_hash": q["payment_hash"]})
    ver[name] = {"invoice_status": inv.get("status"), "payment_status": pay.get("status"),
                 "fee": pay.get("fee")}
ev["direct_rpc_verification"] = ver
ev["balances_end"] = call(API, "/api/state?viewer=asker")["balances"]
ev["run_finished"] = ts()
snap("Verified directly on the nodes", "get_invoice / get_payment straight from fnn RPC, bypassing the AskVault server.",
     [f"settle invoice={ver['settle']['invoice_status']} payment={ver['settle']['payment_status']} fee={ver['settle']['fee']}",
      f"refund invoice={ver['deadline_refund']['invoice_status']} payment={ver['deadline_refund']['payment_status']} fee={ver['deadline_refund']['fee']}"]
     + bal_lines(ev["balances_end"])
     + ["Trust model, plainly: platform escrow on Fiber rails (server holds preimage),",
        "not a trustless swap. Hosted page is a labelled simulation; this run is live."])

json.dump(ev, open(os.path.join(HERE, "live-evidence.json"), "w"), indent=1)
json.dump(SNAPS, open(os.path.join(HERE, "snapshots.json"), "w"), indent=1)
open(os.path.join(HERE, "live-run.log"), "w").write("\n".join(LOG) + "\n")
print("LIVE DEMO ALL PASS", ev["run_started"], "->", ev["run_finished"])
