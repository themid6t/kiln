# kiln

A Claude Code plugin: agents in `agents/`, skills in `skills/`, and the board watcher in `board/` (Python stdlib only, plus the `gh` and `claude` CLIs).

## Kiln
- build: none
- lint: uv run --with ruff ruff check board
- test: uv run --with pytest pytest -q board
- run: uv run board/kiln_board.py --help
- protected: LICENSE
- autonomy: low
- pr: no
