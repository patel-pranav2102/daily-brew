# Part C - Daily Brew support tool

This implements the five Part C requirements on pages 6-7 of the assignment PDF. It is a Python 3.9+ command-line application with SQLite (the optional database bonus). No extra packages, API keys or LLM calls are needed.

## Step 1: Understand the data

`data/orders.csv` has exactly 1,000 fictional orders. `generate_data.py` preserves all four supplied order rows and adds 996 deterministic synthetic rows (seed 42). The original columns and values are retained; an additional `shipped_at` column records shipment time for generated dispatched orders. Order IDs and nonempty AWBs are unique. Customers have repeated orders, realistic-looking items/prices, pin codes and all four required statuses.

`data/tickets.csv` preserves both supplied tickets and adds five clearly synthetic examples: another open ticket for Asha, delivered and shipped examples, an unmatched customer, and a closed ticket. No phone number should be used to contact a real person; this is fictional demonstration data.

The PDF does not provide shipment dates for its seed rows. They remain blank, rather than treating `created_at` as dispatch time. DB10231 is shown in **UNKNOWN_SHIPMENT_DATES**, not falsely classified as delayed. Generated rows have known shipment dates, so the delayed flag can be demonstrated accurately. Timestamps without offsets are interpreted as Asia/Kolkata local time. Draft audit timestamps are UTC with a Z suffix.

To regenerate, choose a new folder; existing CSVs are protected:

```powershell
python -m part_c.generate_data --output part_c/data-new
```

## Step 2: Initialize once

Run from the repository root:

```powershell
python -m part_c.cli init
```

This imports the committed CSVs into `part_c/data/support.sqlite3`. The local database is ignored by Git. Reinitialization refuses to overwrite it, preserving edited drafts. For another dataset use a separate database:

```powershell
python -m part_c.cli --db part_c/data-new/support.sqlite3 init --data part_c/data-new
```

Use that same `--db` option before subsequent subcommands. Import is explicit: CSV edits are not automatically synchronized into an existing database.

## Step 3: Search by any required identifier

```powershell
python -m part_c.cli search 9876500011
python -m part_c.cli search DB10231
python -m part_c.cli search DL883201
```

All three return Asha's full order history: **DB10233 first, then DB10231**. Searching an older order's ID or AWB resolves its customer and retrieves all their orders, not just the matched order. Matches are exact, whitespace is trimmed, and order/AWB matching is case-sensitive. An unknown identifier returns zero matches. Each result shows status, items, total, creation time, shipment time and tracking details.

## Step 4: Review and edit ticket replies

```powershell
python -m part_c.cli tickets
python -m part_c.cli draft T501
```

Every open ticket shows the customer's newest order, original message, suggested reply and any saved edited draft. The latest order is selected by creation time, with order ID as a deterministic tie-breaker. Suggestions cover packed, shipped, delivered and returned statuses; missing orders get a request for an order number. Delivered records are not treated as proof the customer received the parcel. Returned records do not imply an approved refund. Suggestions do not invent delivery dates.

The `draft` command displays the current text. Type a replacement (multiple lines allowed), then `.end` on its own line to save it. Ctrl+C cancels. Alternatively:

```powershell
python -m part_c.cli draft T501 --text "Your order DB10233 is packed. Our support team can check for a shipment update."
python -m part_c.cli tickets
```

Edits persist in SQLite across runs. Copy the reviewed draft to your usual support channel when ready. This demo does **not** send messages, create courier requests, change order status or close tickets. The PDF's edit-before-sending workflow is supported by editable drafts and manual copy; there is no live messaging integration.

## Step 5: Inspect required flags

```powershell
python -m part_c.cli flags --as-of 2026-12-02T12:00:00
```

- **DELAYED_SHIPMENTS:** current status `shipped` and recorded `shipped_at` strictly earlier than the reference time minus seven days. Exactly seven days old, delivered, returned and packed orders are excluded.
- **MULTIPLE_OPEN_TICKETS:** customers with more than one open ticket. Asha (`9876500011`) has two; her closed ticket does not count. The tickets view also highlights this condition.
- **UNKNOWN_SHIPMENT_DATES:** shipped orders without a recorded dispatch time, requiring verification before assigning the delayed flag.

Without `--as-of`, the command uses current Asia/Kolkata time. The fixed example makes the fictional demo reproducible. It evaluates the current stored status, not a historical status timeline.

For structured output put `--json` before the command:

```powershell
python -m part_c.cli --json search DB10231
python -m part_c.cli --json tickets
python -m part_c.cli --json flags --as-of 2026-12-02T12:00:00
```

## Would search still be fast at 1 lakh orders?

SQLite is persisted, so CSV parsing/import happens once rather than on every search. The primary-key index resolves `order_id`; a partial unique B-tree index resolves nonempty `awb`. The composite index `(customer_phone, created_at DESC, order_id DESC)` retrieves a customer's orders already in newest-first order. Each lookup is approximately O(log N + K), where K is the number of returned orders, rather than an O(N) CSV scan. Phone numbers stay text so formatting/leading zeroes are not lost. All lookup values use bound SQL parameters.

These indexes should keep selective lookups practical at 100,000 orders, but no 100,000-row latency benchmark has been claimed. Rendering a customer with very many orders still takes O(K); add pagination if needed. `tickets(status, customer_phone)` supports open-ticket counts and `(status, shipped_at)` supports delayed-shipment filtering. The CLI currently prints all open tickets/flags; those views would also need pagination at larger scale. Query-plan tests verify use of the customer and AWB indexes.

## Tests and walkthrough

Verified on December 2, 2026: all 47 repository tests passed (39 existing Part B tests and eight Part C tests). After removing deprecated UTC timestamp calls, all eight Part C tests passed again with deprecation warnings treated as errors. CLI smoke checks verified all search types, six open-ticket views, an interactive multiline draft saved and reloaded in a temporary database, and the flags. At `2026-12-02T12:00:00`, the committed data yields 216 delayed shipments, one unknown shipment date and one customer with multiple open tickets. Part B saved-result reuse also passed without any API calls. The working database contains no smoke-test drafts.

```powershell
python -m unittest discover -s tests -v
```

Part C tests cover seed preservation, 1,000 unique rows, deterministic generation, all three search keys, newest-order suggestions, missing orders, strict seven-day boundaries, missing dispatch dates, closed-ticket exclusion, persistent draft edits, overwrite protection and index selection.

Suggested 90-second Part C segment for the PDF's overall five-minute video:

1. Show the supplied CSV rows and the 1,000-order dataset.
2. Search `DL883201`; show both Asha orders, newest first.
3. Show `tickets`; explain the latest-order reply and duplicate-ticket warning.
4. Edit T501, reopen the ticket list and show the saved draft.
5. Show flags using the fixed reference time; explain why the sample shipment date is unknown.
6. Point to the index explanation above. Reserve the rest of the overall video for Part B results and an actual AI mistake you verified.

Implementation files: `generate_data.py` generates CSVs; `store.py` imports/indexes/queries data and saves drafts; `cli.py` presents the workflow. This application is separate from Part B's chatbot; no live integration is claimed.
