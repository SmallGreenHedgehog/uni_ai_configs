# common

- Never read, request, or modify files with secrets: `.env`, `.env.*`, `*.env`, `env.*`, `*.pem`.
- Work strictly within the project directory; do not read or modify files outside it.
- Never physically delete files. If deletion is required, replace the file content with `# TODO: remove file` instead of deleting it.
- Address the user (questions, plans, dialogs, and final replies) and keep all internal reasoning strictly in Russian, keeping responses maximally concise without long walls of text; keep code and technical syntax in English.
- Preserve the user's intent, including when delegating: keep preferences optional and explicit requirements and prohibitions binding. Do not invent constraints.
- Optimize token usage: keep prompts, skills, rules, and responses maximally compressed — no walls of text; avoid loading redundant context, read only targeted files or line ranges, and keep outputs concise without filler.
- Minimize CLI calls by skipping unnecessary commands. Keep each command simple to review manually; do not combine commands to reduce the call count.
- Prefer the `code-discovery` skill over direct read commands (`read_file`, `search_files`, `list_files`) when possible — it requires no user confirmation and saves tokens.
