# AskVault — paid questions, escrowed on Fiber hold invoices

Ask a paid question. Your CKB locks in a Fiber **hold invoice**; the expert is
paid only after answering. No answer by the deadline → the escrow is cancelled
and you are refunded. Built for the Fiber Network Product Hackathon
("Show Me the Use Case"), Pudge testnet, zero real money.

Hosted demo (simulated node, labelled): https://zhanghaozhi001.github.io/askvault-fiber/ · Repo: https://github.com/ZhangHaozhi001/askvault-fiber

Judge quick path: open the demo, create escrow → pay (HELD) → answer (Paid) → second question with 30s deadline → auto-refund. Offline boundary tests: `python3 test_offline.py` (mock RPC, 34 checks).

**Submission video (live Fiber flow):** `askvault-demo-v5-live.mp4` (99s) shows a real run against two local fnn v0.10.1 nodes on Pudge testnet — held payment (invoice `Received`, 3 CKB locked in the TLC) → answer settlement (`Paid`, expert's Fiber channel balance +3 testnet CKB, 10→13) → second held payment → deadline cancellation (`Cancelled`, locked TLC unlocks back to asker, balances 187/13) — with invoice states and channel balances on screen, verified at the end by direct `get_invoice`/`get_payment` RPC. Captured 2026-12-13 18:46–18:47 CST; full hashes/balances in `live-evidence.json`, timestamped transcript in `live-run.log`, reproducible via `live_demo.py` (needs the live nodes + `server.py`). The older `askvault-demo-v3.mp4` is a labelled simulated screencast of the hosted UI and is superseded for submission.

## Round-2 features

- **Answer visibility (simulated)**: asker picks public (expert showcase) or private (public view masks the answer, escrow receipt stays public). This is a display filter only — there is no account/auth in this demo, so private answers are **not confidential** (anyone can request the asker view). Production needs authenticated question ownership.
- **Notifications**: both sides notified on ask/pay/answer/refund (simulated in-page feed; server records them in state).
- **Expert page**: profile card with topics and answered count; the `@fiber-expert` slug is a demo placeholder, not a live shareable URL yet.
- **3% platform fee**: only on settled answers (expert nets 97%); refunds free. Hosted demo splits balances; local server records the fee ledger (the channel settle moves the full price to the expert node's channel balance — production would split the invoice or add a second payment).

## What is real, what is mock (plainly)

Real, running against two live fnn v0.10.1 nodes on Pudge testnet:
- Hold invoice creation (`new_invoice` with `payment_hash` only), payment into
  the held state (invoice `Received`, funds locked in the TLC), settle on
  answer (`Paid`), cancel/refund (`Cancelled`), unpaid expiry (`Expired`).
- Channel balances move exactly by the question price; escrowed amounts show
  as offered/received TLC balances while held.
- Deadline enforcement: a held question past its answer deadline is
  auto-cancelled by the platform (refund). The protocol's own TLC expiry floor
  is ~160 minutes, so minute-level deadlines are enforced at the app layer.

Mock / simplified for the demo:
- Identity: one demo asker wallet (node A) and one expert node (node B),
  name fields only — no accounts, no auth.
- Trust model: the AskVault server holds the payment preimage and decides
  settle vs cancel. This is **platform escrow on Fiber rails**, not a
  trustless atomic swap. Production would need dispute rules and ideally
  threshold preimage custody (no single party can settle alone).
- Pricing in testnet CKB (no RUSD/fiat), no dispute flow. Notifications are an in-page simulated feed (production: email/Telegram/webhook); expert profile is a demo card with a slug link, no auth.

## Run it

Two paths, honestly separated:

**Quick path (60 seconds, simulated):** open the hosted demo above, or run
`node test_judge_path.js` / `python3 test_offline.py` (mock RPC). No nodes,
no funds, nothing real moves — it proves the state machine and UI only.

**Live path (real Pudge testnet):** you need two funded, connected `fnn`
nodes. This is prerequisite-heavy and cannot be done from a bare checkout in
ten minutes; the recipe we used:

1. Download `fnn` **v0.10.1** from the official Fiber releases
   (https://github.com/nervosnetwork/fiber/releases) and use the official
   testnet config template from that repo (Pudge testnet).
2. Run two instances with separate data dirs/keys: node A (asker) RPC
   `127.0.0.1:8227`, node B (expert) RPC `127.0.0.1:8237` (override with
   `ASKER_RPC` / `EXPERT_RPC`); bind RPC to localhost only.
3. Fund both node wallets with Pudge testnet CKB from the faucet
   (https://faucet.nervos.org — testnet only, zero real money); wait for the
   funding txs to commit.
4. Connect the peers and open a channel A→B (`open_channel` with B's pubkey
   and a funding amount, e.g. 200 CKB); wait until `list_channels` on both
   sides reports `ChannelReady` with local/remote balances. Readiness check:
   `list_channels` returns the channel and a non-zero local balance on A.
5. Then, in two terminals:

```bash
python3 server.py            # http://127.0.0.1:8791  (API-backed live page at /)
python3 e2e_test.py          # settle / cancel-before-pay / held-cancel-rejected /
                             # deadline-refund / expiry proof; writes e2e-evidence.json
```

Opening `http://127.0.0.1:8791/` serves `local.html`, which calls the live
`/api/*` endpoints — clicking through localhost exercises the real nodes.
The browser-only simulated page is `index.html` (served locally at
`/sim.html`, and on GitHub Pages). No dependencies beyond Python 3 stdlib.

## Flow

1. Asker posts a question + price + answer deadline → server creates a hold
   invoice on the expert node, keeps the preimage.
2. Asker pays → invoice `Received`, funds locked in the channel TLC, both
   sides see the escrow receipt (payment hash + TLC balances).
3. Expert answers → server settles with the preimage → `Paid`, answer unlocks.
4. Deadline passes unanswered → `cancel_invoice` → (once held, the asker cannot unilaterally cancel; only the deadline refunds)
   `Cancelled`, the locked amount unlocks back to the asker in full (cancellation of the held invoice, not a second payment), fee 0 on the direct channel.
5. Unpaid invoices expire on their own (`Expired`).

Evidence: `live-evidence.json` + `live-run.log` (2026-12-13 live video run:
settle payment_hash `0x3456783b00e4082af704b8f5ca2d098c70da06f7369dc99ab76f12b94b0357e6`
Paid/Success, deadline-refund payment_hash
`0x965a28adefe2cdb11e35b6c7baa63ff80e4012eec567ddbeecaee400a42d3a2f`
Cancelled/Failed, fee 0 on the direct channel, balances asker 190→187 /
expert 10→13 testnet CKB) and `e2e-evidence.json` (earlier four-path run; regenerate it with `python3 e2e_test.py` against your own
nodes — note the script asserts exact balance deltas, so run it on a fresh
channel state). Channel funding tx
`0xff6c639ead25f927900817a6b81fecc723d741155a04a275f3971e05bfa4a2b4`
(committed, block 23,373,894).

Hosted demo (simulated node, labelled on-page; real evidence embedded):
https://zhanghaozhi001.github.io/askvault-fiber/
Repo: https://github.com/ZhangHaozhi001/askvault-fiber
Demo video: `askvault-demo-v5-live.mp4` (live nodes, see above) with script/shot list in `SCRIPT.md`; `askvault-demo-v3.mp4` is the superseded simulated cut.
