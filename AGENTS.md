# AGENTS.md - Codex Red-Team Review Guide

This repository is AskVault, an entry for the CKB Fiber Network hackathon
(paid questions escrowed on Fiber hold invoices, Pudge testnet demo).
Submission (Q2/Q3) is pending; deadline 2026-12-19 07:59 CST.

## Your role: red-team reviewer (not builder)
Review like a hostile judge. Find problems before the real judges do.
Do NOT rewrite the project. Report findings ranked P0 / P1 / P2.

## Check specifically
1. **P0/P1 bugs**: escrow logic (hold invoice settle / cancel / timeout / expiry),
   balance reconciliation, race conditions, double-settle, stuck funds,
   error paths that lose money or deadlock a question.
2. **Rule / scoring risks**: anything that could violate hackathon rules or
   lose points - unclear Fiber usage, missing evidence, broken demo path,
   claims in README/demo that the code does not actually support.
3. **Claim vs reality gaps**: every claim in README.md and the hosted demo
   must match what the code does. Flag simulated/mocked parts that are not
   clearly labelled as simulated, and any overstated wording.
4. **Judge path**: can a judge clone, run, and verify the core loop in
   under 10 minutes from the README alone? Flag missing steps, dead links,
   unstated prerequisites.
5. **Security**: secrets in repo, unsafe defaults, injection, auth gaps.

## Output format
- P0: would break demo / lose funds / violate rules. Must fix before submit.
- P1: likely point loss or judge confusion. Should fix.
- P2: polish.
For each finding: file + line, what is wrong, why a judge would care,
and the smallest fix. If a category is clean, say so explicitly.


## OFFICIAL TASK RULES — READ BEFORE ANY REVIEW (anti-off-topic)

Before reviewing, you MUST read the official task pages and check this
project against them item by item. Do not review in a vacuum.

- Official announcement: https://talk.nervos.org/t/show-me-the-use-case-fiber-network-product-hackathon-announcement/11371
- CKBoost campaign / submission: https://ckboost.netlify.app/campaign/0x279c0e333974713deec12ddb210bb787ae07ae54b884cbc141d26fe9f03ca450
- Deadline: 2026-12-18 23:59 UTC (2026-12-19 07:59 CST), no extension.
- Prize pool $20,000 USD: 6500/4000/3000/2000/1000 + Commendation $500 x5 + Best Team $1,000 (solo entry forfeits team prize) + AI allowance up to $20.

Hard rules to verify against:
1. Must be a user-facing product ON Fiber Network; infrastructure-only is ineligible.
2. New projects only; repurposed/old projects ineligible.
3. Working functional demo required; proposal-only ineligible.
4. Must state clearly what is real vs mock/simulated. Code may stay private but must be shown to judges privately.
5. Public hosted product UI + video demo; Fiber functions that cannot run on hosted UI must be shown in video.
6. AI use allowed but unedited AI content scores low; entrant must be able to explain the code.
7. Deliverables: project summary, target audience / market research / PMF / acquisition, team, hosted product link, video demo, technical breakdown incl. how Fiber is used, roadmap & GTM, optional AI allowance claim.
8. Registration required before project submission (Quest 1 done; project-details and final-delivery quests follow).

Judging dimensions (product/market weighted): functional completeness,
user flow, relevance to Fiber/CKB, technical reliability, usability,
market viability, documentation quality, practical value, future potential.

For every review, explicitly answer:
- Is the project on-topic for this hackathon? Any off-topic drift?
- Which deliverable/rule items are missing or weak?
- Any claim in README/demo/video that conflicts with official rules or overstates real vs mock?
- Score each judging dimension and name the single biggest deduction risk.
