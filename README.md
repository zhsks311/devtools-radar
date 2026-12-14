# ⚡ DevTools Radar — comparison teardowns with the arithmetic shown

A static, zero-dependency comparison site for developer tools. Every article treats a vendor's price
sheet as a **penalty table** — which usage does this meter punish — then shows the arithmetic at the
volume you will actually reach, and ends with a decision matrix.

## Pipeline

```
content/facts/{slug}.md        research leads (prices, limits, sources), not independent verification
        │
        │  omp --model claude-opus-5-5   (author)
        ▼
content/draft/{slug}.json      draft checked against official primary sources under the evidence policy
        │
        │  omp --model gpt-6.1-sol       (reviewer — never the author's model)
        ▼
content/review/{slug}.md       defect list: FACT / META / SLOP / LOGIC / RHYTHM / BORING / WEAK
        │
        │  omp --model <reviewer>        (reviser implements the review)
        ▼
content/final/{slug}.json  →  data/tools.json  →  build.py  →  dist/
```

`tools/lint_content.py` is a structural gate, not a fact checker: banned phrases, meta-text, body length, paragraph length, visual
anchor density, and the shape of `decision_matrix` / `cost_math` / `faqs`. A file that fails does not ship.

```bash
python3 tools/check.py               # final lint + deployment lint + tests + merge/build/output QA
# Publish preparation (local files only; does not push or deploy):
python3 content/merge.py             # refresh editorial fields, preserve all existing slugs/metadata
python3 build.py                     # validates actual input, staged render, removes stale generated pages
python3 tools/check_site.py          # local links, article set, sitemap, JSON-LD, unsafe markup
```

Python 3.11+ and the standard library are sufficient. Commands work from any working directory.
`tools/check.py` uses disposable copies for merge and build, so it does not modify `data/` or `dist/`.
GitHub Actions runs the same check on pushes and pull requests; it does not deploy.

`build.py --data PATH --output DIR --deals PATH --deals-en PATH` supports isolated builds.
Invalid/empty deployment input, duplicate or unsafe slugs, unresolved related articles, unsafe
external URLs, and corrupt/missing deal feeds fail before replacing the output. HTML text and
attributes are escaped, external links allow HTTP(S) only, and JSON-LD cannot close its script tag.

The output `.generated-files.json` tracks generated files. A successful build removes obsolete
owned pages but retains unmanaged assets; a failed validation/render leaves the previous output
intact. First-time migration recognizes legacy comparison pages by their generated page markers.
Do not hand-edit generated pages or place source files/symlinks inside the output directory.

Article dates and metadata are not refreshed just by running merge. New final articles require
complete deployment metadata either in the final JSON or an existing data entry; missing metadata
is an error. Removing a final file does not implicitly delete a published article. To intentionally
retire one, remove its final file and deployment entry and update related references together.


The writing standard itself lives outside this repo at `docs/tech-blog-writing-standard.md`
(four archetypes, hook formulas, the comparison ladder, anti-patterns, prompt contracts).

## Architecture

- `data/tools.json` — one object per comparison: product metadata, hook, sections (markdown subset),
  cost arithmetic, decision matrix, verdict, migration path, FAQs, sources.
- `build.py` — vanilla Python 3, no npm. Renders a markdown subset (headings, lists, tables, fenced
  code, blockquotes, bold, inline code) and emits TechArticle + FAQPage + BreadcrumbList JSON-LD.
- `dist/` — static output; published to the `gh-pages` branch.

## Verify before trusting a number

Each article carries `last_verified` and a `sources` list. Prices in this market move twice a year —
if a figure here disagrees with a vendor's price sheet, the price sheet wins.
# Deal collection and purchase eligibility

## Scheduled discovery, not automatic publication

`Check official deal feeds` runs at minute 17 every six hours (UTC 00:17,
06:17, 12:17, 18:17; Asia/Seoul 09:17, 15:17, 21:17, 03:17).
GitHub schedules are best-effort, can be delayed, and may be disabled by GitHub
on inactive public repositories. Check the Actions run history, not this document,
for actual execution. `workflow_dispatch` also permits an authorized manual run.

Only DealNews official RSS is enabled for external RSS collection. Its terms require
preserving content and links unchanged. The workflow publishes the original feed and
its separately attributed, unverified headlines under `/feeds/` on `gh-pages`, then
checks the public result against the saved status. It also retains an Actions artifact.
The workflow has `contents: write` for this feed publication; it does not promote
headlines into curated product cards, rewrite referral links, or update seller
verification timestamps. No paid API, added secret, login, or page scraping is used.

Other discovered sources have explicit disabled/review states in
`config/deal_sources.json`. Do not enable a source merely because it has an RSS URL.
Slickdeals/StackSocial forbid unapproved scraping, Woot needs approved API access,
SMZDM's feed returned 403, and OzBargain reuse permission remains under review.

The collector checks robots, waits two seconds, uses conditional HTTP headers when
available, caps response size at 2 MB, uses a 25-second timeout, rejects redirects,
DTD/entities and empty feeds, and stops on 401/403/429. It does not solve challenges,
change identity or try another access path. Source failures keep the last-success
metadata in the cache and produce a failed run rather than a fake successful update.

Artifacts are retained for seven days. The last XML and status are also cached and carried forward on HTTP 304. GitHub cache is best effort. Last-good published
products remain in Git and their actual price-check dates are never changed by a crawl.
Operators should review the original feeds, independently verify the actual merchant
URL, current price/currency, region, delivery, activation, tax, refund and coupon terms,
and then intentionally update curated `data/deals_en.json`. Keep source attribution.
Never copy product images without a usable permission basis. Archive superseded data.

## Country statements

`purchase_eligibility` separates confirmed destination evidence from unknown billing,
activation, payment and refund restrictions. Digital delivery, a USD/CNY price, an
English/Chinese interface or a source's country is NOT evidence of worldwide/local
purchase eligibility. No guessed country allowlists. China candidates remain unpublished
until a current mainland offer is independently verified.

## Validation

Run `python3 tools/check.py` before publication. For an authorized live feed check:
`python3 tools/collect_deal_feeds.py --output collection-output`.

## Unified multilingual catalogue

`site_i18n.py` renders the same curated Korean and international records in six languages.
English uses `/deals/`; `/ko/`, `/zh/`, `/ja/`, `/es/`, `/fr/` share the same catalogue.
Storefront country, confirmed delivery/activation country and category are independent filters; all three are combined and retained in the URL when changing language. Reset clears only the filters, and Back/Forward restores them.
`data/deal_localizations.json` contains the translated product summary and purchase caveats.
The expandable original source record is deliberately not translated or presented as new verification.
Korean records retain their historical prices; inclusion does not reverify availability.
Comparison articles remain English, with a clearly labeled original-language fallback and common navigation.

### Product-link registration gate

Product buttons must use the exact seller product detail URL, never search, category,
store homepage or a short/redirect link. Preserve the original URL in `link_original`
when correcting a record. `tools/product_links.py` recognizes reviewed seller-detail
routes and rejects search/redirect query parameters; add a new seller deliberately
with regression tests rather than treating arbitrary non-search paths as products.

For publication, each record needs `link_review.status=verified_detail`, the identical
`url`, a real ISO `checked_at`, `product_match=true`, and nonempty `evidence` describing
the observed model/variant. A URL pattern or HTTP 200 is **not** product verification.
Check the final redirected URL and product content manually, including variants and
country. When blocked, ambiguous, expired, redirected to search, or unverified, set
`status=held` and `reason`; all six language views retain the record but remove the
purchase button. Do not bypass access restrictions or fabricate product IDs.

The build/CI fails on unreviewed new records. Review metadata is a human evidence
attestation, not a live-stock guarantee; a later retailer redirect still requires a
fresh check. RSS collection remains staging-only and cannot publish unchecked cards.

### Country filter contract

`storefront_country` is an explicit editorial browsing classification (ISO country code or null).
It describes the observed country-specific store, never the seller’s headquarters or the
customer’s eligibility. Korean source listings, the DJI/Lenovo China stores and EB Games
Australia are classified separately; an international digital storefront is not assumed US.
Product category is independent: a Chinese keyboard is still `keyboard-mouse`, not `china`.

The destination selector uses every member of `purchase_eligibility.countries_confirmed`
only with dated delivery/activation evidence, a supported reviewed status, and a source URL.
Empty evidence stays unknown, including China storefront listings and Korean held records.
Unknown means not verified, not unavailable; an Australian delivery statement does not
establish New Zealand delivery, payment eligibility or worldwide activation. Country claims
with invalid codes, missing evidence or future check dates fail the build.

`python tools/check.py` executes the production filter JavaScript in Node across 3,240
combinations (six languages × storefront × destination × category), including held counts,
empty states, invalid queries, multi-country membership, reset, language links and history.
Python 3.11 remains sufficient for rendering; install Node 22+ for the JavaScript checks
(the test reports a skip if unavailable). CI explicitly installs Node and runs the full gate.


### Dated price evidence and navigation regressions

Product-link, seller-price, discount and SRP review timestamps must identify a real,
timezone-aware instant no later than the current UTC time. Missing, malformed and
future dates fail closed. A recorded price is not a live quote; old observations are
retained with their original date, never silently refreshed by a build. The catalogue
shows a readable UTC review time and makes the checkout limitation explicit.

A confirmed seller price requires an observation for that exact seller URL. An official
SRP comparison additionally requires a dated official source, matching product ID and
variant, matching currency and a lower checked seller price. The displayed percentage
is calculated from those amounts (rounded to two decimals), not copied from a status
label. An SRP comparison is not a historical-low or former-seller-price claim.

Each changed filter and reset adds one browser history entry. Back and Forward undo
and restore those choices; reload, restored pages and repeated unchanged selections
never add duplicate entries. Node regression checks exercise actual history traversal,
as well as the full country/storefront/category combination matrix.

### AliExpress affiliate support

Reviewed owner-issued promotion links can be attached separately from canonical
seller URLs without changing product, price or country evidence. Both product
anchors get `rel="sponsored"`, with a commission disclosure in all six languages.
Unverified promotion links are held; no tracking ID or product is invented.
No AliExpress links are activated in the supplied catalogue. See
[`docs/aliexpress-affiliate.md`](docs/aliexpress-affiliate.md) for activation,
validation, safe credential handling and official references.

### Discovery counts and destination navigation

The active catalogue can include explicitly labeled source-reported discoveries.
They are counted separately from products whose seller detail links were checked;
the existence of a constructed item URL is not link verification. Counts update
with every filter/search and empty copy is neutral. The destination-unverified
shortcut changes only the destination filter, retaining search/category/storefront
and browser history. It never places unknown destinations into a named country.
Regression checks include all six languages with the five real discovery records.

## Editorial evidence and historical content

Follow [the evidence policy](docs/editorial-evidence-policy.md) for new revisions. Generate fresh
write/review/revise prompts instead of replaying old article-specific instructions. Run
`python tools/check_editorial_evidence.py --slug <slug>` for the selected reviewed revision.
Legacy articles have not been automatically certified or removed; the general build currently
checks structure and regressions only. Passing CI is not proof of factual correctness.

### Complete comparison metadata

Comparison descriptions are reviewed, article-specific summaries in `article_metadata.py`
(or an explicit article `meta_description`), never character-sliced hooks. Description,
Open Graph and Twitter metadata use the same complete plain-text sentence. New articles
need a summary; the build rejects missing, overlong or visibly truncated text. The 60–180
character editorial budget is not a search-engine display guarantee. Output checks compare
all three fields exactly, and regressions independently corrupt description and OG fields.
These checks do not establish factual correctness, indexing, ranking or AI citation.

### DualSense product photograph

`assets/deals/dualsense-midnight-black.webp`: Chris Woodrich, [original photograph](https://commons.wikimedia.org/wiki/File:Playstation_5_DualSense_controller_in_Midnight_Black,_2026-02-07_(front).jpg), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Proportionally resized and WebP compressed; metadata omitted, no cropping. This derivative image is also CC BY-SA 4.0. The model/color match is illustrative, not an endorsement or a photograph of the seller’s specific unit. Attribution and license links appear on the product card.
