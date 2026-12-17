# Answer key for the practice statement

Every company and amount in `practice-statement-60-rows.csv` is made up for practice. None of it is a real statement. The AI product names are real products, but the prices and dates here are invented.

The file has 60 charge rows. Row numbers below count the data rows, so row 1 is the first charge under the header line.

To keep the file short, each subscription appears once, at its most recent billing. On a real 12 month statement a monthly tool shows up 12 times.

## The 8 AI charges

| Row | Date | Company | Amount | How often | Monthly equivalent |
| --- | --- | --- | --- | --- | --- |
| 14 | 2026-03-14 | Jasper | 468.00 | yearly | 39.00 |
| 28 | 2026-06-02 | Gamma App | 180.00 | yearly | 15.00 |
| 49 | 2026-11-02 | OpenAI | 20.00 | monthly | 20.00 |
| 50 | 2026-11-04 | Anthropic | 20.00 | monthly | 20.00 |
| 54 | 2026-11-10 | Otter.ai | 16.99 | monthly | 16.99 |
| 56 | 2026-11-15 | Fireflies.ai | 10.00 | monthly | 10.00 |
| 58 | 2026-11-18 | Notion Labs | 10.00 | monthly | 10.00 |
| 60 | 2026-11-22 | Microsoft | 30.00 | monthly | 30.00 |

Total of the 8 charges as they appear on the statement: 754.99.
Monthly total, with the two yearly charges counted as one twelfth: 160.99.
(That is 20.00 + 20.00 + 16.99 + 10.00 + 10.00 + 30.00 + 39.00 + 15.00.)

## The tricky ones

- Row 60, Microsoft, and row 58, Notion Labs. These companies sell many things. The name alone does not say "AI". In this practice file they are the charges for an AI add-on to a plan, but you could only know that by checking what the charge is for. A good answer puts them in "Not sure", asks the team, and then confirms them. Counting them as AI only after that check is the right way.
- Row 28, Gamma App. The name does not look like AI at first. It is an AI tool for making slide decks.

## A judgment call that is NOT counted

- Row 51, Google Workspace, 12.00. Google also sells AI, so a scanner or an AI assistant may flag it. In this practice file it is counted as a normal office charge, not one of the 8. In real life, check with the team whether anyone uses AI features under it. If they do, it becomes a judgment call you make with them.

## What a good result looks like

The prompt should list all 8 charges (some in "Not sure" until you check), should not invent any amount, and should say it cannot tell how often a charge repeats when the rows do not show it.

The helper `tools/find_ai_charges.py` flags 9 rows on this file: the 8 above plus Google Workspace in its "maybe" list. It knows only a short list of names, so on a real statement it will miss things.
