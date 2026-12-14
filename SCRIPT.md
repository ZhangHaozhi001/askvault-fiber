# AskVault demo video script (99s, v5 LIVE Fiber flow; v4 superseded 2026-12-15 for caption wording: channel balance, not on-chain; same live-run snapshots)

Format: `askvault-demo-v5-live.mp4` — 9 scenes rendered from timestamped
snapshots captured during a real run on 2026-12-13 18:46–18:47 CST against
two local fnn v0.10.1 nodes on Pudge testnet (direct channel, ChannelReady).
Every hash, invoice state and balance on screen is from that run; the full
record is `live-evidence.json` + `live-run.log`, reproducible with
`live_demo.py` against live nodes + `server.py`. This is the submission
video: it shows the Fiber-connected functionality the hosted (simulated)
interface cannot. The v3 simulated screencast and v4 caption cut are superseded.

| t | Visual (captured live output) | Caption |
|---|---|---|
| 0:00 | node_info both nodes, v0.10.1, pubkeys, chain_hash | Not the hosted simulation: two real Fiber nodes. |
| 0:11 | Channel balances asker 190 / expert 10 testnet CKB | API-backed local page reads live channel state. |
| 0:22 | Hold invoice created, state=open, payment_hash 0x3456783b... | Hold invoice on the expert node, payment_hash only. |
| 0:33 | HELD, invoice Received, offered/received TLC 3 CKB | Payment locked in the TLC; asker cannot pull it back. |
| 0:44 | ANSWERED, invoice Paid, asker 187 / expert 13 | Answer settles escrow, expert's Fiber channel balance +3 testnet CKB. |
| 0:55 | Second question HELD 2 CKB, 35s deadline, hash 0x965a28ad... | Same escrow, short deadline. Watch the locked TLC unlock itself. |
| 1:06 | DEADLINE auto-refund, invoice Cancelled | No answer: deadline worker cancels the invoice, the locked 2 CKB unlocks back to the asker (not a separate refund payment), fee 0. |
| 1:17 | TLC cleared, balances back to 187 / 13 | Locked 2 CKB released back exactly. |
| 1:28 | Direct RPC: Paid/Success, Cancelled/Failed, fee 0x0 | Verified on the nodes, bypassing the AskVault server. Trust model plainly: platform escrow, not a trustless swap. |

中文对照：本片为真节点实跑录制（非托管模拟界面）：双 fnn v0.10.1 节点、
3 CKB 付款 held 锁 TLC、回答 settle 到账、第二单 35 秒截止自动退款
Cancelled、TLC 清零、直连 RPC 复核 Paid/Success 与 Cancelled/Failed；
哈希与余额全在 live-evidence.json。信任模型明说平台托管 preimage。
