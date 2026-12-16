---
name: code-discovery
description: Token-optimized code discovery and exploration through the trail MCP tools
---

Use trail MCP tools for code discovery before falling back to search_files or list_files.

1. Start discovery with `trail_find_code`, `trail_repo_map`, or `trail_find_all`.
2. Inspect file signatures with `trail_file_api` instead of reading whole files with `read_file`; use `read_file` with a specific line range only after locating target lines via trail.
3. Check callers and impact with `trail_trace_calls` before modifying functions.
4. Check `.trail/learnings/` for relevant project rules before editing code.
