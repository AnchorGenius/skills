# Cannibalization Intent Patterns and Resolution Reference

Use this reference after presenting all server-returned rows in server order. It helps classify competing URLs into concrete resolution paths without dropping or re-ranking server findings.

## 1. Evergreen URLs vs Dated or Yearly Clones

- **Signals:** Slugs containing years or dates (such as `/best-hoodies-2025/` vs `/best-hoodies-2026/`, `/christmas-2025/` vs `/christmas/`, `/compare/a-vs-b-2025/`, `/2026-vat-guide/`, or republished news URLs on the same event).
- **Tools:** Check `gsc_query` with `compare` `previous_year` and `align_weekdays` true, plus `gsc_report` with `type` indexing on each URL (stored inspections only).
- **Resolution:** Consolidate onto one undated, evergreen URL updated in place (put the year in the title and H1 when relevant, update visible dates and change notes on meaningful edits, and 301 redirect retired year URLs). Leaving old year URLs live splits equity and feeds stale dates or prices into AI answers.

## 2. Facet, Parameter, Variant, and Internal Search Leaks

- **Signals:** Competing URLs with `?color=`, `?size=`, `?sort=`, `?q=`, `/search/`, or thin multi-filter paths competing against a canonical category, product, or listing page.
- **Tools:** Check stored `gsc_report` (`type` indexing) for `google_canonical`, `user_canonical`, and `coverage_state`, and `page_report` `checks` for `title_duplicate` or `opening_repeated`.
- **Resolution (verify live tags manually):**
  - **Product variants:** Keep one canonical product URL with variant query parameters preselecting options and matching `ProductGroup` / `hasVariant` markup.
  - **Facet pages:** Keep a static, self-canonical, sitemapped facet URL only when both real search demand and meaningful inventory exist (for example, at least 5 items) with unique title, H1, intro, and Q&A. Otherwise canonicalize or unlink thin combinations, and return 404 for empty combinations.
  - **Internal search (`/search/?q=`):** Keep out of the index (`noindex` without a `robots.txt` block when de-indexing; block in `robots.txt` only when crawl budget is the urgent issue). Promote high-demand searches into curated, intro-bearing category or editorial collection pages instead of indexing search URLs.

## 3. Hub vs Spoke and Template Intent Collisions

Assign one distinct search intent per URL and cross-link bidirectionally rather than letting templates swallow each other:

| Vertical | Common Competing Pair | Clean Intent Boundary |
|---|---|---|
| Ecommerce | Category vs Facet vs Brand vs Buying Guide vs Product | Category = broad range; Facet = demand-backed attribute; Brand = retailer rationale + brand range; Buying Guide = question-led choosing; Product = single SKU |
| SaaS | Home vs Feature vs Solution vs Audience vs Docs | Home = brand + router; Feature = capability specs/limits; Solution = problem-led workflow; Audience (`/for/...`) = segment pitch; Docs = task steps/API |
| Publisher | Topic Hub vs Research Article vs How-to vs Review Roundup vs News | Hub = overview + curated "Start here" links; Article = test/research data; How-to = numbered procedure; Roundup = commercial "best X" picks; News = dated event + update log linking to explainers |
| Marketplace | Category vs Gift Guide vs Listing vs Seller Shop vs `/sell/` | Category = transactional browse; Gift Guide = evergreen editorial collection; Listing = single item; Shop = seller entity; `/sell/` = supply-side seller acquisition (separate from buyer categories and logged-in dashboards) |
| Local | Locations Hub vs Branch Page vs Menu vs Pre-order/Catering Service | Hub = city-wide comparison + hours; Branch = neighborhood + shop-only facts; Menu = browse items; Pre-order/Catering = dedicated consumer or B2B booking intent |
| Service | Service Page vs Pricing Page vs Expert Guide vs Adviser Profile vs About | Service = scope + inclusions/exclusions + starting price; Pricing = full comparison table + worked examples + terms; Guide = educational/YMYL reference with soft end link; Adviser = individual credentials; About = firm story/legal entity |

## 4. Location and Audience Doorway Duplicates

- **Signals:** Multiple `/locations/<area>/`, `/offices/<city>/`, or `/for/<segment>/` URLs competing for the same head query, especially when `page_report` flags `title_duplicate`, `description_duplicate`, `opening_repeated`, or `data.closer_page`.
- **Resolution:**
  - If the pages only swap city or segment nouns with no distinct presence or workflow, consolidate into one stronger hub or service page (doorway spam risk).
  - For real staffed offices or branches, keep one URL per physical location with genuinely unique local facts (staff, local rules, hours, events, reviews) and link to canonical service and pricing pages instead of cloning full service copy or tables.
  - Note manual check: virtual offices and fully remote firms have stricter Google Business Profile rules than organic city pages.

## 5. Closed Locations, Sold-Out Items, and Old Slugs

- **Signals:** A renamed slug, discontinued listing, or closed branch competing with the current URL.
- **Tools:** Check `page_report` (`meta.page_state`) and stored `gsc_report` (`type` indexing: `verdict`, `coverage_state`) for soft 404 or redirect state.
- **Resolution (verify HTTP status manually):** Keep temporarily sold-out products/listings live at 200 with clear stock wording and similar-item links; 301 redirect old slugs or permanently discontinued items with a close equivalent, or return 404/410 when permanently gone. Closed physical branches need an explanatory page or redirect plus a permanently closed business profile, never a thin 200 error page.

## 6. Multi-Market and Locale Overlap

- **Signals:** Two language or country URLs (such as `/en-us/` and `/en-gb/`) swapping impressions for the same query in `gsc_query` (group or filter by `country`, using ISO3 codes such as `USA` or `GBR`).
- **Resolution (verify manually):** Confirm reciprocal + self-referencing `hreflang` tags AND explicit market, currency, and delivery/service area stated in visible page text so AI answers do not mix markets.
