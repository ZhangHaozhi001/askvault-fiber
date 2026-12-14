#!/usr/bin/env python3
"""AskVault — paid-question escrow on Fiber hold invoices (Pudge testnet).

Trust model (stated plainly): the platform server holds the payment preimage.
The asker pays a hold invoice issued by the expert-side Fiber node; funds sit
in the TLC (invoice status Received) until the platform settles on answer
submission or cancels on deadline/refund. This is platform escrow, not a
trustless atomic swap. All amounts are testnet CKB, zero real money.
"""
import hashlib, json, os, secrets, threading, time, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ASKER_RPC = os.environ.get("ASKER_RPC", "http://127.0.0.1:8227")   # node A (asker demo wallet)
EXPERT_RPC = os.environ.get("EXPERT_RPC", "http://127.0.0.1:8237") # node B (expert)
CKB = 100_000_000
DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data.json")
LOCK = threading.Lock()

def rpc(url, method, params=None):
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method,
                       "params": [params] if params is not None else []}).encode()
    req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        d = json.loads(r.read())
    if "error" in d:
        raise RuntimeError(f"{method}: {d['error']}")
    return d["result"]

def load():
    if os.path.exists(DATA):
        return json.load(open(DATA))
    return {"questions": []}

def save(db):
    tmp = DATA + ".tmp"
    json.dump(db, open(tmp, "w"), indent=1, ensure_ascii=False)
    os.replace(tmp, DATA)

def balances():
    out = {}
    for name, url in (("asker", ASKER_RPC), ("expert", EXPERT_RPC)):
        ch = rpc(url, "list_channels", {}).get("channels", [])
        c = ch[0] if ch else {}
        out[name] = {
            "local_ckb": int(c.get("local_balance", "0x0"), 16) / CKB,
            "offered_tlc_ckb": int(c.get("offered_tlc_balance", "0x0"), 16) / CKB,
            "received_tlc_ckb": int(c.get("received_tlc_balance", "0x0"), 16) / CKB,
            "channel_state": (c.get("state") or {}).get("state_name"),
            "channel_id": c.get("channel_id"),
        }
    return out

def invoice_status(ph):
    return rpc(EXPERT_RPC, "get_invoice", {"payment_hash": ph}).get("status")

def refresh(q, db=None):
    """Sync local state with the Fiber invoice; enforce answer deadline."""
    if q["state"] in ("answered", "refunded", "expired"):
        return q
    try:
        st = invoice_status(q["payment_hash"])
    except Exception as e:
        q["sync_error"] = str(e)
        q["last_sync_ok"] = False
        return q
    q.pop("sync_error", None)
    q["last_sync_ok"] = True
    q["invoice_status"] = st
    if st == "Received" and q["state"] in ("open", "held"):
        q["state"] = "held"
        q["held_at"] = q.get("held_at") or int(time.time())
    if st == "Paid":
        q["state"] = "answered"
        if q.get("pending_answer") and not q.get("answer"):
            q["answer"] = q.pop("pending_answer")
            q["answered_ts"] = q.get("answered_ts") or int(time.time())
    elif st == "Cancelled":
        q["state"] = "refunded"
    elif st == "Expired":
        if q["state"] != "expired" and db is not None:
            notify(db, "asker", "Unpaid invoice expired; nothing was charged")
        q["state"] = "expired"
    # deadline enforcement: held past deadline -> platform cancels (refund)
    if q["state"] == "held" and time.time() > q["deadline_ts"]:
        try:
            rpc(EXPERT_RPC, "cancel_invoice", {"payment_hash": q["payment_hash"]})
            q["state"] = "refunded"
            q["refund_reason"] = "answer deadline passed, platform auto-cancel"
            if db is not None:
                notify(db, "asker", "Deadline passed unanswered - auto-refunded in full, no fee")
                notify(db, "expert", "Held question expired unanswered; escrow refunded")
            q["invoice_status"] = invoice_status(q["payment_hash"])
        except Exception as e:
            q["sync_error"] = f"auto-cancel: {e}"
    return q

FEE_RATE = 0.03  # platform fee on settled answers only; refunds are free

def notify(db, who, msg):
    db.setdefault("notifications", []).append(
        {"who": who, "msg": msg, "ts": int(time.time())})

def public(q, viewer="asker"):
    out = {k: v for k, v in q.items() if k not in ("preimage", "pending_answer")}
    out["answer_pending_settlement"] = bool(q.get("pending_answer"))
    if out.get("visibility") == "private" and viewer == "public" and out.get("answer"):
        out["answer"] = None
        out["answer_hidden"] = ("private answer hidden in public view "
                                "(simulated visibility, no auth/confidentiality in this demo)")
    return out

def expert_profile(db):
    answered = [q for q in db["questions"] if q["state"] == "answered"]
    return {"handle": "@fiber-expert", "topics": ["Fiber channels", "hold invoices", "CKB payments"],
            "answered_count": len(answered),
            "platform_fees_ckb": round(sum(q.get("fee_ckb", 0) for q in answered), 4),
            "fee_rate": FEE_RATE, "refund_fee": 0, "slug": "@fiber-expert (demo placeholder, not a live shareable URL yet)"}

class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def send_json(self, obj, code=200):
        b = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def body(self):
        n = int(self.headers.get("Content-Length") or 0)
        if n < 0 or n > 65536:
            raise RuntimeError("request body too large (max 65536 bytes)")
        d = json.loads(self.rfile.read(n) or b"{}")
        if not isinstance(d, dict):
            raise RuntimeError("JSON object required")
        return d

    def do_GET(self):
        if self.path in ("/", "/index.html", "/local.html", "/sim.html"):
            fname = "index.html" if self.path == "/sim.html" else "local.html"
            p = os.path.join(os.path.dirname(os.path.abspath(__file__)), fname)
            b = open(p, "rb").read()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(b)))
            self.end_headers()
            self.wfile.write(b)
        elif self.path.startswith("/api/state"):
            with LOCK:
                db = load()
                for q in db["questions"]:
                    refresh(q, db)
                save(db)
                viewer = "asker" if "viewer=asker" in self.path else "public"  # private answers masked by default
                self.send_json({"questions": [public(q, viewer) for q in db["questions"]],
                                "balances": balances(), "now": int(time.time()),
                                "expert_profile": expert_profile(db),
                                "visibility_note": "private = simulated visibility only (display filter, no auth/confidentiality in this demo)",
                                "notifications": db.get("notifications", [])[-20:]})
        else:
            self.send_json({"error": "not found"}, 404)

    def do_POST(self):
        try:
            d = self.body()
            with LOCK:
                db = load()
                if self.path == "/api/ask":
                    if not str(d.get("question", "")).strip():
                        raise RuntimeError("question required")
                    if len(str(d["question"])) > 500:
                        raise RuntimeError("question too long (max 500 chars)")
                    visibility = d.get("visibility", "public")
                    if visibility not in ("public", "private"):
                        raise RuntimeError("visibility must be public or private")
                    price = float(d.get("price_ckb", 3))
                    if not (0 < price <= 100000):
                        raise RuntimeError("price_ckb out of range")
                    deadline_s = int(d.get("deadline_s", 72 * 3600))
                    invoice_expiry_s = int(d.get("invoice_expiry_s", 3600))
                    if not (1 <= deadline_s <= 7 * 24 * 3600):
                        raise RuntimeError("deadline_s out of range (1..604800)")
                    if not (1 <= invoice_expiry_s <= 7 * 24 * 3600):
                        raise RuntimeError("invoice_expiry_s out of range (1..604800)")
                    pre = secrets.token_bytes(32)
                    ph = "0x" + hashlib.sha256(pre).hexdigest()
                    inv = rpc(EXPERT_RPC, "new_invoice", {
                        "amount": hex(int(price * CKB)), "currency": "Fibt",
                        "payment_hash": ph, "hash_algorithm": "sha256",
                        "expiry": hex(invoice_expiry_s),
                        "description": "AskVault paid question escrow"})
                    q = {"id": secrets.token_hex(4), "asker": d.get("asker", "anon"),
                         "expert": d.get("expert", "expert"), "question": d["question"],
                         "price_ckb": price, "state": "open", "answer": None,
                         "payment_hash": ph, "preimage": "0x" + pre.hex(),
                         "invoice": inv["invoice_address"], "invoice_status": "Open",
                         "visibility": visibility,
                         "fee_ckb": round(price * FEE_RATE, 4),
                         "expert_net_ckb": round(price * (1 - FEE_RATE), 4),
                         "created_ts": int(time.time()),
                         "deadline_ts": int(time.time()) + deadline_s,
                         "balances_before": balances()}
                    db["questions"].append(q)
                    notify(db, "expert", f"New paid question: {price} CKB escrow invoice created")
                    save(db)
                    self.send_json(public(q))
                elif self.path in ("/api/pay", "/api/answer", "/api/cancel"):
                    q = next((x for x in db["questions"] if x["id"] == d.get("id")), None)
                    if q is None:
                        raise RuntimeError("unknown question id")
                    refresh(q, db)
                    if self.path == "/api/pay":
                        if q["state"] != "open":
                            raise RuntimeError(f"cannot pay in state {q['state']}")
                        pay = rpc(ASKER_RPC, "send_payment", {"invoice": q["invoice"]})
                        q["payment"] = pay
                        notify(db, "expert", "Escrow funded and held - answer before the deadline")
                        notify(db, "asker", "Payment locked in escrow; auto-refund if unanswered")
                        for _ in range(40):
                            refresh(q, db)
                            if q["state"] == "held":
                                break
                            time.sleep(1.5)
                    elif self.path == "/api/answer":
                        if q["state"] != "held":
                            raise RuntimeError(f"cannot answer in state {q['state']}")
                        if not str(d.get("answer", "")).strip():
                            raise RuntimeError("answer required")
                        if len(str(d["answer"])) > 5000:
                            raise RuntimeError("answer too long (max 5000 chars)")
                        # P1: never settle on stale state or past the refund deadline
                        if not q.get("last_sync_ok"):
                            raise RuntimeError("invoice sync failed; settlement blocked, retry when node is reachable")
                        if time.time() > q["deadline_ts"]:
                            raise RuntimeError("answer deadline passed; escrow will auto-refund, settlement blocked")
                        # P0: persist answer + settlement intent BEFORE the
                        # irreversible settle RPC, so a lost RPC response can
                        # never leave a Paid invoice with a lost answer.
                        q["pending_answer"] = d["answer"]
                        q["settle_intent_ts"] = int(time.time())
                        save(db)
                        try:
                            rpc(EXPERT_RPC, "settle_invoice",
                                {"payment_hash": q["payment_hash"],
                                 "payment_preimage": q["preimage"]})
                        except Exception:
                            # Ambiguous outcome: reconcile idempotently. If the
                            # invoice is Paid, refresh() promotes the persisted
                            # pending answer; if still Received, the answer
                            # stays persisted and this call may be retried.
                            refresh(q, db)
                            save(db)
                            if q["state"] != "answered":
                                raise RuntimeError("settle outcome unconfirmed; answer persisted, retry to reconcile")
                        for _ in range(40):
                            refresh(q, db)
                            if q["state"] == "answered":
                                break
                            time.sleep(1.5)
                        try:
                            q["balances_after"] = balances()
                        except Exception as e:
                            q["balances_after_error"] = str(e)
                        # Fee accounting: settle moves the full price through the channel to the
                        # expert node in this demo; the 3% platform fee is recorded in
                        # the ledger (production: split invoice or second payment).
                        q["fee_ledger"] = {"fee_ckb": q.get("fee_ckb"),
                                           "expert_net_ckb": q.get("expert_net_ckb"),
                                           "settled_on_chain_ckb": q["price_ckb"]}
                        notify(db, "asker", "Answer submitted - escrow released")
                        notify(db, "expert", f"Settled via Fiber channel in full; 3% fee recorded in ledger, net {q.get('expert_net_ckb')} CKB")
                    else:  # cancel = refund
                        if q["state"] != "open":
                            raise RuntimeError("held escrow cannot be cancelled unilaterally; only the answer deadline refunds it")
                        rpc(EXPERT_RPC, "cancel_invoice", {"payment_hash": q["payment_hash"]})
                        q["refund_reason"] = d.get("reason", "cancelled before answer")
                        notify(db, "asker", "Escrow cancelled - full refund, no fee")
                        for _ in range(40):
                            refresh(q, db)
                            if q["state"] == "refunded":
                                break
                            time.sleep(1.5)
                        q["balances_after"] = balances()
                    save(db)
                    self.send_json(public(q))
                else:
                    self.send_json({"error": "not found"}, 404)
        except Exception as e:
            self.send_json({"error": str(e)}, 400)

def deadline_worker():
    """Resident worker: deadline auto-refund does not depend on page polls."""
    while True:
        time.sleep(5)
        try:
            with LOCK:
                db = load()
                for q in db["questions"]:
                    refresh(q, db)
                save(db)
        except Exception:
            pass

if __name__ == "__main__":
    threading.Thread(target=deadline_worker, daemon=True).start()
    port = int(os.environ.get("PORT", "8791"))
    print(f"AskVault on http://127.0.0.1:{port} asker={ASKER_RPC} expert={EXPERT_RPC}")
    ThreadingHTTPServer(("127.0.0.1", port), H).serve_forever()
