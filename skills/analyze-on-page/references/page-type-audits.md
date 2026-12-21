# Manual Live-Page On-Page Checklists (Not Checked by `page_report`)

Always present these under a clear heading stating they are **not verified by `page_report`** and require manual or browser inspection. Never invent a pass/fail grade or numeric score from them.

## Universal Technical and AI-Search Checks (All Indexable Pages)

- **Raw HTML parity (SSR):** Verify via View Source (without executing JavaScript) that main copy, prices, stock, dates, bylines, tables, Q&As, tabs/accordions, pagination, and key links exist in initial HTML. Many live-fetching AI assistants read raw HTML without running JavaScript.
- **Passage clarity:** Keep qualifiers, conditions, exclusions, tax basis, and time zones right beside claims in visible text because AI systems retrieve passages independently of meta descriptions.
- **HTML facts over PDFs/images:** Put menus, pricing matrices, worked cost examples, shipping/hours tables, allergen tables, and code blocks in plain HTML (`<table>`, `<ol>`, text code), not PDF-only files or images.
- **Structured data parity (1:1 with visible HTML):** Match visible values exactly (`Organization`, `WebSite`, `BreadcrumbList`, `ProductGroup`/`Product`+`Offer`, `SoftwareApplication`+`Offer`, `LocalBusiness`, `Article`/`NewsArticle`, `ProfilePage`/`Person`). Google extracts schema as entities for AI features, while other AI platforms rely on visible HTML text.
- **Schema guardrails:**
  - Never add self-serving `Review` or `AggregateRating` markup on organization, category, facet, seller shop, or firm review pages (Google policy violation).
  - Keep `Product` markup on individual product/listing pages, not duplicated across category grids or editorial gift guides.
  - Treat `HowTo` markup (no Google rich results since 2023) and `FAQPage` markup (restricted to government/health sites) as optional; invest in visible HTML steps and Q&As.
- **Media & performance:** Descriptive alt text + explicit `width`/`height` + preload hero image + lazy-load only below the fold; video embeds need thumbnails, chapters, and HTML transcripts; Core Web Vitals targets (LCP <= 2.5 s, INP <= 200 ms, CLS <= 0.1).
- **Crawl & international hygiene:** Deliberate `robots.txt` and CDN/firewall separation of search bots (`Googlebot`, `Bingbot`, `OAI-SearchBot`, `PerplexityBot`) vs training controls (`GPTBot`, `Google-Extended`), keep key facts/schema outside `data-nosnippet`, no `llms.txt` reliance for Google, IndexNow where helpful, and reciprocal `hreflang` plus stated market/currency in visible page text.

## Page-Type Lenses

### Home Pages
- Clear category + audience + geography/scope in H1 and opening line (not a vague slogan).
- Plain HTML navigation and router links to main hubs/categories/services/locations/policies.
- Trust summary (delivery/returns, pricing/trial, credentials, seller verification, or founding facts) and third-party review link without self-serving review markup.
- `Organization` (or `NewsMediaOrganization` / `LocalBusiness`) + `WebSite` markup matching visible brand name.

### Category, Facet, and Collection Pages (Ecommerce & Marketplace)
- Short 2 to 3 sentence choosing intro (never push the product grid down with an SEO text wall).
- Only demand-backed facets with enough inventory (for example, at least 5 items) get static, self-canonical, sitemapped URLs with unique titles/intros; empty combinations return 404.
- Crawlable numbered pagination (`?page=2`) backing any "Load more" UI.
- Category review themes stay text-only (disclosing count and summary method; no review schema on listing pages). Marketplace sorting/ads labeled clearly.

### Product and Listing Pages (PDP / Marketplace Listing)
- Static base URL; variants preselected via query params (`?color=&size=`) under one canonical URL with `ProductGroup` + `hasVariant`; verify preselection loads cleanly in a private window.
- Price, tax status, stock in words (never color alone), delivery estimate, and returns summary visible in initial HTML before add-to-cart, matching structured data and merchant/product feeds 1:1.
- Keep temporarily sold-out URLs live with clear stock wording and alternatives; 301 or 404/410 permanently discontinued listings (sync `Offer.availability`).
- Specs table with units/SKU/GTIN, data-backed size chart, verified buyer reviews (positive + critical, no suppression), and marketplace trader vs private seller legal details where required.

### SaaS Commercial and Docs Pages (`/features/`, `/solutions/`, `/for/`, `/compare/`, `/integrations/`, `/pricing/`, `/customers/`, `/docs/`)
- **Feature:** Capability H1 in customer terms, answer-first summary, `<ol>` workflow, specs/limits/"not supported" HTML table, last-updated date + changelog.
- **Pricing:** Public crawlable HTML with starting price, tax basis, full comparison table, overage rules, worked monthly cost table (not JS-calculator-only), cancellation/refund terms, and `Offer` parity.
- **Comparison:** Evergreen URL (no year in slug), neutral H1, check date, "where competitor is stronger", like-for-like usage/tax pricing with sources.
- **Docs & Case Studies:** Public ungated HTML (no login wall or PDF-only case studies), exact product UI naming parity, text code blocks, troubleshooting, and FTC-compliant customer permission/method/incentive disclosures.

### Publisher Pages (Hub, Article, How-to, Review Roundup, News, Author)
- **Author & Bylines:** Single canonical `/authors/<slug>/` (`ProfilePage` + `Person` + `sameAs` external profiles) linked from every byline, plus expert reviewer where relevant, conflict-of-interest disclosure, and "Profile last reviewed" date.
- **Dates & Freshness:** Visible published + updated dates matching `datePublished`/`dateModified` (time zones + timestamped Updates/Corrections log on News); bump dates only on meaningful changes.
- **Proof & Disclosures:** Sample size, methodology, HTML results tables with subset labels ("3 of 12 tested"), "What we did not test" / "Who should not buy" / runner-ups, proximate affiliate disclosure + `rel="sponsored"`, and multi-seller links with price-check date.

### Local Business and Service Pages (Locations Hub, Office, Menu, Service, Seasonal, About, Reviews, Contact)
- **Locations & Offices:** SSR HTML store list + comparison/hours table (never JS-map-only); one URL per real staffed branch with unique local facts/staff/hours/reviews (no swapped-city doorway clones) and link to canonical service/pricing pages; exact NAP + `validFrom`/`validThrough` holiday hours parity with Google Business Profile, Bing Places, and Apple Business Connect.
- **Menus & Seasonal:** HTML menu tables (not PDF-only) with specific allergens, separated traces, dietary thresholds, and visible "Updated" date; evergreen seasonal URL updated in place with stale dates removed.
- **Service, Expert Guide, About, Reviews, Contact:** Explicit "Included / Not included" and "What we do not do"; YMYL guides use an evergreen slug with annualized title/form number, qualified author + reviewer, inline official primary sources, and a soft end link to the service; verifiable adviser register IDs and legal entity/insurance info; critical reviews with replies and zero self-serving review markup; plain-text NAP + accessible labeled forms/booking slots with time zone and privacy notice.

### Utility Pages (Cart, Checkout, Internal `/search/?q=`)
- Keep `noindex` while remaining crawlable and fast (never block `/search/` in `robots.txt` if you need Google to see `noindex` to de-index it).
- Plain non-JS GET search form, visible `<label>`s, `autocomplete`, `aria-describedby` errors, pre-pay total/terms, unambiguous pay button, and helpful no-results state (200 with `noindex`, never a soft 404 on an indexable page).
