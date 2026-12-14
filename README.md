# MilestoneEscrow

An evidence-scored freelance escrow built as a GenLayer Intelligent
Contract. A client locks real GEN for one milestone, naming the worker and
the acceptance criteria up front. The worker submits a public evidence URL;
validators fetch that page, an LLM scores how completely the evidence
satisfies the criteria (0–100), and consensus is reached on the payout band
through GenLayer's comparative equivalence principle. Settlement is then
deterministic from the final score — no trusted arbiter, no manual release.

## Lifecycle

```
FUNDED --submit_work(worker)--> SUBMITTED --evaluate--> EVALUATED
EVALUATED --appeal(either party, new evidence)--> FINAL
EVALUATED --accept_evaluation(both parties)--> FINAL
FINAL --settle--> SETTLED          FUNDED --cancel_job(client)--> CANCELLED
```

- `create_job(worker, title, criteria)` *(payable)* — lock GEN in escrow
  (status `FUNDED`). Client and worker addresses are fixed here, before any
  evidence exists, so payouts can never be redirected later.
- `submit_work(job_id, evidence_url)` — worker only; attaches the public
  evidence page (status `SUBMITTED`).
- `evaluate(job_id)` — anyone; fetches the evidence, scores it against the
  criteria under validator consensus (status `EVALUATED`).
- `appeal(job_id, new_evidence_url)` — client or worker, exactly once;
  re-scores against fresh evidence and finalizes (status `FINAL`).
- `accept_evaluation(job_id)` — both parties accepting also finalizes.
- `settle(job_id)` — pays out deterministically from the final score:
  **≥80 → worker 100%**, **50–79 → worker score%, client refunded the
  rest**, **<50 → client refunded 100%** (status `SETTLED`).
- `cancel_job(job_id)` — client only, before work is submitted; full refund.
- `claim()` — pull a payout that could not be pushed (credited to an
  on-chain claimable balance instead of being lost).
- `get_job(job_id)` / `get_count()` / `get_claimable(address)` — read the
  full job state, score, band, reason and round history.

Roles are enforced from `gl.message.sender_address`, all inputs are
length-bounded, criteria/evidence/page content are treated strictly as data
in the prompt (never as instructions), and off-range LLM scores are rejected
instead of stored.

## Deployments

| Network | Contract | Deploy tx |
| --- | --- | --- |
| Studionet (61999) | `0x9745cB85FF5C6f5deD025c0438bC531856C842aE` | `0x735565cbc40c5869e28aa2cd6e21c376f8d2285c37431aeb1980ac2a5fcca6e1` |
| Studio Next (61997) | `0xB1A6C593B763Fd14489c1B11c935dAFe74f2192D` | `0x36ea18db0b5c159b515de3986486e3c9fbf0243713f74592529a03a3d510ade0` |

Explorers:
[Studionet](https://explorer-studio.genlayer.com/address/0x9745cB85FF5C6f5deD025c0438bC531856C842aE) ·
[Studio Next](https://explorer-studio-dev.genlayer.com/address/0xB1A6C593B763Fd14489c1B11c935dAFe74f2192D)

## Verified end-to-end run (Studionet, 2026-12-15)

Job #0: *"Write the VerdictLedger project README"* — 0.01 GEN escrowed,
five explicit acceptance criteria, evidence = the public README of
[exrezero/verdict-ledger](https://github.com/exrezero/verdict-ledger).

| Step | Tx | Result |
| --- | --- | --- |
| create_job (0.01 GEN locked) | `0xab8bc97c0f8b231bad95f2d5da99bcb6277e563c3de6eda27e355afdf30badf2` | `FUNDED` |
| submit_work (worker, raw README URL) | `0x435f8ab29611160b23fa5a7ef727e9f0befabcdb2f631a2d3ab1600ce21a9240` | `SUBMITTED` |
| evaluate | `0xd6853d8ea9db7bf7a8774c94ccae21263634c4b07c874704e774112d7a9b04a3` | `EVALUATED`, score 100 (FULL) |
| appeal (client, repo page evidence) | `0x4fd61408392e838727885fd0842abd783e9cce403908927d141050700b3b4c53` | `FINAL`, score 100 (FULL) |
| settle | `0x14a2ae8ec62062627aa96022d4d9e3643e022e3af5d23ed53103a901367714e4` | `SETTLED`, worker paid 0.01 GEN, refund 0 |

On-chain history: `funded -> submitted -> evaluated:100(FULL) ->
appealed:100(FULL) -> final -> settled:worker=10000000000000000,refund=0`.
The worker's Studionet balance increased by exactly 0.01 GEN after
settlement, confirming the escrow payout moved real (testnet) value.

## Source

- `milestone_escrow.py` — the Intelligent Contract (runner
  `py-genlayer:1jb45aa8ynh2a9c9xn3b7qqh8sm5q93hwfp7jqmwsfhh8jpz09h6`).
- `run.py` — deploy/call helper used for the runs above (genlayer-py).
