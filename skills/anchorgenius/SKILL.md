---
name: anchorgenius
description: Read the SEO state of a website in AnchorGenius: Search Console reports, signals and a short site brief. Use it to triage a site, explain a traffic drop or add a website from Search Console.
---

# AnchorGenius

AnchorGenius tracks the SEO of your websites. It stores Google Search Console (GSC) data and signals. You read this data through 14 MCP tools: `sites_list`, `site_brief`, `gsc_report`, `gsc_query`, `alerts_list`, `gsc_properties`, `site_add`, `site_manage`, `decision_record` (record an SEO decision), `decisions_list` (read the decision record of a site), `topic_report` (the topics of a website, or one topic), `topic_save` (make or change a topic), `keyword_list_save` (save a keyword list) and `keyword_list_delete` (delete a keyword list). Four more, `analyze`, `analyze_start` (a deeper analysis in the background), `analysis_pin` (keep an analysis up to date) and `analysis_list` (list the stored analyses of a website), are available when the analysis tools are switched on for all customers (`analyze_start` needs the deep analysis switch too): you have them only when they are listed for you. Crawl, page and internal-link tools are also available in chat when the links switch is on for all customers.

## When to use this skill

Use it when the user asks about the SEO state of one of their websites.

- "How is my site doing?" Use the weekly triage below.
- "Why did my clicks drop?" Use the drop workflow below.
- "Add my site from Search Console." Use the new website workflow below.
- A question that needs several reads, for example a list of keywords over time. Use `analyze` (see the analyze section below).

Do not use it for sites that the user has not added to AnchorGenius. Call `sites_list` first to find out.

## Connect and authenticate

The MCP connector URL is `https://anchorgenius.com/mcp`. Do not add a trailing slash. A self-hosted install has its own URL: ask the operator.

- Remote clients, for example a Claude.ai connector, use OAuth 2.1 with PKCE. The client discovers the server from the 401 response.
- Stdio, CLI and CI use a personal access token. Run `php artisan mcp:start anchorgenius` and set `ANCHORGENIUS_MCP_TOKEN=ag_your-token-here` in the environment.
- Never write a real token into a file, a prompt or a log.
- A token or a grant binds to one organization. If you see `org_required`, ask the user which organization to use.
- A token holds a set of abilities. A tool you may not call fails with `forbidden`. Tell the user.

## What is new

The public changelog lists what AnchorGenius added, changed or fixed. Read `https://anchorgenius.com/changelog.md` (JSON: `https://anchorgenius.com/changelog.json`) when a tool or a result looks different from this skill.

## Docs and glossary

The Docs explain what a term or a feature means. Read `https://anchorgenius.com/docs.md` (web: `https://anchorgenius.com/docs`) when the user asks what something in AnchorGenius means.

## Pick a site

1. Call `sites_list`. It returns the websites of the organization with their ids and domains.
2. Call `site_brief` with one site. It gives a short brief with one headline finding per kind.
3. Pass a website id (for example `12`) or a domain (for example `example.com`) as the `website` input of every other tool.

If the domain matches more than one site, the call fails with `website_ambiguous`. Read `error.details.candidates` and repeat the call with a numeric id.

## Core workflows

### Weekly triage

1. `sites_list` to pick the site.
2. `site_brief` for the headline findings. Its sections and headline items point at `gsc_report` with a `report_type`. Follow them for detail.
3. `alerts_list` with `severity` set to the highest level first. Use `acknowledged: false` to see open signals only.

### Explain a drop in traffic

1. `gsc_report` with `type: traffic_changes`. Find what fell.
2. `gsc_report` with `type: performance` and `compare_previous: true`. Compare the period with the one before it.
3. `gsc_query` for any other cut, for example one page or one country.
4. Check `meta.coverage` on every answer before you state a conclusion (see the coverage rule).

### A question that needs several reads

Call `analyze` once with the whole question. The server plans the reads, computes every number and lays out the answer in one call.

1. `sites_list` to pick the site.
2. `analyze` with `website`, `question` and, when you have it, `context`. See "When to use analyze" below.
3. Read the result. The card already shows the answer.

### A new website from Search Console

1. `gsc_properties` shows the Search Console properties. The user picks; never add a property they did not choose.
2. `site_add` with the chosen `external_id` values. It is free.
3. Read `meta.import` on the answer. The history copies in the background, newest 28 days first, then older months.
4. While `phase` is not `complete`, answer from `gsc_query` and tell the user `say_to_user`: the history is still loading.
5. Call `site_brief` when the data is ready.

## When to use analyze

Only when `analyze` is listed for you (available when the analysis tools are switched on for all customers). After an analysis of a pasted keyword list, the card can save the list with `keyword_list_save`; a saved list can be named in a later question ("how are my focus keywords doing").

`analyze` answers one question with a short computed report. The report has a headline, one row of figures, one chart or table, and an optional proposal.

Use `analyze` when the question needs more than one read:

- A comparison of periods, pages, queries, devices or countries.
- A "why" question, for example why clicks fell.
- A list of keywords that the user pasted, with their clicks, impressions and position over time.
- A chart or a table that no `gsc_report` type gives.

Do not use `analyze` for these:

- A plain overview. Use `site_brief`.
- One stored report. Use `gsc_report` with a `type`.
- One live cut of Google data. Use `gsc_query`.
- Open signals. Use `alerts_list`.

How to call it:

- `question` holds the user's words and every constraint they gave: period, pages, queries, device, country and what they want to decide. It needs 10 to 2000 characters.
- `context` is optional. It holds what the chat already knows or tried, up to 1000 characters.
- Call it once. Do not split one question into several calls.
- Do not read a stored report first and then call `analyze` with the same question.

How to read the answer:

- The numbers in the card are computed by AnchorGenius from stored Search Console data. The AI only writes the sentences around them.
- When a card comes with the answer, it already shows the answer. Answer in at most 3 sentences. Do not repeat the table. When no card comes, show the key rows of the table to the user.
- Do not draw your own chart. Do not recompute the numbers.
- A paid answer says "Saved as analysis N" and gives a web address. Pass the address on when the user wants to open the analysis again.
- Check `meta.coverage` and the status as for any read. `partial` means some data is missing. Say what is missing.
- `out_of_scope` means the question is not about this website's Search Console data. Tell the user and ask a different question.
- `not_ready` means no data is stored yet. It is not "nothing found".
- If the answer says the analysis is not available for this workspace right now, tell the user that. Do not offer anything to fix it.
- A failed analysis, or a pause after failed tries, says why and costs nothing. Pass on its `say_to_user`. A pause names the time it ends (`data.retry_at`). Do not ask again before that time.
- A proposal in the card is a suggestion for the user. Do not act on it for the user.

To find an analysis the user asked before, call `analysis_list` with `website`. It is free and reads stored data. It lists the newest first, with the id, question, headline, status, credits and a `url` to the full report. The default shows analyses with a report; pass `status` `failed` or `all` to see the others, and `pinned` for the ones kept up to date. Give the user the `url` of the one they mean. It returns text only, no card.

## The question field

`site_brief`, `gsc_report`, `gsc_query` and `alerts_list` take an optional `question` field. Put the user's own question in it when you have it.

- It does not change the result.
- AnchorGenius keeps it for up to 90 days (the first 500 characters) to learn which questions people ask.
- A result may carry `meta.hint`. It says that `analyze` answers the whole question in one call. When the hint fits, call `analyze`.
- Never put a secret or a personal detail of a third party in `question`.

## Pick a report

Call `gsc_report` with one `type`. Options depend on the type.

- "How am I doing overall?" Use `performance`. Options: `days`, `dimension`, `compare_previous`, `group_by`, `segment`.
- "Which pages are close to page one?" Use `quick_wins`. Options: `days`, `position_from`, `position_to`, `min_impressions`, `target_position`, `limit`, `segment`, `focus`.
- "Where do I get few clicks for my rank?" Use `ctr_gaps`. Options: `days`, `limit`, `offset`, `segment`, `focus`.
- "What changed?" Use `traffic_changes`. Options: `limit`, `offset`, `kind`, `direction`, `metric`, `series`, `since`, `include_resolved`.
- "Do my pages compete for the same query?" Use `cannibalization`. Options: `limit`, `severity`, `include_resolved`, `focus`.
- "Is Google indexing my pages?" Use `indexing`. Options: `limit`, `verdict`, `url`, `page_id`.
- "How did this year compare with last year?" Use `history`. Options: `granularity` (month or week), `months`. It reaches further back than Google's 16 months, and compares full periods only. On a plan that keeps a short copy it answers `not_ready` with reason `plan_window`: use `gsc_query` for older days.

For any other cut, call `gsc_query`.

## The error rule

Every error has this shape:

```json
{
  "error": {
    "code": "gsc_not_connected",
    "message": "No Google account is connected.",
    "next_step": "Call gsc_properties to get the sign-in link.",
    "retryable": false,
    "details": {}
  }
}
```

- Read `error.code`. It is stable. Branch on it.
- Follow `error.next_step` when it is set. On MCP it names a chat tool or a plain step.
- Never parse `error.message`. It is text for people and it can change.
- Retry only when `error.retryable` is true. Wait `error.retry_after` seconds when it is set.
- Do not repeat a call that failed with `validation_failed`. Fix the input first. `error.details` names the fields.

The table of all codes is in the generated part at the end of this file.

## The coverage rule

Every read returns `{data, meta}`. The block `meta.coverage` says how whole the data is:

```json
{
  "source": "gsc",
  "as_of": "2026-11-04T06:00:00+00:00",
  "data_through": "2026-11-01",
  "kind": "partial",
  "missing": [{ "kind": "date_range", "from": "2026-10-20", "to": "2026-10-22" }],
  "limit": null
}
```

- `kind` is `complete`, `truncated` or `partial`.
- `truncated` means a limit cut the result. The rows you have are right, and more exist. `limit` names the cap, for example `{"name": "per_page", "value": 25}`.
- `partial` means facts are missing. `missing` lists the gaps.
- Never call `partial` or `truncated` data complete. Tell the user what is missing.
- `source` says where the facts came from: `crawl`, `gsc`, `serp`, `llm`, `computed` or `google_live` (read from Google at call time). `as_of` and `data_through` say how fresh they are.

## The import rule

Search Console data copies to AnchorGenius in the background, newest first. `sites_list`, `site_brief`, `gsc_report`, `gsc_query` and `site_add` carry `meta.import`:

```json
{
  "phase": "backfilling",
  "ready_from": "2026-10-01",
  "ready_through": "2026-11-03",
  "percent": 22,
  "window_covered": false,
  "say_to_user": "Your recent Search Console data is copied, but this period is still loading (22% done), so I read it live from Google.",
  "next_tool": "gsc_query"
}
```

- `phase` is `not_connected`, `queued`, `recent`, `backfilling`, `complete` or `failed`.
- `window_covered` says whether the stored copy covers the window of this call.
- When `next_tool` is set, call it. While the window is not stored, that is `gsc_query`.
- Pass `say_to_user` on to the user. Do not say the data is missing or zero.
- A check that has not run answers `meta.status` `not_ready`, reason `analyzer_not_run`, and `next_tool` is null. It runs by itself after the copy and then daily. An empty `not_ready` answer is not "nothing found". Tell the user it is not ready yet.

### Custom reads with gsc_query

`gsc_query` reads our stored Search Console copy when it covers the window (`meta.source` is `gsc`), and falls back to Google live (`meta.source` is `google_live`, stores nothing). Pass `source: live` to ask Google directly.

- Group by at most 4 of `date`, `hour`, `query`, `page`, `country`, `device`, `searchAppearance` and `url_group`.
- One call returns at most 200 rows. When `has_more` is true, repeat the call with `start_row` set to `start_row + returned`.
- Google limits each site. When `status` is `quota_blocked`, do not call again before `quota_blocked_until`. Tell the user, or answer from stored data.
- It is free. By default it reads finalized data (`data_state: final`), so the newest 2 to 3 days are not in it; pass `data_state: all` for fresher unfinalized days or `hourly_all` with the `hour` dimension.

## No sales in chat

- Never quote a price, and never offer to buy or upgrade anything.
- `analyze` uses what the workspace already has. If it answers that it is not available for this workspace right now, tell the user and stop. Do not give a reason or a next step that you made up.
- `analyze` and `analyze_start` use workspace credits, and `analyze_start` asks for approval above the plan limit. Any other read or settings tool in the base chat list is free.

<!-- generated:start -->
<!-- Do not edit by hand. Run `php artisan agent:docs` to rewrite this block. -->

## Error codes

Read `error.code`. The HTTP status and the retry flag are the defaults for the code. The next step is the default a chat caller gets. An error may carry a more exact `next_step`. When the default is `none`, read `error.details`.

| Code | HTTP status | Retryable | Default next step |
| --- | --- | --- | --- |
| `validation_failed` | 422 | no | Fix the fields named in error.details.fields (the input schema lists the allowed values), then repeat the call. |
| `bad_request` | 400 | no | none |
| `unauthenticated` | 401 | no | none |
| `forbidden` | 403 | no | none |
| `not_found` | 404 | no | Check the id or domain with the user, then repeat the call. Leave website out when the user named none. |
| `rate_limited` | 429 | yes | none |
| `vendor_unavailable` | 503 | yes | none |
| `internal_error` | 500 | no | none |
| `query_too_expensive` | 422 | no | Narrow the filters or lower the limit, then repeat the call. |
| `org_required` | 400 | no | Ask the user to connect AnchorGenius again and pick one organization. |
| `website_ambiguous` | 409 | no | Ask the user which of error.details.candidates they mean, then repeat the call with its domain or id. |
| `needs_choice` | 409 | no | none |
| `insufficient_credits` | 402 | no | none |
| `ceiling_exceeded` | 402 | no | none |
| `quota_exhausted` | 429 | no | none |
| `approval_required` | 409 | no | none |
| `operation_in_progress` | 409 | yes | This is already running. Wait a minute, then ask again. |
| `idempotency_key_reused` | 422 | no | none |
| `operation_failed` | 500 | no | none |
| `not_cancellable` | 422 | no | none |
| `operator_tool_only` | 403 | no | none |
| `ai_unavailable` | 503 | no | none |
| `duplicate_website` | 409 | no | none |
| `expansion_already_applied` | 409 | no | none |
| `nothing_to_reparse` | 422 | no | none |
| `nothing_to_watch` | 422 | no | none |
| `no_sitemap` | 422 | no | none |
| `empty_archive_scope` | 422 | no | none |
| `empty_topic_scope` | 422 | no | none |
| `invalid_watch_url` | 422 | no | none |
| `competitor_watch_cap_exceeded` | 422 | no | none |
| `plan_managed_by_billing` | 409 | no | none |
| `organization_delete_refused` | 409 | no | none |
| `plan_limit` | 422 | no | none |
| `billing_disabled` | 503 | no | Nothing to do on your side: billing is not available here right now. Credits and plans keep working. |
| `already_subscribed` | 409 | no | Tell the user this needs a change in the AnchorGenius app. |
| `plan_not_purchasable` | 409 | no | This plan or credit pack cannot be bought right now. Pick a plan that is on sale from the pricing page. If the one you picked should be on sale, try again later. |
| `plan_managed_by_operator` | 409 | no | Nothing to buy: the operator of this server sets this plan. Ask the operator to change it. |
| `billing_misconfigured` | 503 | no | Nothing to do on your side: this plan cannot be bought on this server right now. Ask the operator of this server to check the Stripe setup. |
| `billing_customer_missing` | 409 | no | Tell the user this needs a change in the AnchorGenius app. |
| `already_on_plan` | 409 | no | Nothing to change: the organization is already on this plan. |
| `plan_change_pending` | 409 | no | Tell the user this needs a change in the AnchorGenius app. |
| `plan_change_not_allowed` | 409 | no | Read error.details.reason and error.message: the plan change cannot run now. |
| `payment_declined` | 402 | no | Tell the user this needs a change in the AnchorGenius app. |
| `plan_required` | 402 | no | Tell the user this needs a change in the AnchorGenius app. |
| `theme_list_unavailable` | 503 | no | Nothing to do on your side: the theme was not changed. Try again later. Changing theme_effects alone still works. |
| `manual_source_disabled` | 422 | no | Call gsc_properties, then site_add with the chosen external_id values. |
| `grant_held_by_other_member` | 409 | no | Tell the user this needs a change in the AnchorGenius app. |
| `scraping_disabled` | 503 | no | Nothing to do on your side: page fetching is switched off on our side right now. Your site is fine; try again later. |
| `gsc_not_connected` | 422 | no | Call gsc_properties: it shows the Google connection and the link the user opens to connect Search Console. |
| `gsc_token_expired` | 409 | no | Call gsc_properties: it shows the Google connection and the link the user opens to connect Search Console. |
| `invalid_property` | 422 | no | Call gsc_properties: it shows the Google connection and the link the user opens to connect Search Console. |
| `gsc_service_account_unverified` | 422 | no | Tell the user this needs a change in the AnchorGenius app. |
| `gsc_import_archive_too_large` | 422 | no | none |
| `gsc_import_no_selected_variant` | 422 | no | none |
| `gsc_import_period_required` | 422 | no | none |
| `gsc_import_too_large` | 422 | no | none |
| `gsc_import_unreadable_archive` | 422 | no | none |
| `gsc_import_unrecognized_format` | 422 | no | none |

## Tools

Cost class: `free` reads stored data. `metered` spends a counted budget. `paid` spends credits.
Every tool needs the ability in the last column. A tool your token may not call fails with `forbidden`.
The chat surface has fourteen base tools, plus analyze, analyze_start, analysis_pin and analysis_list when the analysis tools are switched on for all customers (analyze_start needs the deep analysis switch too), and the crawl, page and link tools when the links switch is on for all customers. Every other operation is available in the REST API and the CLI.

| Tool | Title | Cost | Stability | Read-only | Ability |
| --- | --- | --- | --- | --- | --- |
| `alerts_list` | Alerts | free | stable | yes | `signals:read` |
| `decision_record` | Log | free | beta | no | `work:write` |
| `decisions_list` | History | free | beta | yes | `work:read` |
| `gsc_query` | Query | free | beta | yes | `gsc:read` |
| `gsc_report` | Report | free | beta | yes | `gsc:read` |
| `gsc_properties` | Props | free | beta | yes | `gsc:write` |
| `keyword_list_delete` | Delete a keyword list | free | beta | no | `keywords:write` |
| `keyword_list_save` | List | free | beta | no | `keywords:write` |
| `site_add` | Add | free | beta | no | `gsc:write` |
| `site_brief` | Brief | free | beta | yes | `gsc:read` |
| `site_manage` | Config | free | beta | no | `websites:write` |
| `sites_list` | Sites | free | beta | yes | `websites:read` |
| `topic_report` | Topics | free | beta | yes | `topics:read` |
| `topic_save` | Topic | free | beta | no | `topics:write` |

<!-- generated:end -->
