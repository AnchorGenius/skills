# AnchorGenius Skills & Claude Code Plugin

This repository holds the public AnchorGenius plugin and Agent Skills bundle. AnchorGenius answers SEO questions about your own websites from your Google Search Console data and a crawl of your pages.

## Included skills

| Skill | What it does |
|---|---|
| `get-started` | Orientation, onboarding steps, and tool overview for AnchorGenius. |
| `optimize-internal-links` | Find orphan pages, inspect inbound links, review server-ranked link candidates, and save or verify a link plan. |
| `check-cannibalization` | Diagnose competing pages in Search Console, check stored canonicals and redirects, and decide whether to consolidate or differentiate. |
| `analyze-on-page` | Run deterministic on-page checks for title, meta description, H1, heading structure, and opening paragraph, paired with live-page checklists. |
| `improve-content` | Build a Search Console-grounded content update brief or review a pasted draft against on-page rules and passage-level standards. |
| `improve-page-ranking` | Run a cross-lever diagnostic on one URL to pinpoint the single highest-impact SEO bottleneck first. |

## Install in Claude Code

```
/plugin marketplace add AnchorGenius/skills
/plugin install anchorgenius@anchorgenius
```

Then run `/mcp`, pick `anchorgenius` and sign in to AnchorGenius in your browser. Choose one organization. Claude sees only that one.

## What data goes where

Claude Code sends each tool call to the AnchorGenius server at https://anchorgenius.com/mcp. The server reads your stored Search Console copy, or Google live, and sends the result back to Claude. Anthropic gets these results like any other chat content. AnchorGenius has read-only access to Search Console and never changes your site. Details: https://anchorgenius.com/privacy

## What it lacks

No backlink data, no keyword search volumes and no data on sites you have not added.

## License

MIT. The workflow skills are synced from the AnchorGenius application (`resources/mcp-skills/`). Do not edit copied workflow files directly here without syncing from the app.
