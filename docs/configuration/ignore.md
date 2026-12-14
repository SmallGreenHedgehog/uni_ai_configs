1. Ignore-записи

Файл [`ignore`](config/agents/ignore) содержит один шаблон на строку. Пустые строки пропускаются.

2. Использование при сборке

Шаблоны из файла [`ignore`](config/agents/ignore) попадают в файл игнорирования выбранного инструмента: [`.rooignore`](src/application/build/builders/zoocode/ignore.py:8) для Zoo Code, [`.codexignore`](src/application/build/builders/codex/ignore.py:8) для Codex, [`.claudeignore`](src/application/build/builders/claude_agent/ignore.py:8) для Claude Agent и [`.openhands/hooks.json`](src/application/build/builders/openhands/ignore.py:41) для OpenHands, где hook `pre_tool_use` запрещает операции с игнорируемыми путями.
