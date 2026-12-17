# How the ledger works

The ledger is one page. It has one row for each AI tool you pay for, and four columns. You fill it in once a month.

An AI tool here means software that writes, listens, summarizes, draws or answers questions using artificial intelligence.

## Before the columns: find every AI

1. Export 12 months of card and expense statements. Keep only the company name and the amount.
2. Ask an AI assistant to list every company on it that sells an AI tool (prompt 1).
3. Ask your team one question: "What AI are you using that I didn't buy for you?" (prompt 2).

Then give every AI one person responsible and one job in one sentence. If nobody is responsible for a tool, pause it until someone is.

## The four columns

**Column 1, true cost.** What you pay for the tool, plus the cost of the time someone spends checking and fixing its work. Ask the person who uses it to estimate one normal week and multiply by 4. Then multiply the hours by the hourly cost of their time.

**Column 2, earned or saved.** The hours of work it took off the team, times the same hourly cost. Or money you can point to, like a sale it helped close. Saved time counts only if that time went into other work.

**Column 3, mistakes cost.** What its mistakes cost on top, such as a refund you paid or a customer you lost. A rough number is fine.

**Column 4, net.** Column 2 minus Column 1 minus Column 3.

## The worked example

- The tool costs $30 a month.
- Someone spends 5 hours a month fixing it, at $40 an hour. That is $200 of time.
- Column 1, true cost: $30 + $200 = $230.
- The tool took 10 hours off the team. 10 x $40 = $400. That is Column 2.
- It caused 1 refund of $100. That is Column 3.
- Column 4, net: 400 minus 230 minus 100 = $70 a month.

Run it yourself: `python3 tools/ledger_calc.py --example`.

## The verdict

- Net above zero: keep it and double down. Give it more work.
- Net below zero: do not cancel yet. Fix what causes the mistakes, with clearer instructions or a narrower job, and give it 30 days (prompt 5).
- A net of exactly zero is treated like below zero, because the tool is not paying for the effort yet.

## The 1 rule

After 30 days, if the net is still below zero, cancel it. No exceptions, not even for the tool the team loves.

## Where to do it

- The workbook `ledger/ai-payback-ledger.xlsx` has the sheets AI list, Ledger and Example. Type in the yellow cells. The blue cells work themselves out in Excel, Numbers or Google Sheets.
- Or put your tools in `ledger/ai-payback-ledger.csv` and run `python3 tools/ledger_calc.py ledger/ai-payback-ledger.csv`. The first 9 columns are yours to fill in. The last 4 are shown for the example only, and the calculator ignores them.
- Or let prompt 4 do the arithmetic with you.
