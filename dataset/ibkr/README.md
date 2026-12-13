# Brokerage screenshot dataset (Interactive Brokers–style)

A new module for the same pipeline as `social_media/notion/`. It plugs into the same `runner.py` and the same `common/` annotation code, and exposes the same generator API: `STATES`, `MODALS`, `generate_data(page, sample_index, assets_dir)`, `apply_state(base, state)`.

The layout follows a professional brokerage client portal. That means a top nav, an account selector, symbol search, a market ticker, market-status and data-mode badges, an account summary bar, dense tables, an order ticket with a what-if margin preview, Level II depth, an option chain with greeks, and so on. The on-screen brand is fictional (`BRAND_NAME = 'Meridian Trader'` in `config.py`), and so is every account holder, company, ETF, bank and news source. Currency pairs, commodity futures, crypto assets and US Treasuries use their generic market names.

## Pages and states (18 × 7 = 126)
| Page | States |
|---|---|
| portfolio | overview, by_asset_class, by_currency, selected, account_menu, notification, cookie_banner |
| positions | all, filtered, sorted, selected, column_menu, side_peek, close_dialog |
| orders | working, filled, cancelled, selected, modify_panel, cancel_dialog, notification |
| order_ticket | limit_buy, stop_sell, bracket, option_order, preview_dialog, margin_warning, transmitted |
| trades | today, history, selected, filtered, date_menu, detail_panel, export_dialog |
| watchlist | default, custom, sorted, selected, column_menu, alert_panel, add_symbol_dialog |
| quote | overview, depth, time_sales, news, trade_panel, alert_dialog, notification |
| chart | intraday, daily, weekly, indicators, crosshair, indicator_menu, compare_panel |
| option_chain | chain, greeks, selected, strategy, expiry_menu, strategy_panel, order_dialog |
| account | summary, margin, cash, selected, details_panel, currency_dialog, notification |
| performance | summary, monthly, allocation, selected, period_menu, benchmark_panel, export_dialog |
| transfers | history, deposit, withdraw, selected, bank_panel, confirm_dialog, cancel_dialog |
| statements | activity, tax, selected, custom, format_menu, delivery_panel, generate_dialog |
| alerts | active, triggered, inactive, selected, alert_menu, new_alert_dialog, notification |
| scanner | top_gainers, top_losers, most_active, selected, scanner_menu, filter_panel, save_dialog |
| news | all, holdings, filtered, selected, source_menu, article_panel, notification |
| messages | inbox, unread, archived, selected, detail_panel, compose_dialog, empty |
| settings | profile, trading_permissions, market_data, selected, security_panel, save_dialog, signout_dialog |

Popup modes follow the Notion conventions: `modal` (the page behind is skipped for annotation), `menu`, `panel`, `peek`, `notification` and `cookie`. Every `data-class` comes from `common/classes.py`, and `data-semantic` keys are unique in every render.

## How a sample is built
`generators/world.py` simulates one account from the day it was funded until "now". Every page is a view of that one account (`generators/views.py`).

- **Market.** Prices follow a one-factor model: a market factor with volatility regimes and capped fat tails, plus each stock's beta, idiosyncratic noise and quarterly earnings jumps. That gives about 8% a year for the median benchmark, with realistic dispersion across samples. The universe holds 40 to 240 fictional stocks across 12 exchanges (US, LSE, XETRA, Euronext, SIX, TSE, SEHK, ASX, TSX), plus ETFs, FX pairs, futures, crypto and bonds. Each venue has the right tick sizes, lot sizes (TSE 100, SEHK board lots) and session hours with DST. Today's bar is built from an intraday path that stops at the current time.
- **Time.** "Now" falls in regular hours, pre-market, after hours, overnight or on a weekend. Market-status badges, which quotes have a today bar, whether orders can fill, and "Pre-submitted" orders all follow from it. Times show in the holder's own time zone.
- **Account.** There are six personas: passive, stock picker, active trader, options trader, global investor, and futures/FX. Account types are Cash, Reg T Margin and Portfolio Margin, and individual, joint, IRA, trust or corporate. The base currency comes from the holder's country.
- **History.** The simulation covers deposits (initial, recurring and ad hoc), withdrawals, trades with tiered or fixed commissions (including SEC/TAF fees on sells), dividends with ex/pay dates, country withholding tax, payments in lieu on shorts, monthly debit/credit interest, market data fees (waived above $30 of commissions), FX conversions before foreign buys in cash accounts, option expiry and assignment, and futures P&L.
- **Today.** Orders of 8 types and 4 TIFs are walked along the intraday path. A limit fills only when the bid or ask touches it. A stop triggers and slips, a trail tracks its high-water mark, and MOC orders fill at the close. Orders can be partly filled, user-cancelled, IOC-cancelled, rejected (insufficient funds, market order outside RTH, halted, price cap) or inactive (a bracket child waiting on its parent).
- **Locale.** Each account gets a number style (1,234.56 / 1.234,56 / 1'234.56 / 1 234,56), a date style, a 12 or 24 hour clock, and accounting parentheses for negatives. About 60% of East Asian holders see red for up and green for down.

## Consistency guarantees (checked by `validate_world.py`)
- Each position equals the net of its executions, and the average cost includes commissions.
- Cash in each currency equals the ledger plus the cash flows from executions.
- NLV = cash + long stock − short stock + options + bonds + crypto + futures unrealized P&L + accrued dividends + accrued interest. FX conversion uses the same rates the EUR.USD and other quotes show.
- Daily P&L = value now − value at the prior close − net cost of today's fills. Position rows add up to the summary bar.
- Every fill respects its order's limit and sits inside that day's range. A "Filled" order matches its execution quantities exactly. A working limit order is never marketable at the current price.
- Cash accounts never go negative and never hold shorts. Settled cash follows T+1 for stocks (T+2 before 28 May 2024).
- A triggered alert really crossed its level. The NLV history uses the same valuation run on every day, and returns are time-weighted (deposits excluded).

Margin follows simplified Reg T rules: 50% initial / 25% maintenance, 30% for shorts, 100% for penny stocks, naked short option formulas, covered calls at zero, futures per-contract maintenance, and Portfolio Margin scaled down. Buying power, available funds, excess liquidity, SMA, cushion and leverage are derived from these numbers. Quotes on exchanges without a market data subscription are marked "Delayed", and the Settings page lists those same subscriptions.

## Edge cases ("quirks")
By default, 35% of samples get 1 to 3 of these: tiny account, whale ($4M–60M), margin stress (Portfolio Margin plus a late market drop), many positions, a fresh account (empty states), a ±3–6% market day, a halted holding (banner, halted badges, rejected orders), delayed data only, long or Unicode holder names, penny stocks, options expiring today, a busy order day, and many currencies.

## Measured
- 300 accounts: 0 invariant violations (`python -m social_media.ibkr.validate_world --samples 300`).
- 30 samples × 126 page/states = 3,780 renders: no template errors, no duplicate `data-semantic` keys, no annotation classes outside the list, and 37,471 distinct text strings.
- The real `render_page` pipeline from `common/` was run on all 18 pages (laptop + small_mobile, light and dark) with 0 failures.

## Files
- `generators/lexicon.py`: vocabulary (names, fictional companies, exchanges, venues, news templates).
- `generators/market.py`: RNG, sessions/DST, formatting, ticks, Black-Scholes, implied-vol skew, expiries.
- `generators/world.py`: the account simulation (`build_world`).
- `generators/views.py`: page projections and popup specs. `generators/shared.py`: `STATES`, `MODALS`, `generate_data`, `apply_state`.
- `templates/`: `base.html` (chrome and CSS from theme tokens), `widgets.html` (table, quote header, depth, tabs, chips…), `surfaces.html` (one generic popup renderer), and one template per page. Charts are inline SVG.
- `renderers/runner.py`: the same as Notion's, with import paths switched to `ibkr`. There is one `*_renderer.py` and one `*_generator.py` wrapper per page.
- `validate_world.py`, `export_worlds.py` (ground truth as JSONL), `page_states.json`, `config.py`.

## Install and run
Copy the `ibkr/` folder next to `notion/` in `social_media/`, then run:
`python -m social_media.ibkr.renderers.runner --samples 50` (or `--page positions`).

Config knobs: `DATA_SEED`, `EDGE_CASE_RATE`, `MAX_ROWS`, `BRAND_NAME`, `BRAND_DOMAIN`.

## Notes and limits
- Simplifications: no exchange holidays outside the US, futures variation margin is not swept to cash daily, bond accrued interest is not modeled, and option assignment happens at expiry only.
- The account-selector entries for linked accounts other than the simulated one are labels only.
- Charts are annotated as `image` (`price_chart`, `nlv_chart`, `return_chart`). Change that in the templates if you'd rather use a different class.
