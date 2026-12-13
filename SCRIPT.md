# AskVault demo video script (target 75–90s)

Format: screen recording of hosted demo + terminal evidence, voiceover EN.
Rendered fallback: `askvault-demo.mp4` (caption slides, same script) — re-record
with live clicks before Q3 submission if time allows.

| t | Visual | Voiceover |
|---|---|---|
| 0:00 | Title card: AskVault | "AskVault — pay for an answer, escrowed on Fiber." |
| 0:05 | Problem: paid Q&A today = pay first, hope | "Paid Q&A today means pay first and hope. Experts answer first and hope. Somebody always trusts blindly." |
| 0:15 | Ask form: question, 5 CKB, deadline | "With AskVault you post a question, a price, and a deadline." |
| 0:22 | Create escrow invoice → payment_hash receipt | "The server creates a Fiber hold invoice on the expert's node and keeps the preimage." |
| 0:30 | Pay → state HELD, locked 5 CKB, invoice Received | "You pay, and the funds lock in the channel TLC. Neither side can touch them." |
| 0:40 | Expert answer → Paid, balances 196→191 / 4→9 (simulated page) | "The expert answers, the platform settles with the preimage, and only then is the expert paid." |
| 0:50 | Second question, 30s deadline, no answer → auto-refund Cancelled | "No answer by the deadline? The escrow cancels and the asker is refunded in full. Fee zero." |
| 1:00 | Evidence panel: 4 payment hashes, funding tx | "This is not a mock-up of the protocol: all four paths ran on Pudge testnet against two live fnn nodes. Hashes are on screen." |
| 1:10 | Trust model card | "Plainly: the platform holds the preimage — platform escrow on Fiber rails, not a trustless swap. Dispute rules and threshold preimages are the roadmap." |
| 1:20 | Close: hosted demo URL | "AskVault. The answer is the key that releases the money." |

中文对照（要点）：付费提问先付钱还是先回答总有一方盲信；AskVault 把钱锁进 Fiber hold invoice，回答才放款、超时全额退款零手续费；四条路径已在 Pudge 测试网双节点实跑，哈希见证据面板；信任模型明说平台托管 preimage，非无信任原子交换。
