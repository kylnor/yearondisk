---
name: ai-omni-wrapped
description: Build a 100% local, offline 1080x1920 AI Year-in-Review deck from local agent logs (Claude Code, Codex, Gemini/Antigravity, Cursor, T3 Code), Git, GitHub, memory vaults, and any connected MCPs such as Slashy (email/calendar) or Sunsama.
---

# AI Omni-Wrapped

Generate a self-contained, zero-upload HTML/PNG/MP4 Wrapped deck from real on-disk telemetry and whatever read-only MCPs the user already connected in their agent session.

## Privacy Rules (Mandatory)

1. Never upload raw chat transcripts, emails, task titles, or secrets to any external server.
2. Never include names of clients, coworkers, personal health, legal, financial, or credential strings in the output JSON or HTML.
3. For email/calendar/task MCPs (such as Slashy or Sunsama), extract **only aggregate counts, hours, and high-level categories**, never raw subjects or attendee names.
4. Always tell the user about the deck's built-in **Edit** button so they can review or clear any line before exporting PNGs or video.

## Procedure

### Step 1: Mine local telemetry on disk

Run the zero-dependency Python 3 miner from this skill's directory:

```bash
python3 scripts/mine.py --year 2026 --out /tmp/omni_base.json
```

Useful optional flags:
- `--name "FirstName"` to set the display header.
- `--sub-monthly-usd 400` to set monthly subscription spend for the API arbitrage multiplier.
- `--git-dir ~/code` (repeatable) if the user's repos live outside `~/Dev`, `~/Projects`, `~/code`, or `~/src`.
- `--vault ~/Obsidian` to count a Markdown vault or second brain.
- `--merge-export /path/to/export.zip` (repeatable) to merge official Claude, ChatGPT, or Google Takeout Gemini (`MyActivity.json`) exports.
- `--skip-deep`, `--skip-github`, `--skip-browser`, `--skip-imessage` to disable any individual local scanner.

Note for macOS users: `scripts/mine.py` automatically checks `~/Library/Messages/chat.db` for the **Humans vs. AI** slide (strictly aggregate counts, zero contact names or text bodies). If `sources.imessage.permission_needed` is `true`, let the user know they can grant Full Disk Access to their terminal/T3 app if they want iMessage included, otherwise skip it cleanly.

### Step 2: Enrich from already-connected MCPs (Opt-in)

Inspect which MCP servers are active in this session. Skip any that are not connected; never ask the user to paste passwords or tokens into chat.

- **Slashy Email & Calendar MCP (if connected):**
  Query read-only 2026 aggregates (no subjects, no bodies, no contact names) and populate `sources.mcp_inbox`:
  ```json
  {
    "sources": {
      "mcp_inbox": {
        "present": true,
        "provider": "Slashy MCP",
        "emails_sent": 0,
        "emails_received": 0,
        "meetings_attended": 0,
        "meeting_hours": 0,
        "busiest_month": "October",
        "note": "One punchy, private-safe sentence about their inbox year."
      }
    }
  }
  ```
- **Sunsama / Task MCP (if connected):**
  Query 2026 completed task counts (chunk date ranges if the API caps page size) and actual hours logged, populating `sources.mcp_tasks`:
  ```json
  {
    "sources": {
      "mcp_tasks": {
        "present": true,
        "provider": "Sunsama",
        "tasks_completed": 0,
        "actual_hours": 0
      }
    }
  }
  ```
- **Memory Vault MCP (if connected):**
  Pull high-level 2026 project themes and 3 architectural breakthroughs (scrubbed of private names).

### Step 3: Write the editorial layer (optional Slashy Prose polish)

Read `/tmp/omni_base.json` and draft a tight, specific `editorial` object in `/tmp/omni_extra.json`:
- `persona`: 2-4 word archetype grounded in real numbers (for example, `"The 6 AM Fleet Admiral"` if dawn hours dominate).
- `persona_line`: 1 sharp sentence (<110 chars).
- `one_line`: 1 headline stat sentence (<105 chars).
- `big_ideas`: up to 3 scrubbed 2026 breakthroughs (<80 chars each).
- `quote_text` / `quote_time`: optional harmless, funny verified prompt quote.

If **Slashy Labs Prose MCP** (`labs.slashy.com/mcp`, model `echo`) is connected, pass the draft `editorial` lines through Prose to strip AI clichés before writing `/tmp/omni_extra.json`.

### Step 4: Merge and render the offline deck

Merge `/tmp/omni_extra.json` into the stats and build the standalone HTML:

```bash
python3 scripts/mine.py --year 2026 --skip-deep --skip-github --extra-json /tmp/omni_extra.json --out /tmp/omni_merged.json
```

Better yet, merge `/tmp/omni_extra.json` straight into `/tmp/omni_base.json` in Python so deep token and GitHub numbers stay intact, then render:

```bash
python3 scripts/build_deck.py --data /tmp/omni_final.json --out ./ai-omni-wrapped-2026.html
```

Hand the user the path to `ai-omni-wrapped-2026.html` (works 100% offline in any browser; includes in-browser `Edit`, `Merge web export`, `Save PNG`, `Save clip`, and `Full video`).
