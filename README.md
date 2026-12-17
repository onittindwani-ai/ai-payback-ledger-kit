# AI Payback Ledger Kit

**One page that shows whether each AI tool you pay for is making money or wasting it.**

It is easy to pay for an AI tool nobody has checked. This kit helps you find every AI you pay for, then fill in a ledger with four columns for each one. At the end of each row you get a plain verdict: keep it, fix it for 30 days, or cancel it.

It is a free resource. It helps you check. It does not promise that you will make or save money.

What is inside: **1 ledger workbook** with 3 sheets (AI list, Ledger, Example) plus a matching CSV, **5 ready prompts**, a **60 row practice statement** with **8 AI charges** and an answer key, a calculator and a helper scanner, **4 short guides** and **33 tests**.

## Quick start in 3 steps

1. **Find every AI you pay for.** Export 12 months of card and expense statements and keep only the company name and the amount. Paste them into prompt 1 (`prompts/01-find-every-ai-charge.md`). Then send your team prompt 2's question: "What AI are you using that I didn't buy for you?" Give every AI one person responsible and one job in one sentence.
2. **Fill the ledger.** For each AI, use prompt 3 to estimate the fix time with the person who uses it, then prompt 4 (or `ledger/ai-payback-ledger.xlsx`) to fill the four columns.
3. **Act on the verdict.** Net above zero: keep it and double down. Net below zero: fix it for 30 days with prompt 5. The 1 rule: after 30 days, if the net is still below zero, cancel it, no exceptions.

To see how it works first, run `python3 tools/ledger_calc.py --example`. You never install anything: the tools use only what Python already has.

## Paste this into your AI assistant

Open this folder in Claude Code (also works in Codex, Cursor or Google Antigravity), then paste:

```text
Set up the AI Payback Ledger Kit for my business. Read README.md first. Run the tests with python3 -m unittest discover -s tests and tell me the result. Run python3 tools/ledger_calc.py --example and tell me if the net is 70 dollars a month. Then help me, one question at a time, to find every AI tool my company pays for, using the prompts in the prompts folder. Only work with the company name and the amount for each charge. Never ask me for card numbers, passwords or keys. Never guess a number: if a number is missing, ask me, and if you don't know, say "I don't know".
```

The same text is in `QUICK-START-PROMPT.md`.

## What is inside

| Folder or file | What it is |
| --- | --- |
| `ledger/ai-payback-ledger.xlsx` | The workbook. Sheets: AI list, Ledger, Example. The Ledger sheet has working formulas and one cell for the hourly cost of time. |
| `ledger/ai-payback-ledger.csv` | The same ledger as a CSV, with the worked example row. |
| `prompts/` | 5 prompts: find every AI charge, ask your team, estimate fix time, fill the ledger, the 30 day fix plan. |
| `practice/practice-statement-60-rows.csv` | A made up 60 row card statement with 8 AI charges hidden in it. |
| `practice/answer-key.md` | Which rows are the 8 AI charges, the monthly total, and which ones are judgment calls. |
| `tools/ledger_calc.py` | Prints the four columns and the verdict for every tool in a CSV. `--example` prints the worked example. |
| `tools/find_ai_charges.py` | A simple helper that scans a statement for known AI names. It misses things. |
| `tools/build_workbook.py` | Rebuilds the workbook. You do not need it. |
| `docs/` | 4 guides: how the ledger works, the 3 wrong directions, privacy, honest limits. |
| `tests/` | 33 tests. Run `python3 -m unittest discover -s tests`. |

## The worked example

A tool costs $30 a month. Someone spends 5 hours a month fixing it at $40 an hour, which is $200 of time. So the true cost is $230. It took 10 hours off the team, which is $400. It caused 1 refund of $100. The net is 400 minus 230 minus 100, which is **$70 a month**, so keep it and double down.

## Try it on the practice statement

Every row and amount in `practice/practice-statement-60-rows.csv` is **made up for practice**. Paste the file into prompt 1, then compare with `practice/answer-key.md`. Two of the charges are tricky on purpose: a company that sells many things, and a name that does not look like AI.

## What you get when it works

- A list of every AI your company pays for, each with one person responsible and one job.
- A ledger with a true cost, an earned or saved figure, a mistakes cost and a net for each one.
- A clear verdict for each tool, and a date to check again.

## Honest limits

- Hours are estimates, not measurements.
- A statement scan can miss AI built into software you already pay for, and annual contracts. Ask your team and check renewal dates.
- This is a decision aid, not financial or tax advice.
- The survey mentioned in the video was run by the Harris Poll for Dataiku, a company that sells AI software, so treat its numbers as a rough signal. More in `docs/04-honest-limits.md`.

## Privacy

Only give an AI the company name and the amount for each charge. Remove card numbers, names and everything else. See `docs/03-privacy-and-what-to-paste.md`.

## Works offline

No accounts, no keys, no network. Python 3 only. Home page of this repo: https://github.com/onittindwani-ai/ai-payback-ledger-kit

MIT licence. See `LICENSE`.
