# Year on Disk (`yearondisk.com`)

[![Year on Disk 2026: 100% local AI, Git, GitHub, and comms year in review](site/og.png)](https://yearondisk.com/kyle)

**[yearondisk.com](https://yearondisk.com)** · **[Live 2026 demo](https://yearondisk.com/kyle)** · Built by **[Elorati](https://elorati.com)**

A 100% local, zero-upload year-in-review generator and agent `SKILL.md` for builders who live inside AI coding agents.

Instead of waiting on chat export emails or handing OAuth tokens to a third-party website, **Year on Disk** reads what is already sitting on your machine (and optionally merges read-only MCPs you already trust, like **Slashy** for email/calendar or **Sunsama** for tasks) and outputs **all four shareable formats in one run**:

1. **A standalone personal website (`index.html`)** with an interactive 9:16 story player, live hoverable 52-week GitHub heatmap, compute ledger, thermal receipt, and a built-in Review/Redact drawer. Double-click locally or drop straight onto Cloudflare Pages/Netlify.
2. **A ready-to-post 9:16 vertical video (`yearondisk-2026.mp4`)** rendered headless at `1080x1920` H.264/AAC with an offline procedurally synthesized synth soundtrack (plus in-browser fallback recorder).
3. **A ready-to-post 16:9 Raycast-style widescreen video & hero share card (`yearondisk-2026-16x9.mp4` + `share-16x9.png` + `og-card.png`)** at `1920x1080` for X, YouTube, Slack, desktop wallpapers, and Open Graph link previews.
4. **A ready-to-post 4:5 Instagram carousel pack (`instagram/*.png`)** at `1080x1350`, complete with a 3x3 `contact-sheet.png` and copy-paste `caption.txt`.

## What it mines locally (zero dependencies, Python 3.9+)

- **Claude Code:** `~/.claude/stats-cache.json`, `history.jsonl`, plus multi-core streaming of post-cache `.jsonl` sessions with `message.id` deduplication.
- **Codex CLI & Codex Desktop:** `~/.codex/state_5.sqlite` and `history.jsonl`.
- **Gemini CLI & Antigravity:** `~/.gemini/antigravity-cli/conversation_summaries.db`, `~/.gemini/tmp/*/chats/*.json`, and T3 Antigravity transcripts.
- **T3 Code:** `~/.t3/userdata/statev2.sqlite` (separates `createdBy: "user"` vs `"agent"`, tracks mobile vs web prompts, subagents, shell commands, compactions, and emergency stops).
- **Cursor:** `state.vscdb` (macOS, Linux, Windows).
- **The Bill You Didn't Pay (API Arbitrage):** honest cache-adjusted list-price API value across Opus/Sonnet/Haiku + Codex rates vs. your flat subscription spend.
- **iMessage "Humans vs. AI" (macOS `chat.db`):** decodes both `text` and `attributedBody` blobs locally (zero names, phone numbers, or bodies stored) to compare words and `"please"` to AI vs. humans, top Tapback, top emojis, and triple-text bursts.
- **Shell History ("Human vs. Agent Leverage"):** parses `.zsh_history`, `.bash_history`, and `fish_history` (base binaries only, arguments stripped) to compute your agent-to-human command ratio plus `sudo`, `kill -9`, and `rm -rf` counts.
- **Browser Confessional & Screenshots:** safely snapshots Chrome, Arc, Brave, Edge, Dia, and Safari SQLite history for **hostnames only** (`localhost` refreshes, Web AI vs. Terminal AI split, top 5 domains) plus 2026 screenshot counts.
- **GitHub GraphQL (`gh`) & Local Git:** live 2026 contribution heatmap, PRs authored/merged, unbroken streak, plus SHA-deduplicated local commits and `--numstat` LOC.
- **Local Markdown vaults:** Obsidian, Logseq, `~/Notes`, or any `--vault <path>` folder.
- **Offline Procedural Synth Beat (Web Audio API):** muted by default with a `Sound: Off / On` toggle, zero MP3 files, mixes straight into `Full video` exports.
- **Optional web exports (`--merge-export` or in-browser drop):** Claude `.zip`/`.json`, ChatGPT `.zip`/`.json`, and **Google Takeout Gemini `MyActivity.json`**.
- **Optional MCP enrichments (`--extra-json`):** Slashy Email/Calendar MCP, Slashy Prose copy polish, Sunsama MCP, or custom fleet node lists.

## Quick Start

```bash
# One-command run (mines locally + builds website, 9:16 MP4, 16:9 Raycast MP4, and 4:5 Instagram pack)
git clone https://github.com/kylnor/yearondisk && ./yearondisk/bin/yearondisk
```

### Run from Raycast (macOS)

Open **Raycast Settings -> Extensions -> Script Commands -> Add Directories** and select the `raycast/` folder in this repo to run **Year on Disk** directly from Raycast.

Or step-by-step:

```bash
python3 scripts/mine.py --year 2026 --out out/yearondisk.json
python3 scripts/build_deck.py --data out/yearondisk.json --out out/yearondisk-2026.html
```

## Install as an Agent Skill

Copy or symlink this folder into your agent's skills directory (for example `~/.claude/skills/yearondisk` or `~/.gemini/skills/yearondisk`) and ask your agent:

> "Run Year on Disk for 2026 and include my connected MCPs."

## Landing Site

The static landing page for **yearondisk.com** lives in [site/index.html](site/index.html) (zero external dependencies, ready for Cloudflare Pages or Workers).

## License

MIT
