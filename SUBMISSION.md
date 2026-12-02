# Submission kit — Base Stocks Maxxing

## Deadlines (two different dates on Base's pages; treat the earlier one as the real one)
- **Application form** (the only form linked from base.org/stocksmaxxing): *"Ends December 5, 2026, 11:59pm EST"* = **Sun 6 Dec 04:59 UTC = 10:29 IST**. Submit well before.
- The Official Rules and the page timeline say the Quest ends **12 Dec (UTC)** and ask for a public X post with a video demo tagging @buildonbase plus the form with the post link. If the form closes on 5 Dec, the post and video need to exist by then too.
- Out of scope per the form: projects that enable trading for US users. bell is read-only and its hook runs on Base Sepolia.

## Form answers (https://docs.google.com/forms/d/e/1FAIpQLSeS8uKavZzuH9-vB6bq3oaOsnxTDsrcLtekLBipzW-9x2A3HQ/viewform; needs a Google sign-in)

| Field | Answer |
|---|---|
| Project name | bell |
| Full name / email / X handle | yours: fill in |
| Describe your project (1–2 sentences) | bell is an opening auction for onchain stocks. Chainlink feeds for Coinbase tokenized stocks go dark for about 52 hours every weekend and jump when they wake in the 20:00 ET minute; bell measures that jump, forecasts it from the pool price, serves it to agents (MCP, CLI, HTTP) and includes a Uniswap v4 hook that auctions the reopen to liquidity providers. |
| Current stage | Live product (terminal live; hook live on Base Sepolia) |
| Does your project have a token? | No |
| Entry type | Build New (a token is optional) |
| Intended Base track | Programmable Stock Markets |
| Launch partners | None (no token, so the launchpads do not apply) |
| Most valuable support | Feedback from AMM and oracle teams on the hook design, and a Base review of how to bring the auction to mainnet. |
| Product or demo URL | https://bell.embarko.app |
| Why select you | See the paragraph below. |
| Share details with partners? | Your call (No is fine; there are no partners selected). |
| Read the Official Rules / accept conditions | Tick both only after reading https://www.base.org/stocksmaxxing/rules yourself. |

**Why select you (paste, edit the "built during" line to be true):**
> Tokenized stocks trade all weekend, but their Chainlink oracles stand still for about 52 hours and then jump on a schedule: 108 of 117 weekly reopens landed inside the 20:00 ET minute. bell turns that into a net-new market primitive: a measured, forecast and auctioned reopen. It has public research on 629 boundaries (code, data and a paper in the repo), a forward test that commits forecasts with a hash before each bell and scores them in public (including a first rehearsal that did not beat the baseline, which we publish), a Uniswap v4 hook run end to end on Base Sepolia with every transaction linked, and an agent surface that returns fair value, risk and liquidation estimates. Built during the quest period: [state exactly what, with dates, from the git history].

## Claims to use, and claims not to use
Use: 108 of 117 weekly reopens in the 20:00 minute (median 35 s). 629 boundaries, 2026-08-20 to 2026-11-20. Using the pool price **30 seconds before the bell**, forecast error is 74% lower than the frozen feed (CRPS 15.0 vs 58.0 bp). LP loss at bells $11.6k over 227 bells, median $11, mostly in the tail.
Do not use: a bare "74%" without the 30 s lead; any claim that the live forecast works. The one scored live run (25 Nov rehearsal, 44 min lead) scored 62.0 vs 59.1 bp for the frozen oracle. The 29 Nov weekly reopen was not forecast (GitHub Actions was not registered then); the next is 6 Dec 20:00 ET.
Do not imply Base, Coinbase, Chainlink or any partner endorses bell.

## Checklist
- [x] Hook run on Base Sepolia: 0xBA4c45F3e694868791E3560030aC9f54B3C46080, tx links in the README
- [x] Token and feed addresses verified against Base's Tokenized Stocks API (`pnpm --dir terminal verify:addresses`)
- [x] CI green on GitHub; forward-test workflow registered
- [ ] Record the demo (script below), about 90 s, 1080p, mouse visible
- [ ] Post on X with the video, tagging @buildonbase (draft below)
- [ ] Fill and submit the form with the post link, before 5 Dec 11:59pm EST
- [ ] Optional: Base Builder Codes; forward-test result after 6 Dec

## 90-second demo script
| Time | Screen | Say |
|---|---|---|
| 0:00 | Landing hero | "Tokenized stocks on Base trade all weekend. The prices they track don't. This is bell." |
| 0:08 | Terminal overview, week clock | "Every Coinbase stock feed on Base goes dark Friday night. Blue is silence." |
| 0:18 | KPI **Bells on time** | "I read every feed round since August. 108 of 117 weekly reopens land inside the 20:00 ET minute. The jump is on a timetable." |
| 0:30 | **Gap risk** calculator, type $10,000 | "So what does the next bell cost a holder? A typical swing and a bad case, from live data." |
| 0:42 | **Ledger** | "The pool price 30 seconds before the bell forecasts the reopen: 74% lower error than the frozen feed, out of sample, 629 events." |
| 0:55 | **Forward test** | "Backtests can be tuned, so forecasts are hashed and locked before each bell and scored in public. My first rehearsal did not beat the baseline, and the page says so." |
| 1:08 | **Auctions** + terminal with `forge test` | "BellHook detects the reopen onchain and sells the first rebalance to competing arbitrageurs. Run end to end on Base Sepolia, every transaction linked." |
| 1:20 | MCP in Claude: ask which stocks move most at the reopen | "And agents can ask: fair value, risk and liquidations over MCP." |
| 1:28 | Address | "bell.embarko.app. Built on Base." |

## X post (edit; keep the video attached and @buildonbase in the text)
> Tokenized stocks on Base trade 24/7. Their prices don't: 108 of 117 weekly oracle reopens land inside the 20:00 ET minute.
>
> bell measures that jump, forecasts it (74% lower error than the frozen feed using the pool price 30 s before the bell, 629 events, out of sample), and ships a Uniswap v4 hook that auctions the reopen. Live: https://bell.embarko.app
>
> @buildonbase #StocksMaxxing

Thread (optional): 1) week clock; 2) ledger; 3) $11.6k over 227 bells, median $11, the auction is tail insurance; 4) BellHook on Base Sepolia with tx links; 5) forward test, including the rehearsal that lost, and the repo link.
