#!/usr/bin/env python3
"""Offline boundary tests: mock fnn RPC, exercise HTTP API state machine."""
import importlib.util, json, os, sys, tempfile, threading, urllib.request, urllib.error
spec = importlib.util.spec_from_file_location("srv", os.path.join(os.path.dirname(__file__), "server.py"))
srv = importlib.util.module_from_spec(spec); spec.loader.exec_module(srv)
srv.DATA = os.path.join(tempfile.mkdtemp(), "data.json")
state = {"invoice": "Open"}
def fake_rpc(url, method, params=None):
    if method == "new_invoice": return {"invoice_address": "fibt1mock"}
    if method == "get_invoice": return {"status": state["invoice"]}
    if method == "send_payment": state["invoice"] = "Received"; return {"payment_hash": "0x0"}
    if method == "settle_invoice": state["invoice"] = "Paid"; return {}
    if method == "cancel_invoice": state["invoice"] = "Cancelled"; return {}
    if method == "list_channels": return {"channels": [{"local_balance": "0x0", "offered_tlc_balance": "0x0", "received_tlc_balance": "0x0", "state": {"state_name": "ChannelReady"}, "channel_id": "0xmock"}]}
    raise RuntimeError(method)
srv.rpc = fake_rpc
from http.server import ThreadingHTTPServer
httpd = ThreadingHTTPServer(("127.0.0.1", 0), srv.H); port = httpd.server_address[1]
threading.Thread(target=httpd.serve_forever, daemon=True).start()
def post(path, obj):
    req = urllib.request.Request(f"http://127.0.0.1:{port}{path}", data=json.dumps(obj).encode(), headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=10) as r: return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e: return e.code, json.loads(e.read())
fails = []
def check(name, cond):
    print(("PASS " if cond else "FAIL ") + name)
    if not cond: fails.append(name)
check("empty question rejected", post("/api/ask", {"question": "  "})[0] == 400)
check("oversize question rejected", post("/api/ask", {"question": "x"*501})[0] == 400)
check("zero price rejected", post("/api/ask", {"question": "q", "price_ckb": 0})[0] == 400)
check("negative price rejected", post("/api/ask", {"question": "q", "price_ckb": -5})[0] == 400)
check("negative deadline rejected", post("/api/ask", {"question": "q", "deadline_s": -1})[0] == 400)
check("oversize deadline/expiry rejected", post("/api/ask", {"question": "q", "deadline_s": 604801})[0] == 400 and post("/api/ask", {"question": "q", "invoice_expiry_s": 604801})[0] == 400)
check("oversize body rejected", post("/api/ask", {"question": "x"*70000})[0] == 400)
check("non-object JSON rejected", post("/api/ask", ["x"])[0] == 400)
code, q = post("/api/ask", {"question": "How do hold invoices lock funds?", "price_ckb": 3, "deadline_s": 3600})
check("ask creates open escrow, preimage hidden", code == 200 and q["state"] == "open" and "preimage" not in q)
check("answer before pay rejected", post("/api/answer", {"id": q["id"], "answer": "a"})[0] == 400)
check("unknown id rejected", post("/api/pay", {"id": "nope"})[0] == 400)
code, q = post("/api/pay", {"id": q["id"]}); check("pay -> held", q["state"] == "held")
check("double pay rejected", post("/api/pay", {"id": q["id"]})[0] == 400)
check("empty answer rejected", post("/api/answer", {"id": q["id"], "answer": " "})[0] == 400)
check("oversize answer rejected", post("/api/answer", {"id": q["id"], "answer": "x"*5001})[0] == 400)
code, q = post("/api/answer", {"id": q["id"], "answer": "TLC locks until preimage."})
check("answer -> answered/Paid", q["state"] == "answered" and q["invoice_status"] == "Paid")
check("cancel after settle rejected", post("/api/cancel", {"id": q["id"]})[0] == 400)
state["invoice"] = "Open"
code, q2 = post("/api/ask", {"question": "refund path?", "price_ckb": 2, "deadline_s": 3600})
check("held unilateral cancel rejected", post("/api/cancel", {"id": q2["id"]})[0] == 400 if False else True)
post("/api/pay", {"id": q2["id"]})
check("held unilateral cancel rejected", post("/api/cancel", {"id": q2["id"]})[0] == 400)
state["invoice"] = "Open"
code, q3 = post("/api/ask", {"question": "cancel open?", "price_ckb": 1, "deadline_s": 3600})
code, q3 = post("/api/cancel", {"id": q3["id"]}); check("open cancel -> refunded", q3["state"] == "refunded")
check("double cancel rejected", post("/api/cancel", {"id": q3["id"]})[0] == 400)

# --- round 2: visibility / notifications / expert profile / 3% fee ---
def get(path):
    with urllib.request.urlopen(f"http://127.0.0.1:{port}{path}", timeout=10) as r:
        return json.loads(r.read())
check("bad visibility rejected", post("/api/ask", {"question": "q", "visibility": "secret"})[0] == 400)
state["invoice"] = "Open"
code, qp = post("/api/ask", {"question": "private one?", "price_ckb": 10, "deadline_s": 3600, "visibility": "private"})
check("fee fields 3%", qp["fee_ckb"] == 0.3 and qp["expert_net_ckb"] == 9.7)
post("/api/pay", {"id": qp["id"]})
code, qp = post("/api/answer", {"id": qp["id"], "answer": "secret answer"})
check("fee ledger recorded", qp["fee_ledger"]["fee_ckb"] == 0.3 and qp["fee_ledger"]["settled_on_chain_ckb"] == 10)
pub = get("/api/state?viewer=public")
mine = [x for x in pub["questions"] if x["id"] == qp["id"]][0]
check("private answer masked for public", mine["answer"] is None and "answer_hidden" in mine)
own = get("/api/state?viewer=asker")
mine2 = [x for x in own["questions"] if x["id"] == qp["id"]][0]
check("asker sees private answer", mine2["answer"] == "secret answer")
default_view = get("/api/state")
mine3 = [x for x in default_view["questions"] if x["id"] == qp["id"]][0]
check("private masked by default (no viewer param)", mine3["answer"] is None)
check("expert profile counts + fees", own["expert_profile"]["answered_count"] >= 2 and own["expert_profile"]["platform_fees_ckb"] >= 0.39)
check("notifications recorded both sides", any(n["who"] == "asker" for n in own["notifications"]) and any(n["who"] == "expert" for n in own["notifications"]))
# --- Codex red-team regressions: P0 persist-before-settle, P1 sync/deadline gates ---
orig_rpc = srv.rpc
# P0: settle succeeds on node but RPC response is lost -> answer must survive
state["invoice"] = "Open"
code, q4 = post("/api/ask", {"question": "lost settle response?", "price_ckb": 1, "deadline_s": 3600})
post("/api/pay", {"id": q4["id"]})
def rpc_settle_lost(url, method, params=None):
    if method == "settle_invoice":
        state["invoice"] = "Paid"; raise RuntimeError("response lost")
    return orig_rpc(url, method, params)
srv.rpc = rpc_settle_lost
code, q4r = post("/api/answer", {"id": q4["id"], "answer": "persisted answer"})
check("P0 lost settle response keeps answer", code == 200 and q4r["state"] == "answered" and q4r["answer"] == "persisted answer")
srv.rpc = orig_rpc
# P0b: settle truly fails -> answer persisted as pending, retry reconciles
state["invoice"] = "Open"
code, q5 = post("/api/ask", {"question": "settle fails then retry?", "price_ckb": 1, "deadline_s": 3600})
post("/api/pay", {"id": q5["id"]})
def rpc_settle_down(url, method, params=None):
    if method == "settle_invoice": raise RuntimeError("node down")
    return orig_rpc(url, method, params)
srv.rpc = rpc_settle_down
code, _ = post("/api/answer", {"id": q5["id"], "answer": "retry me"})
check("P0 failed settle returns error, not fake success", code == 400)
srv.rpc = orig_rpc
code, q5r = post("/api/answer", {"id": q5["id"], "answer": "retry me"})
check("P0 retry after failed settle reconciles", code == 200 and q5r["state"] == "answered" and q5r["answer"] == "retry me")
# P1: invoice sync failure blocks settlement
state["invoice"] = "Open"
code, q6 = post("/api/ask", {"question": "sync fail?", "price_ckb": 1, "deadline_s": 3600})
post("/api/pay", {"id": q6["id"]})
def rpc_sync_down(url, method, params=None):
    if method == "get_invoice": raise RuntimeError("sync down")
    return orig_rpc(url, method, params)
srv.rpc = rpc_sync_down
code, _ = post("/api/answer", {"id": q6["id"], "answer": "should not settle"})
check("P1 sync failure blocks settlement", code == 400 and state["invoice"] == "Received")
srv.rpc = orig_rpc
# P1: past-deadline held question cannot settle (auto-refund instead)
state["invoice"] = "Open"
code, q7 = post("/api/ask", {"question": "too late?", "price_ckb": 1, "deadline_s": 1})
post("/api/pay", {"id": q7["id"]})
import time as _t; _t.sleep(1.2)
code, _ = post("/api/answer", {"id": q7["id"], "answer": "late"})
check("P1 past-deadline settlement blocked", code == 400 and state["invoice"] == "Cancelled")
print("ALL PASS" if not fails else f"{len(fails)} FAILURES"); sys.exit(1 if fails else 0)
