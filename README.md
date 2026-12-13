# AskVault — paid questions, escrowed on Fiber hold invoices

Ask a paid question. Your CKB locks in a Fiber **hold invoice**; the expert is
paid only after answering. No answer by the deadline → the escrow is cancelled
and you are refunded. Built for the Fiber Network Product Hackathon
("Show Me the Use Case"), Pudge testnet, zero real money.

Hosted demo (simulated node, labelled): https://zhanghaozhi001.github.io/askvault-fiber/ · Repo: https://github.com/ZhangHaozhi001/askvault-fiber

Judge quick path: open the demo, create escrow → pay (HELD) → answer (Paid) → second question with 30s deadline → auto-refund. Offline boundary tests: `python3 test_offline.py` (mock RPC, 14 checks).

## Round-2 features

- **Answer visibility**: asker picks public (expert showcase) or private (asker + expert only; public view masks the answer, escrow receipt stays public).
- **Notifications**: both sides notified on ask/pay/answer/refund (simulated in-page feed; server records them in state).
- **Expert page**: profile card with topics, answered count, shareable slug.
- **3% platform fee**: only on settled answers (expert nets 97%); refunds free. Hosted demo splits balances; local server records the fee ledger (on-chain settle moves the full price to the expert node — production would split the invoice or add a second payment).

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

Prereqs: two fnn nodes with a ready channel between them (asker RPC
`127.0.0.1:8227`, expert RPC `127.0.0.1:8237`; override with `ASKER_RPC` /
`EXPERT_RPC`).

```bash
python3 server.py            # http://127.0.0.1:8791
python3 e2e_test.py          # settle / cancel / deadline-refund / expiry proof
```

No dependencies beyond Python 3 stdlib.

## Flow

1. Asker posts a question + price + answer deadline → server creates a hold
   invoice on the expert node, keeps the preimage.
2. Asker pays → invoice `Received`, funds locked in the channel TLC, both
   sides see the escrow receipt (payment hash + TLC balances).
3. Expert answers → server settles with the preimage → `Paid`, answer unlocks.
4. Deadline passes unanswered → `cancel_invoice` → (once held, the asker cannot unilaterally cancel; only the deadline refunds)
   `Cancelled`, asker refunded in full, fee 0 on the direct channel.
5. Unpaid invoices expire on their own (`Expired`).

Evidence: `e2e-evidence.json` (payment hashes + balance deltas),
`e2e.log` (full run). Channel funding tx
`0xff6c639ead25f927900817a6b81fecc723d741155a04a275f3971e05bfa4a2b4`
(committed, block 23,373,894).

Hosted demo (simulated node, labelled on-page; real evidence embedded):
https://zhanghaozhi001.github.io/askvault-fiber/
Repo: https://github.com/ZhangHaozhi001/askvault-fiber
Demo video script + rendered caption cut: video/SCRIPT.md, video/askvault-demo-v3.mp4
