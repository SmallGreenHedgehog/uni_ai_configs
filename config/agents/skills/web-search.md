---
name: web-search
description: Fallback internet search and page fetching through the fetch MCP tool
---

Use the fetch MCP tool for internet lookups only as a fallback.

1. First try to answer from the project itself: code, configs, docs, tests, and trail MCP tools.
2. Go to the internet only when the user explicitly asks for it, or when the project offers no other way to answer.
3. To search, fetch `https://lite.duckduckgo.com/lite/?q=<query>` with spaces replaced by `+`; open promising results with fetch.
4. When a page is truncated, continue reading with `start_index` pagination.
5. Use `raw=true` only when raw HTML is required.
