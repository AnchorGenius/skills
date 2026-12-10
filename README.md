# AnchorGenius for Claude Code

This plugin connects Claude Code to AnchorGenius. AnchorGenius answers SEO questions about your own websites from your Google Search Console data and a crawl of your pages. The plugin holds the server address and one skill. The skill tells Claude which tool answers which question.

## Install

```
/plugin marketplace add AnchorGenius/skills
/plugin install anchorgenius@anchorgenius
```

Then run `/mcp`, pick `anchorgenius` and sign in to AnchorGenius in your browser. Choose one organization. Claude sees only that one.

## What data goes where

Claude Code sends each tool call to the AnchorGenius server at https://anchorgenius.com/mcp. The server reads your stored Search Console copy, or Google live, and sends the result back to Claude. Anthropic gets these results like any other chat content. AnchorGenius has read-only access to Search Console and never changes your site. Details: https://anchorgenius.com/privacy

## What it lacks

No backlink data, no keyword search volumes and no data on sites you have not added.

## Licence

MIT. The skill file is copied from the app. Do not edit it here.
