# ai-omni-wrapped

A 100% local, zero-upload AI Year-in-Review generator and agent `SKILL.md` for builders who actually live inside coding agents.

Instead of asking you to wait on chat export emails or hand OAuth tokens to a third-party website, `ai-omni-wrapped` reads what is already on your disk (and optionally merges whatever read-only MCPs you already trust in your agent session, like **Slashy** for email/calendar or **Sunsama** for tasks) and renders a standalone 1080x1920 WebGL + Canvas 2D story deck with PNG and MP4/WebM export.

## What it mines locally (zero dependencies, Python 3.9+)

- **Claude Code:** `~/.claude/stats-cache.json`, `history.jsonl`, plus multi-core streaming of post-cache `.jsonl` sessions with `message.id` deduplication.
- **Codex CLI & Codex Desktop:** `~/.codex/state_5.sqlite` and `history.jsonl`.
- **Gemini CLI & Antigravity:** `~/.gemini/antigravity-cli/conversation_summaries.db`, `~/.gemini/tmp/*/chats/*.json`, and T3 Antigravity transcripts.
- **T3 Code:** `~/.t3/userdata/statev2.sqlite` (separates `createdBy: "user"` vs `"agent"`, tracks mobile vs web prompts, subagents, shell commands, compactions, and emergency stops).
- **Cursor:** `state.vscdb` (macOS, Linux, Windows).
- **The Bill You Didn't Pay (API Arbitrage):** computes honest cache-adjusted list-price API value across Opus/Sonnet/Haiku + Codex rates vs. your flat subscription spend.
- **iMessage "Humans vs. AI" (macOS `chat.db`):** decodes both `text` and `attributedBody` blobs locally (zero names, phone numbers, or bodies stored) to compare words and `"please"` to AI vs. humans, top Tapback, top emojis, and triple-text bursts. Requires macOS Full Disk Access for your terminal/harness; skips cleanly if unavailable.
- **Shell History ("Human vs. Agent Leverage"):** parses `.zsh_history`, `.bash_history`, and `fish_history` (base binaries only, arguments stripped) to compute your agent-to-human command ratio plus `sudo`, `kill -9`, and `rm -rf` counts.
- **Browser Confessional & Screenshots:** safely snapshots Chrome, Arc, Brave, Edge, Dia, and Safari SQLite history to extract **hostnames only** (`localhost` refreshes, Web AI vs. Terminal AI split, top 5 domains) plus 2026 screenshot counts.
- **GitHub GraphQL (`gh`) & Local Git:** live 2026 contribution heatmap, PRs authored/merged, unbroken streak, plus SHA-deduplicated local commits and `--numstat` LOC.
- **Local Markdown vaults:** `~/00system-vault` or any `--vault` folder (Obsidian, etc.).
- **Offline Procedural Synth Beat (Web Audio API):** muted by default with a `Sound: Off / On` toggle, zero MP3 files, mixes straight into `Full video` exports.
- **Optional web exports (`--merge-export` or in-browser drop):** Claude `.zip`/`.json`, ChatGPT `.zip`/`.json`, and **Google Takeout Gemini `MyActivity.json`**.
- **Optional MCP enrichments (`--extra-json`):** Slashy Email/Calendar MCP, Slashy Prose copy polish, Sunsama MCP, or custom fleet node lists.

## Quick Start

```bash
# 1. Mine local telemetry (fast 10-20s parallel scan, zero uploads)
python3 scripts/mine.py --year 2026 --out out/wrapped.json

# 2. Build the offline 1080x1920 deck (PNG + video export included)
python3 scripts/build_deck.py --data out/wrapped.json --out out/wrapped-2026.html
```

Open `out/wrapped-2026.html` in any browser. Tap **Edit** to scrub or tweak any line before hitting **Save PNG** or **Full video**, or click **Merge web export** to fold in Claude/ChatGPT/Gemini Takeout zips locally.

## Install as an Agent Skill

Copy or symlink this folder into your agent's skills directory (for example `~/.claude/skills/ai-omni-wrapped` or `~/.gemini/skills/ai-omni-wrapped`) and ask your agent:

> "Run ai-omni-wrapped for 2026 and include my connected MCPs."

## License

MIT
