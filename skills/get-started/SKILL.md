---
name: get-started
description: "Use this skill when the user asks about the SEO of their own websites in AnchorGenius: Search Console clicks, rankings, keywords, traffic drops, indexing, competing pages, page checks or internal links. It explains what AnchorGenius answers, what it lacks, the first steps for a new user and which tool answers which question."
---

# Get started with AnchorGenius

## What AnchorGenius answers

AnchorGenius answers SEO questions about the user's own websites. It reads their Google Search Console data and a crawl of their pages. It has read-only access to Search Console and does not change the user's site or Google settings.

## What it lacks

It has no backlink data, no keyword search volumes and no data on sites the user has not added.

## First steps for a new user

1. The user connects AnchorGenius, signs in and picks one organization. The connection sees only that organization.
2. `gsc_properties` lists the Google accounts and the Search Console properties that can be added. With no Google connection, it gives the link the user opens to connect Search Console.
3. `site_add` adds the properties the user picked as websites.
4. The Search Console history then copies in the background, newest days first. `meta.import` says how far it is. Until the copy is complete, `gsc_query` answers.
5. `site_brief` gives the first report of a site: the top findings, clicks and short sections.

## Which tool answers which question

- How a site is doing, or what to work on: `site_brief`.
- One stored report (performance, quick_wins, ctr_gaps, traffic_changes, cannibalization, indexing or history): `gsc_report`.
- Any other cut of the Search Console data, for example by country or device: `gsc_query`.
- Alerts and open problems: `alerts_list`.
- A question that needs several reads, a "why", a pasted keyword list or a custom chart: `analyze`. A deeper analysis in the background: `analyze_start`.
- Earlier analyses: `analysis_list`. A rerun on a schedule: `analysis_pin`.
- A page's title, description, h1, headings and opening against its keyword: `page_report`.
- Internal links to a page: `pages_discover`, `site_crawl_start`, `link_report` and `link_plan`.
- The progress of a crawl or page discovery: `get_operation`. To stop one: `cancel_operation`.
- Topics (a hub page, its cluster pages and their keywords): `topic_report` and `topic_save`.
- Brand terms, URL groups and the crawl scope of a site: save with `site_manage`, read with `sites_list`.
- Saved keyword lists: `keyword_list_save` and `keyword_list_delete`.
- SEO changes and decisions: `decision_record` and `decisions_list`.
- The websites of the organization: `sites_list`.

## Results that are not ready, and how fresh the data is

Every result is `{data, meta}`. A result with `meta.status` not_ready has no answer yet, so its empty list does not mean nothing was found. Its say_to_user holds a sentence for the user. `meta.source` says where the facts come from, and `meta.as_of` says how fresh they are.
