---
name: optimize-internal-links
description: Build and verify internal links pointing into one page of a website in AnchorGenius via link_report, link_plan, site_manage, and site_crawl_start. Use when the user wants more internal links to a page, asks which pages link to it or should link to it, wants to find orphan or under-linked pages, wants to adjust crawl scope, or wants to save or verify a link plan. Not for rewriting page copy (improve-content), checking competing pages (check-cannibalization), single-page head checks (analyze-on-page), or broad ranking triage (improve-page-ranking).
---

# Optimize internal links to one page

This skill gives the path of the AnchorGenius link tools. The server finds, scores and orders the link sources. You call the tools in order, report what they return and stop where the user must decide.

## Rules

- When a card comes with the result, the user already sees its rows. Do not repeat them. Answer in at most 3 sentences: the meaning and the one next step. Refer to a row by its place in the card.
- When no card shows, list every row in the order the result gives it. Never filter, drop or reorder the rows.
- The rows are already in the recommended order. The score is not the order: never sort the rows by score.
- Follow the `rank` field strictly (1, 2, 3, ...). Never swap rank 1 and rank 2 or reorder any row.
- Never rank the rows yourself, and never add a source page that the result does not name. Use the anchor text a row gives.
- Every result names its next tool in `next_step`. Follow it when it differs from this path.
- Every write (except `link_plan` with `action` verify) takes an `idempotency_key`: use a fresh key for each user action. The crawl start after the user's yes needs a new key, not the key of the quote.
- A paid step costs credits. Name the cost only in credits, as the quote gives it. Never start a paid step before the user says yes to its quote.
- Search Console data is the truth. Make no claim about rankings from other sources.
- Advise one edit to a page at a time. This never means to show fewer rows. Never suggest a new page, doorway city page, or thin fan-out page only to carry a link.

## The path

Start at the step the user is at. When the user names a page and a keyword, call `link_report` with `type` candidates directly. Omit `website` whenever the user says "my site" or has one website: never ask for the domain first, and call `sites_list` (with no arguments) only if a tool reports multiple websites or you must inspect an unknown crawl scope. For orphan pages or who links to a page, call `link_report` with `type` worklist directly; for crawl scope edits, call `site_manage` directly; after the user confirms a quote, call `site_crawl_start` directly with `quote_id`.

1. `sites_list` (no arguments, only when needed to pick among multiple websites or read an unknown crawl scope).
2. `site_manage` with the website: if the scope is too wide, propose `include_paths`, `exclude_paths`, or `skip_query_urls` (common noise to review: filter/sort/variant query parameters, internal `/search/`, cart/checkout, logged-in dashboards, and retired dated archives; keep crawlable pagination and hub, author, office, and policy paths when relevant). Call `site_manage` with `preview` true first and show how many pages it keeps. Save with a fresh `idempotency_key` only after the user agrees (whole lists replace all).
3. `pages_discover`: store the pages of the scope (default `source` `search_console`, or `sitemap`). It is free.
4. `site_crawl_start` with `dry_run` true: show the quote in credits and the number of pages. **Stop. Wait for the user's yes.**
5. After the yes: call `site_crawl_start` directly with the `quote_id` from the quote result in this conversation and a fresh `idempotency_key` (omit `website` unless the user named one; never ask the user for the domain). Never ask the user for the `quote_id`.
6. `get_operation` with the `operation_id`: wait `next_poll_ms` between calls. If a card shows the progress, do not poll.
7. `link_report` with `type` worklist:
   - Without `target_page` (optional `orphan_status`, `path_prefix_include`, `path_prefix_exclude`, `sort`): surface orphan or under-linked pages across the site (hubs, categories/facets, services/locations, pricing, case studies, author/adviser profiles, guides, and policy pages).
   - With `target_page` (no card; optional `source_path_prefix`, `placement`, `only` `sources`|`missing`|`aliases`|`dead`): see who links to the page now, with which anchor, which crawled pages do not, and `dead_pages` / `redirects_out_of_scope` warnings before pointing new links at a URL.
8. `link_report` with `type` candidates, `target_page`, and the keyword of the page (pass `exclude_source_paths` only when the user asks to exclude specific source paths before fetching; never pass `source_path_prefix` on `candidates`). If the user gave no keyword, ask for it.
9. Report the candidates by the rules above:
   - With a card: reply in at most 3 sentences total (meaning plus the one next step only). Do not list rows, page titles, anchor texts, or per-row warnings that the card already shows.
   - Without a card: list every row by `rank` (1, 2, 3, ...) in the order given, each with its source page, anchor text, and any inline row warning (such as `closer_target`) without moving rows or naming a later row before rank 1. Note `meta.target_protected` or `meta.say_to_user` after or without reordering.
   **Stop. Let the user pick.**
10. `link_plan` with `action` save: keep the rows the user picked (`keyword`, `target_page`, `source_page_id`, optional `anchor`, and a fresh `idempotency_key`). When guiding the edit:
    - Place plain server-rendered HTML links (not hover-only or JavaScript-only click widgets, which many AI assistants miss on raw HTML fetches).
    - Use the descriptive anchor text the row gives (avoid generic labels like "Learn more" or "Platform"; between sibling locations or guides, keep any natural differentiator the user wants while staying accurate). Never put `rel="sponsored"` on internal editorial links.
    - After the user adds a link, call `link_plan` with `action` implement (`suggestion_id`, optional `anchor`, fresh `idempotency_key`). `action` accept or dismiss decides a saved row; `action` verify checks the open link plan against the stored crawl (no `suggestion_id` or `idempotency_key` needed). `link_report` with `type` plan shows the saved plan.

## When to stop

- The quote is shown and the user has not said yes.
- The user has not picked a row.
- A result has `meta.status` not_ready, `meta.empty_reason` not_crawled, or a "Not ready yet" summary: pass on `meta.say_to_user` (or the summary) and follow `next_step`. An empty list then is not "no links".
- A target page is dead, closed, or a non-indexable utility page (such as cart, checkout, or internal search): confirm with the user before building links to it.
- An error names a permission or a balance: tell the user and follow its `next_step`.
