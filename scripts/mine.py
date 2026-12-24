#!/usr/bin/env python3
"""
ai-omni-wrapped: zero-dependency, 100% local year-in-review miner.
Mines local AI CLIs/harnesses, Git, GitHub, Vaults, iMessage (macOS chat.db),
Shell history (zsh/bash/fish), Browser domains (Chrome/Arc/Safari/Brave/Firefox),
Screenshots, and honest list-price API arbitrage.
Never uploads raw data. Never writes contact names, phone numbers, URLs, or message bodies.
"""
import argparse
import collections
import concurrent.futures
import datetime
import json
import os
import pathlib
import platform
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import urllib.parse
import zipfile

AUTO_PROMPT_RE = re.compile(
    r'^(\[T3 Code:|\[job:|\[System|Delegated task|You are [A-Z]|<task>|<system|\[auto|\[Message\])',
    re.I,
)
WEB_AI_DOMAINS = {
    "claude.ai", "chatgpt.com", "chat.openai.com", "gemini.google.com",
    "aistudio.google.com", "perplexity.ai", "poe.com", "grok.com",
}
TAPBACK_MAP = {
    2000: "Loved", 2001: "Liked", 2002: "Disliked",
    2003: "Laughed", 2004: "Emphasized", 2005: "Questioned",
}
EMOJI_RE = re.compile(
    "[\U0001F300-\U0001F6FF\U0001F900-\U0001FAFF\u2600-\u27BF]", flags=re.UNICODE
)


def detect_git_author_hints():
    hints = []
    for key in ("user.name", "user.email"):
        try:
            val = subprocess.check_output(
                ["git", "config", "--global", key], stderr=subprocess.DEVNULL, timeout=2
            ).decode("utf-8", "replace").strip()
            if val:
                hints.append(val.lower())
                if "@" in val:
                    hints.append(val.split("@", 1)[0].lower())
        except Exception:
            pass
    user = os.environ.get("USER") or os.environ.get("USERNAME") or ""
    if user:
        hints.append(user.lower())
    return list(dict.fromkeys(h for h in hints if len(h) >= 3))


def claude_rates_per_m(model: str):
    """Published standard USD per 1M tokens: (input, output, cache_read, cache_create)."""
    m = (model or "").lower()
    if "opus" in m:
        return (15.0, 75.0, 1.50, 18.75)
    if "haiku" in m:
        return (0.80, 4.00, 0.08, 1.00)
    return (3.0, 15.0, 0.30, 3.75)


def scan_claude_jsonl(args):
    path_str, cutoff_iso, year_prefix = args
    p = pathlib.Path(path_str)
    by_msg = {}
    tool_calls = 0
    try:
        with p.open("rb") as f:
            for raw in f:
                if b'"usage"' not in raw and b'"tool_use"' not in raw:
                    continue
                try:
                    j = json.loads(raw)
                except Exception:
                    continue
                ts_s = j.get("timestamp")
                if ts_s:
                    d_str = str(ts_s)[:10]
                    if not d_str.startswith(year_prefix):
                        continue
                    if cutoff_iso and d_str <= cutoff_iso:
                        continue
                else:
                    d_str = None
                msg = j.get("message")
                if not isinstance(msg, dict):
                    continue
                content = msg.get("content")
                if isinstance(content, list):
                    for blk in content:
                        if isinstance(blk, dict) and blk.get("type") == "tool_use":
                            tool_calls += 1
                usage = msg.get("usage")
                if isinstance(usage, dict):
                    mid = msg.get("id") or j.get("uuid") or f"row_{len(by_msg)}"
                    model = msg.get("model") or "unknown"
                    tin = int(usage.get("input_tokens") or 0)
                    tout = int(usage.get("output_tokens") or 0)
                    tcr = int(usage.get("cache_read_input_tokens") or 0)
                    tcc = int(usage.get("cache_creation_input_tokens") or 0)
                    prev = by_msg.get(mid)
                    if prev is None or tout >= prev[2]:
                        by_msg[mid] = (model, tin, tout, tcr, tcc)
    except Exception:
        return None
    models = collections.Counter()
    model_usd = collections.Counter()
    tot_in = tot_out = tot_cr = tot_cc = 0
    for model, tin, tout, tcr, tcc in by_msg.values():
        models[model] += tin + tout + tcr + tcc
        ri, ro, rcr, rcc = claude_rates_per_m(model)
        model_usd[model] += (tin * ri + tout * ro + tcr * rcr + tcc * rcc) / 1e6
        tot_in += tin
        tot_out += tout
        tot_cr += tcr
        tot_cc += tcc
    return {
        "in": tot_in, "out": tot_out, "cr": tot_cr, "cc": tot_cc,
        "tools": tool_calls, "models": dict(models), "usd": sum(model_usd.values()),
    }


def mine_claude(home: pathlib.Path, year: int, deep: bool, workers: int):
    out = {
        "present": False, "stats_cache_through": None,
        "sessions_total": 0, "sessions_post_cache": 0,
        "tokens_total": 0, "tokens_in": 0, "tokens_out": 0,
        "tokens_cache_read": 0, "tokens_cache_create": 0,
        "tokens_post_cache": 0, "tool_calls": 0, "list_api_usd": 0.0,
        "models": {}, "prompts": [],
    }
    root = home / ".claude"
    if not root.exists():
        return out
    out["present"] = True

    cutoff_iso = None
    cutoff_date = None
    models = collections.Counter()
    sc_path = root / "stats-cache.json"
    if sc_path.exists():
        try:
            sc = json.loads(sc_path.read_text(errors="replace"))
            cutoff_iso = sc.get("lastComputedDate")
            out["stats_cache_through"] = cutoff_iso
            if cutoff_iso:
                cutoff_date = datetime.date.fromisoformat(cutoff_iso)
            out["tool_calls"] += sum(int(d.get("toolCallCount") or 0) for d in sc.get("dailyActivity", []))
            for m, u in sc.get("modelUsage", {}).items():
                tin = int(u.get("inputTokens") or 0)
                tout = int(u.get("outputTokens") or 0)
                tcr = int(u.get("cacheReadInputTokens") or 0)
                tcc = int(u.get("cacheCreationInputTokens") or 0)
                tot = tin + tout + tcr + tcc
                ri, ro, rcr, rcc = claude_rates_per_m(m)
                out["list_api_usd"] += (tin * ri + tout * ro + tcr * rcr + tcc * rcc) / 1e6
                models[m] += tot
                out["tokens_in"] += tin
                out["tokens_out"] += tout
                out["tokens_cache_read"] += tcr
                out["tokens_cache_create"] += tcc
                out["tokens_total"] += tot
        except Exception:
            pass

    proj_dir = root / "projects"
    post_files = []
    if proj_dir.exists():
        for p in proj_dir.glob("*/*.jsonl"):
            try:
                dt = datetime.datetime.fromtimestamp(p.stat().st_mtime).astimezone()
            except OSError:
                continue
            if dt.year == year:
                out["sessions_total"] += 1
                if cutoff_date is None or dt.date() > cutoff_date:
                    out["sessions_post_cache"] += 1
                    post_files.append((str(p), cutoff_iso, f"{year}-"))

    if deep and post_files:
        with concurrent.futures.ProcessPoolExecutor(max_workers=workers) as ex:
            for res in ex.map(scan_claude_jsonl, post_files, chunksize=32):
                if not res:
                    continue
                tot = res["in"] + res["out"] + res["cr"] + res["cc"]
                out["tokens_in"] += res["in"]
                out["tokens_out"] += res["out"]
                out["tokens_cache_read"] += res["cr"]
                out["tokens_cache_create"] += res["cc"]
                out["tokens_total"] += tot
                out["tokens_post_cache"] += tot
                out["tool_calls"] += res["tools"]
                out["list_api_usd"] += res["usd"]
                models.update(res["models"])

    out["list_api_usd"] = round(out["list_api_usd"], 2)
    models.pop("<synthetic>", None)
    out["models"] = dict(models.most_common(12))

    hist = root / "history.jsonl"
    if hist.exists():
        for ln in hist.read_text(errors="replace").splitlines():
            try:
                j = json.loads(ln)
                dt = datetime.datetime.fromtimestamp(j["timestamp"] / 1000).astimezone()
                txt = (j.get("display") or "").strip()
            except Exception:
                continue
            if dt.year == year and txt and not txt.startswith("/") and not AUTO_PROMPT_RE.match(txt):
                out["prompts"].append(("Claude", "cli", dt, txt))
    return out


def mine_codex(home: pathlib.Path, year: int):
    out = {"present": False, "threads": 0, "tokens_total": 0, "list_api_usd": 0.0, "models": {}, "prompts": []}
    root = home / ".codex"
    if not root.exists():
        return out
    out["present"] = True

    db = root / "state_5.sqlite"
    if db.exists():
        con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
        try:
            models = collections.Counter()
            for model, ts, tok in con.execute("SELECT model, created_at, COALESCE(tokens_used,0) FROM threads WHERE created_at > 0"):
                dt = datetime.datetime.fromtimestamp(ts).astimezone()
                if dt.year != year:
                    continue
                out["threads"] += 1
                out["tokens_total"] += int(tok or 0)
                if model and "no-such-model" not in model:
                    models[model] += int(tok or 0)
            out["models"] = dict(models.most_common(10))
            # Conservative blended cached+output USD per 1M tokens for Codex threads
            out["list_api_usd"] = round((out["tokens_total"] / 1e6) * 0.65, 2)
        except Exception:
            pass
        finally:
            con.close()

    hist = root / "history.jsonl"
    if hist.exists():
        for ln in hist.read_text(errors="replace").splitlines():
            try:
                j = json.loads(ln)
                dt = datetime.datetime.fromtimestamp(j["ts"]).astimezone()
                txt = (j.get("text") or "").strip()
            except Exception:
                continue
            if dt.year == year and txt and not txt.startswith("/") and not AUTO_PROMPT_RE.match(txt):
                out["prompts"].append(("Codex", "cli", dt, txt))
    return out


def mine_gemini_cli(home: pathlib.Path, year: int):
    out = {"present": False, "conversations": 0, "steps": 0, "prompts": []}
    db = home / ".gemini/antigravity-cli/conversation_summaries.db"
    if db.exists():
        out["present"] = True
        con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
        try:
            cnt, steps = con.execute("SELECT COUNT(*), COALESCE(SUM(step_count),0) FROM conversation_summaries").fetchone()
            out["conversations"] += int(cnt or 0)
            out["steps"] += int(steps or 0)
        except Exception:
            pass
        finally:
            con.close()
    tmp_root = home / ".gemini/tmp"
    if tmp_root.exists():
        for p in tmp_root.glob("*/chats/*.json"):
            out["present"] = True
            try:
                j = json.loads(p.read_text(errors="replace"))
                msgs = j.get("messages") if isinstance(j, dict) else (j if isinstance(j, list) else [])
                out["conversations"] += 1
                for m in msgs:
                    if isinstance(m, dict) and m.get("type") == "user":
                        ts = m.get("timestamp") or ""
                        txt = str(m.get("content") or "").strip()
                        dt = datetime.datetime.fromisoformat(ts.replace("Z", "+00:00")).astimezone() if ts else None
                        if dt and dt.year == year and txt:
                            out["prompts"].append(("Gemini", "cli", dt, txt))
            except Exception:
                continue
    return out


def mine_cursor(home: pathlib.Path, year: int):
    out = {"present": False, "conversations": 0, "prompts": []}
    sys_name = platform.system()
    cands = []
    if sys_name == "Darwin":
        cands.append(home / "Library/Application Support/Cursor/User/globalStorage/state.vscdb")
    elif sys_name == "Windows":
        appdata = os.environ.get("APPDATA")
        if appdata:
            cands.append(pathlib.Path(appdata) / "Cursor/User/globalStorage/state.vscdb")
    else:
        cands.append(home / ".config/Cursor/User/globalStorage/state.vscdb")
    for db in cands:
        if not db.exists():
            continue
        out["present"] = True
        try:
            con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
            rows = con.execute("SELECT key, value FROM ItemTable WHERE key LIKE '%composer%' OR key LIKE '%aichat%'").fetchall()
            con.close()
            for _, val in rows:
                try:
                    j = json.loads(val)
                except Exception:
                    continue
                if isinstance(j, dict) and isinstance(j.get("allComposers"), list):
                    out["conversations"] += len(j["allComposers"])
        except Exception:
            pass
    return out


def mine_t3(home: pathlib.Path, year: int):
    out = {
        "present": False, "threads_total": 0, "subagents_total": 0,
        "subagents_by_provider": {}, "turn_items": {}, "stops_hit": 0,
        "agent_messages": 0, "linked_prs": 0, "antigravity_steps": 0,
        "antigravity_words": 0, "antigravity_tokens_total": 0,
        "antigravity_tokens_in": 0, "antigravity_tokens_cached": 0,
        "antigravity_tokens_out": 0, "antigravity_tokens_think": 0,
        "antigravity_list_api_usd": 0.0, "antigravity_models": {}, "prompts": [],
    }
    db = home / ".t3/userdata/statev2.sqlite"
    if not db.exists():
        return out
    out["present"] = True

    con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    try:
        out["threads_total"] = con.execute("SELECT COUNT(*) FROM orchestration_v2_projection_threads").fetchone()[0]
        sub_rows = con.execute("SELECT COALESCE(provider,'unknown'), COUNT(*) FROM orchestration_v2_projection_subagents GROUP BY 1").fetchall()
        out["subagents_by_provider"] = dict(sub_rows)
        out["subagents_total"] = sum(r[1] for r in sub_rows)
        out["turn_items"] = dict(con.execute("SELECT type, COUNT(*) FROM orchestration_v2_projection_turn_items GROUP BY 1").fetchall())
        status_map = dict(con.execute("SELECT status, COUNT(*) FROM orchestration_v2_projection_provider_turns GROUP BY 1").fetchall())
        out["stops_hit"] = status_map.get("interrupted", 0) + status_map.get("cancelled", 0)
        out["linked_prs"] = con.execute("SELECT COUNT(*) FROM projection_thread_pull_requests").fetchone()[0]

        # Mine Antigravity / Gemini turnTokenUsage (inputTokens includes cachedInputTokens)
        ag_models = collections.Counter()
        ag_in = ag_cached = ag_out = ag_think = 0
        try:
            for pj, pt_pj in con.execute("""
                SELECT pt.payload_json, pth.payload_json
                FROM orchestration_v2_projection_provider_turns pt
                JOIN orchestration_v2_projection_provider_threads pth
                  ON pth.provider_thread_id = pt.provider_thread_id
                WHERE pth.provider = 'antigravity'
            """):
                if not pj:
                    continue
                p = json.loads(pj)
                u = p.get("turnTokenUsage") or {}
                ti = int(u.get("inputTokens") or 0)
                tc = int(u.get("cachedInputTokens") or 0)
                to = int(u.get("outputTokens") or 0)
                tth = int(u.get("reasoningTokens") or 0)
                if ti + to + tth == 0:
                    continue
                ag_in += ti
                ag_cached += min(tc, ti)
                ag_out += to
                ag_think += tth
                m = p.get("model") or (json.loads(pt_pj or "{}").get("model")) or "gemini-antigravity"
                ag_models[m] += ti + to + tth
        except Exception:
            pass
        ag_uncached = max(0, ag_in - ag_cached)
        out["antigravity_tokens_in"] = ag_in
        out["antigravity_tokens_cached"] = ag_cached
        out["antigravity_tokens_out"] = ag_out
        out["antigravity_tokens_think"] = ag_think
        out["antigravity_tokens_total"] = ag_in + ag_out + ag_think
        # Gemini Pro frontier list rates: $2/M uncached in, $0.20/M cached in, $12/M out+think
        out["antigravity_list_api_usd"] = round(
            (ag_uncached / 1e6) * 2.0 + (ag_cached / 1e6) * 0.20 + ((ag_out + ag_think) / 1e6) * 12.0, 2
        )
        out["antigravity_models"] = dict(ag_models.most_common(12))

        for created_at, pj, prov in con.execute("""
            SELECT m.created_at, m.payload_json, t.default_provider
            FROM orchestration_v2_projection_messages m
            JOIN orchestration_v2_projection_threads t ON t.thread_id = m.thread_id
            WHERE m.role = 'user'
        """):
            try:
                p = json.loads(pj)
            except Exception:
                continue
            cb = p.get("createdBy")
            if cb == "agent":
                out["agent_messages"] += 1
                continue
            if cb != "user":
                continue
            txt = p.get("text") or p.get("content") or ""
            if isinstance(txt, list):
                txt = " ".join(x.get("text", "") if isinstance(x, dict) else str(x) for x in txt)
            txt = str(txt).strip()
            if not txt or txt.startswith("/") or AUTO_PROMPT_RE.match(txt):
                continue
            try:
                dt = datetime.datetime.fromisoformat(created_at.replace("Z", "+00:00")).astimezone()
            except Exception:
                continue
            if dt.year == year:
                p_norm = "Claude" if "claude" in (prov or "") else ("Codex" if "codex" in (prov or "") else "Gemini")
                out["prompts"].append((p_norm, p.get("creationSource") or "t3", dt, txt))
    except Exception:
        pass
    finally:
        con.close()

    ag_root = home / ".t3/userdata/providers/antigravity"
    if ag_root.exists():
        for p in ag_root.glob("*/antigravity-acp/brain/*/.system_generated/logs/transcript.jsonl"):
            try:
                with p.open("r", errors="replace") as f:
                    for ln in f:
                        out["antigravity_steps"] += 1
                        if '"PLANNER_RESPONSE"' in ln:
                            j = json.loads(ln)
                            c = j.get("content")
                            if isinstance(c, str):
                                out["antigravity_words"] += len(c.split())
                            elif isinstance(c, dict):
                                out["antigravity_words"] += len(str(c.get("text") or "").split())
            except Exception:
                continue
    return out


def decode_imessage_attributed_body(blob: bytes) -> str:
    """Extract UTF-8 message string from macOS typedstream attributedBody without external deps."""
    if not blob:
        return ""
    idx = blob.find(b"NSString")
    if idx < 0:
        return ""
    # Skip header bytes until length marker '+' (0x2b)
    plus = blob.find(b"+", idx)
    if plus < 0 or plus + 2 >= len(blob):
        return ""
    b0 = blob[plus + 1]
    if b0 == 0x81 and plus + 4 < len(blob):
        length = int.from_bytes(blob[plus + 2:plus + 4], "little")
        start = plus + 4
    elif b0 == 0x82 and plus + 6 < len(blob):
        length = int.from_bytes(blob[plus + 2:plus + 6], "little")
        start = plus + 6
    else:
        length = b0
        start = plus + 2
    if length <= 0 or start + length > len(blob):
        return ""
    return blob[start:start + length].decode("utf-8", "ignore").strip()


def mine_apple_mail(home: pathlib.Path, year: int):
    """Read aggregate 2026 sent/received email counts from macOS Apple Mail Envelope Index (zero PII)."""
    out = {"present": False, "sent_count": 0, "received_count": 0, "total_count": 0, "accounts_count": 0}
    if sys.platform != "darwin":
        return out
    mail_root = home / "Library/Mail"
    if not mail_root.exists():
        return out
    cands = sorted(mail_root.glob("V*/MailData/Envelope Index"), reverse=True)
    if not cands:
        return out
    db = cands[0]
    tmp_dir = pathlib.Path(tempfile.mkdtemp(prefix="yod-mail-"))
    try:
        for suf in ("", "-wal", "-shm"):
            src = pathlib.Path(str(db) + suf)
            if src.exists():
                shutil.copy2(src, tmp_dir / src.name)
        con = sqlite3.connect(f"file:{tmp_dir / db.name}?mode=ro", uri=True)
        start_ts = int(datetime.datetime(year, 1, 1, tzinfo=datetime.timezone.utc).timestamp())
        end_ts = int(datetime.datetime(year + 1, 1, 1, tzinfo=datetime.timezone.utc).timestamp())
        rows = con.execute("""
            SELECT mb.url, COUNT(*)
            FROM messages m
            JOIN mailboxes mb ON mb.ROWID = m.mailbox
            WHERE m.date_received >= ? AND m.date_received < ? AND COALESCE(m.deleted, 0) = 0
            GROUP BY mb.url
        """, (start_ts, end_ts)).fetchall()
        con.close()
        accts = set()
        for url, cnt in rows:
            u = str(url or "")
            if "://" in u:
                accts.add(u.split("://", 1)[1].split("/", 1)[0])
            if re.search(r'/(sent|sent%20messages|sent%20mail)(/|$)', u, re.I):
                out["sent_count"] += cnt
            elif not re.search(r'/(trash|deleted|junk|spam|drafts)(/|$)', u, re.I):
                out["received_count"] += cnt
        out["total_count"] = out["sent_count"] + out["received_count"]
        out["accounts_count"] = len(accts)
        out["present"] = out["total_count"] > 0
    except PermissionError:
        out["permission_needed"] = True
    except Exception:
        pass
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)
    return out


def mine_imessage(home: pathlib.Path, year: int):
    """Mine aggregate 2026 iMessage counts on macOS (zero names, numbers, or message text stored)."""
    out = {"present": False}
    db = home / "Library/Messages/chat.db"
    if not db.exists():
        return out
    tmp_dir = tempfile.mkdtemp(prefix="omni_imsg_")
    try:
        snap = pathlib.Path(tmp_dir) / "chat.db"
        try:
            shutil.copy2(db, snap)
            for ext in ("-wal", "-shm"):
                s = pathlib.Path(str(db) + ext)
                if s.exists():
                    shutil.copy2(s, pathlib.Path(str(snap) + ext))
        except PermissionError:
            return {"present": False, "permission_needed": True, "hint": "Grant Full Disk Access to Terminal/T3 to include macOS iMessage stats."}

        con = sqlite3.connect(f"file:{snap}?mode=ro", uri=True)
        # Apple CoreData epoch is 2001-01-01 UTC; modern macOS uses nanoseconds
        y0_unix = int(datetime.datetime(year, 1, 1, tzinfo=datetime.timezone.utc).timestamp())
        y1_unix = int(datetime.datetime(year + 1, 1, 1, tzinfo=datetime.timezone.utc).timestamp())
        c0_ns = (y0_unix - 978307200) * 1_000_000_000
        c1_ns = (y1_unix - 978307200) * 1_000_000_000

        rows = con.execute("""
            SELECT m.is_from_me, m.text, m.attributedBody, m.associated_message_type, cmj.chat_id
            FROM message m
            LEFT JOIN chat_message_join cmj ON cmj.message_id = m.ROWID
            WHERE m.date >= ? AND m.date < ?
            ORDER BY cmj.chat_id, m.date ASC
        """, (c0_ns, c1_ns)).fetchall()
        con.close()

        sent = received = words_sent = words_rec = 0
        please = thanks = lols = double_texts = 0
        tapbacks = collections.Counter()
        emojis = collections.Counter()
        cur_chat = None
        run_me = 0

        for is_me, txt, abody, assoc_type, chat_id in rows:
            if assoc_type in TAPBACK_MAP:
                if is_me:
                    tapbacks[TAPBACK_MAP[assoc_type]] += 1
                continue
            body = (txt or "").strip() or decode_imessage_attributed_body(abody)
            if not body:
                continue
            wc = len(body.split())
            if is_me:
                sent += 1
                words_sent += wc
                please += len(re.findall(r'\bplease\b|\bpls\b', body, re.I))
                thanks += len(re.findall(r'\bthank(?:s| you)\b|\bthx\b|\bty\b', body, re.I))
                lols += len(re.findall(r'\blol+\b|\blmao\b|\bhaha+\b', body, re.I))
                emojis.update(EMOJI_RE.findall(body))
                if chat_id == cur_chat:
                    run_me += 1
                    if run_me == 3:
                        double_texts += 1
                else:
                    cur_chat = chat_id
                    run_me = 1
            else:
                received += 1
                words_rec += wc
                cur_chat = chat_id
                run_me = 0

        out = {
            "present": (sent + received) > 0,
            "sent": sent,
            "received": received,
            "words_sent": words_sent,
            "words_received": words_rec,
            "please": please,
            "thanks": thanks,
            "lols": lols,
            "double_texts": double_texts,
            "top_tapback": tapbacks.most_common(1)[0][0] if tapbacks else "",
            "tapbacks": dict(tapbacks.most_common(6)),
            "top_emojis": [[e, c] for e, c in emojis.most_common(5)],
        }
    except Exception:
        pass
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)
    return out


def mine_shell_history(home: pathlib.Path, year: int):
    """Mine aggregate human terminal command stats (base command names only, zero arguments/secrets)."""
    cmds = []
    sources = []
    # zsh extended history
    zsh = home / ".zsh_history"
    if zsh.exists():
        sources.append("zsh")
        for ln in zsh.read_bytes().decode("utf-8", "replace").splitlines():
            m = re.match(r'^:\s*(\d+):\d+;(.*)$', ln)
            if m:
                try:
                    dt = datetime.datetime.fromtimestamp(int(m.group(1))).astimezone()
                    if dt.year != year:
                        continue
                except Exception:
                    pass
                cmds.append(m.group(2).strip())
            elif ln.strip():
                cmds.append(ln.strip())
    bash = home / ".bash_history"
    if bash.exists():
        sources.append("bash")
        for ln in bash.read_bytes().decode("utf-8", "replace").splitlines():
            s = ln.strip()
            if s and not s.startswith("#"):
                cmds.append(s)
    fish = home / ".local/share/fish/fish_history"
    if fish.exists():
        sources.append("fish")
        cur_cmd = None
        for ln in fish.read_bytes().decode("utf-8", "replace").splitlines():
            if ln.startswith("- cmd: "):
                cur_cmd = ln[7:].strip()
            elif ln.startswith("  when: ") and cur_cmd:
                try:
                    dt = datetime.datetime.fromtimestamp(int(ln[8:].strip())).astimezone()
                    if dt.year == year:
                        cmds.append(cur_cmd)
                except Exception:
                    cmds.append(cur_cmd)
                cur_cmd = None

    if not cmds:
        return {"present": False}

    base_counts = collections.Counter()
    sudo_cnt = kill_cnt = rm_rf_cnt = typo_cnt = 0
    typos = {"gti", "sl", "cd..", "pyhton", "claue", "cdx", "grpe", "exti"}
    for c in cmds:
        parts = c.split()
        if not parts:
            continue
        head = parts[0]
        if head == "sudo":
            sudo_cnt += 1
            head = parts[1] if len(parts) > 1 else "sudo"
        if re.match(r'^[a-zA-Z0-9._-]+$', head) and len(head) <= 24:
            base_counts[head] += 1
        if head in typos:
            typo_cnt += 1
        if re.search(r'\b(kill\s+-9|pkill|killall)\b', c):
            kill_cnt += 1
        if re.search(r'\brm\s+-[a-z]*r[a-z]*f|\brm\s+-[a-z]*f[a-z]*r', c):
            rm_rf_cnt += 1

    return {
        "present": True,
        "shells": sources,
        "human_commands": len(cmds),
        "top_commands": [[k, v] for k, v in base_counts.most_common(5)],
        "sudo_count": sudo_cnt,
        "kill_count": kill_cnt,
        "rm_rf_count": rm_rf_cnt,
        "typo_count": typo_cnt,
    }


def mine_browsers_and_screenshots(home: pathlib.Path, year: int):
    """Extract aggregate 2026 domain visit counts (hostnames only, zero paths/titles) + screenshot counts."""
    sys_name = platform.system()
    chromium_dbs = []
    safari_dbs = []
    if sys_name == "Darwin":
        app_sup = home / "Library/Application Support"
        for rel in [
            "Google/Chrome/*/History", "Arc/User Data/*/History",
            "BraveSoftware/Brave-Browser/*/History", "Microsoft Edge/*/History",
            "Dia/User Data/*/History",
        ]:
            chromium_dbs.extend(app_sup.glob(rel))
        saf = home / "Library/Safari/History.db"
        if saf.exists():
            safari_dbs.append(saf)
    elif sys_name == "Windows":
        local_app = pathlib.Path(os.environ.get("LOCALAPPDATA") or "")
        if local_app.exists():
            for rel in ["Google/Chrome/User Data/*/History", "BraveSoftware/Brave-Browser/User Data/*/History", "Microsoft/Edge/User Data/*/History"]:
                chromium_dbs.extend(local_app.glob(rel))
    else:
        for rel in [".config/google-chrome/*/History", ".config/chromium/*/History", ".config/BraveSoftware/Brave-Browser/*/History"]:
            chromium_dbs.extend(home.glob(rel))

    domains = collections.Counter()
    localhost_visits = 0
    web_ai_visits = 0
    total_visits = 0
    browsers_read = 0

    y0_unix = int(datetime.datetime(year, 1, 1, tzinfo=datetime.timezone.utc).timestamp())
    y1_unix = int(datetime.datetime(year + 1, 1, 1, tzinfo=datetime.timezone.utc).timestamp())
    # Chromium epoch: 1601-01-01 microseconds
    chr0 = (y0_unix + 11644473600) * 1_000_000
    chr1 = (y1_unix + 11644473600) * 1_000_000

    tmp_dir = tempfile.mkdtemp(prefix="omni_brw_")
    try:
        for idx, db in enumerate(chromium_dbs):
            snap = pathlib.Path(tmp_dir) / f"chr_{idx}.sqlite"
            try:
                shutil.copy2(db, snap)
                con = sqlite3.connect(f"file:{snap}?mode=ro", uri=True)
                rows = con.execute("""
                    SELECT u.url, COUNT(*)
                    FROM visits v JOIN urls u ON u.id = v.url
                    WHERE v.visit_time >= ? AND v.visit_time < ?
                    GROUP BY u.url
                """, (chr0, chr1)).fetchall()
                con.close()
                browsers_read += 1
            except Exception:
                continue
            for url, cnt in rows:
                try:
                    host = (urllib.parse.urlparse(url).hostname or "").lower()
                except Exception:
                    continue
                if not host:
                    continue
                total_visits += cnt
                if host in ("localhost", "127.0.0.1", "0.0.0.0") or host.endswith(".local"):
                    localhost_visits += cnt
                else:
                    bare = host[4:] if host.startswith("www.") else host
                    domains[bare] += cnt
                    if bare in WEB_AI_DOMAINS:
                        web_ai_visits += cnt

        # Safari History.db (CoreData seconds since 2001-01-01)
        saf0 = y0_unix - 978307200
        saf1 = y1_unix - 978307200
        for idx, db in enumerate(safari_dbs):
            snap = pathlib.Path(tmp_dir) / f"saf_{idx}.sqlite"
            try:
                shutil.copy2(db, snap)
                con = sqlite3.connect(f"file:{snap}?mode=ro", uri=True)
                rows = con.execute("""
                    SELECT i.url, COUNT(*)
                    FROM history_visits v JOIN history_items i ON i.id = v.history_item
                    WHERE v.visit_time >= ? AND v.visit_time < ?
                    GROUP BY i.url
                """, (saf0, saf1)).fetchall()
                con.close()
                browsers_read += 1
            except Exception:
                continue
            for url, cnt in rows:
                try:
                    host = (urllib.parse.urlparse(url).hostname or "").lower()
                except Exception:
                    continue
                if not host:
                    continue
                total_visits += cnt
                if host in ("localhost", "127.0.0.1", "0.0.0.0") or host.endswith(".local"):
                    localhost_visits += cnt
                else:
                    bare = host[4:] if host.startswith("www.") else host
                    domains[bare] += cnt
                    if bare in WEB_AI_DOMAINS:
                        web_ai_visits += cnt
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)

    # Local screenshot counts (filenames only, never image content)
    screenshots = 0
    for d in [home / "Desktop", home / "Pictures/Screenshots", home / "Screenshots", home / "Pictures"]:
        if not d.exists():
            continue
        try:
            for f in d.iterdir():
                if f.is_file() and re.search(r'screen\s?shot|capture|cleanshot', f.name, re.I):
                    dt = datetime.datetime.fromtimestamp(f.stat().st_mtime).astimezone()
                    if dt.year == year:
                        screenshots += 1
        except Exception:
            continue

    return {
        "present": total_visits > 0 or screenshots > 0,
        "browsers_read": browsers_read,
        "total_visits": total_visits,
        "localhost_visits": localhost_visits,
        "web_ai_visits": web_ai_visits,
        "top_domains": [[d, c] for d, c in domains.most_common(5)],
        "screenshots_2026": screenshots,
    }


def scan_git_repo(args):
    repo_str, year, author_filters, with_numstat = args
    r = pathlib.Path(repo_str)
    out = {}
    cmd = ["git", "-C", str(r), "log", f"--since={year}-01-01", "--no-merges", "--format=COMMIT|%H|%aI|%an|%ae"]
    if with_numstat:
        cmd.append("--numstat")
    try:
        raw = subprocess.check_output(cmd, stderr=subprocess.DEVNULL, timeout=15).decode("utf-8", "replace")
    except Exception:
        return out
    cur_sha = None; cur_ok = False; cur_dt = None; add = dele = 0
    for ln in raw.splitlines():
        if ln.startswith("COMMIT|"):
            if cur_sha and cur_ok and cur_dt:
                out[cur_sha] = (cur_dt.strftime("%Y-%m-%d"), cur_dt.hour, add, dele, r.name)
            parts = ln.split("|", 4)
            if len(parts) < 5:
                cur_sha = None; cur_ok = False; continue
            _, sha, ts_s, an, ae = parts
            cur_sha = sha; add = dele = 0
            cur_ok = (not author_filters) or any(k in (an + " " + ae).lower() for k in author_filters)
            if cur_ok:
                try:
                    cur_dt = datetime.datetime.fromisoformat(ts_s).astimezone()
                    cur_ok = cur_dt.year == year
                except Exception:
                    cur_ok = False
        elif with_numstat and cur_ok and "\t" in ln:
            parts = ln.split("\t", 2)
            if len(parts) >= 2 and parts[0].isdigit() and parts[1].isdigit():
                a, d = int(parts[0]), int(parts[1])
                if a < 50000: add += a
                if d < 50000: dele += d
    if cur_sha and cur_ok and cur_dt:
        out[cur_sha] = (cur_dt.strftime("%Y-%m-%d"), cur_dt.hour, add, dele, r.name)
    return out


def mine_git(git_dirs, year: int, author_filters, deep: bool, workers: int):
    repos = []
    for base in git_dirs:
        b = pathlib.Path(base).expanduser()
        if not b.exists():
            continue
        if (b / ".git").is_dir():
            repos.append(str(b))
        else:
            for d in sorted(b.iterdir()):
                if not d.name.startswith(".") and d.is_dir() and (d / ".git").is_dir():
                    repos.append(str(d))
    all_shas = {}
    if repos:
        with concurrent.futures.ProcessPoolExecutor(max_workers=workers) as ex:
            for res in ex.map(scan_git_repo, [(r, year, author_filters, deep) for r in repos], chunksize=8):
                for sha, tup in res.items():
                    if sha not in all_shas:
                        all_shas[sha] = tup

    by_month = collections.Counter(); by_hour = [0] * 24; repo_c = collections.Counter(); days = set()
    added = deleted = 0
    for d_iso, hr, a, d, rname in all_shas.values():
        by_month[d_iso[:7]] += 1; by_hour[hr] += 1; repo_c[rname] += 1
        days.add(datetime.date.fromisoformat(d_iso)); added += a; deleted += d
    sorted_days = sorted(days); best = run = 0; prev = None
    for day in sorted_days:
        run = run + 1 if prev and (day - prev).days == 1 else 1
        best = max(best, run); prev = day
    return {
        "present": bool(all_shas), "commits_unique": len(all_shas), "active_repos": len(repo_c),
        "active_days": len(sorted_days), "longest_streak": best,
        "lines_added": added, "lines_deleted": deleted, "lines_net": added - deleted,
        "by_month": dict(sorted(by_month.items())), "by_hour": by_hour,
    }


def mine_github(year: int):
    if not shutil.which("gh"):
        return {"present": False}
    q = f"""
    {{
      viewer {{
        login
        repositories(first: 1, ownerAffiliations: OWNER) {{ totalCount }}
        contributionsCollection(from: "{year}-01-01T00:00:00Z", to: "{year}-12-31T23:59:59Z") {{
          contributionCalendar {{
            totalContributions
            weeks {{ contributionDays {{ date contributionCount }} }}
          }}
        }}
      }}
    }}
    """
    try:
        raw = subprocess.check_output(["gh", "api", "graphql", "-f", f"query={q}"], stderr=subprocess.DEVNULL, timeout=15).decode()
        v = json.loads(raw)["data"]["viewer"]
        login = v["login"]
        cal = v["contributionsCollection"]["contributionCalendar"]
        days = [d for w in cal["weeks"] for d in w["contributionDays"] if d["date"].startswith(f"{year}-")]
        active = [d for d in days if d["contributionCount"] > 0]
        peak = max(days, key=lambda d: d["contributionCount"]) if days else {"date": "", "contributionCount": 0}
        best = run = 0
        for d in days:
            if d["contributionCount"] > 0: run += 1; best = max(best, run)
            else: run = 0
        prs_a = json.loads(subprocess.check_output(["gh", "api", f"search/issues?q=author:{login}+type:pr+created:{year}-01-01..{year}-12-31&per_page=1"], stderr=subprocess.DEVNULL, timeout=10).decode()).get("total_count", 0)
        prs_m = json.loads(subprocess.check_output(["gh", "api", f"search/issues?q=author:{login}+type:pr+is:merged+created:{year}-01-01..{year}-12-31&per_page=1"], stderr=subprocess.DEVNULL, timeout=10).decode()).get("total_count", 0)
        return {
            "present": True, "login": login, "total_contributions": cal["totalContributions"],
            "owned_repos": v["repositories"]["totalCount"], "active_days": len(active),
            "longest_streak": best, "peak_day": peak, "prs_authored": prs_a, "prs_merged": prs_m, "calendar": days,
        }
    except Exception:
        return {"present": False}


def mine_vault(home: pathlib.Path, custom_vault: str):
    if custom_vault:
        cands = [pathlib.Path(custom_vault).expanduser()]
    else:
        cands = [home / "Obsidian", home / "Documents" / "Obsidian", home / "Notes", home / "vault"]
    for v in cands:
        if v.exists() and v.is_dir():
            md_cnt = sum(1 for _ in v.rglob("*.md"))
            if md_cnt == 0:
                continue
            atlas_cnt = sum(1 for _ in (v / "atlas").rglob("*.md")) if (v / "atlas").exists() else 0
            return {"present": True, "name": v.name, "total_records": md_cnt, "atlas_records": atlas_cnt, "debates": 0}
    return {"present": False, "total_records": 0, "atlas_records": 0, "debates": 0}


def parse_web_export(path: pathlib.Path, year: int):
    texts = []
    if path.suffix.lower() == ".zip":
        with zipfile.ZipFile(path) as zf:
            for name in zf.namelist():
                if re.search(r'(^|/)(conversations(-\d+)?|MyActivity)\.json$', name, re.I):
                    texts.append(zf.read(name).decode("utf-8", "replace"))
    else:
        texts.append(path.read_text(errors="replace"))
    prompts = []
    for raw in texts:
        try: data = json.loads(raw)
        except Exception: continue
        if not isinstance(data, list): continue
        for item in data:
            if not isinstance(item, dict): continue
            if isinstance(item.get("chat_messages"), list):
                for m in item["chat_messages"]:
                    if m.get("sender") != "human": continue
                    txt = m.get("text") or " ".join(x.get("text", "") for x in (m.get("content") or []) if isinstance(x, dict))
                    try: dt = datetime.datetime.fromisoformat(str(m.get("created_at", "")).replace("Z", "+00:00")).astimezone()
                    except Exception: continue
                    if dt.year == year and txt.strip(): prompts.append(("Claude", "web_export", dt, txt.strip()))
            elif isinstance(item.get("mapping"), dict):
                for node in item["mapping"].values():
                    m = (node or {}).get("message")
                    if not m or (m.get("author") or {}).get("role") != "user": continue
                    parts = (m.get("content") or {}).get("parts") or []
                    txt = " ".join(x for x in parts if isinstance(x, str)).strip()
                    ts = m.get("create_time") or item.get("create_time") or 0
                    if ts and txt:
                        dt = datetime.datetime.fromtimestamp(ts).astimezone()
                        if dt.year == year: prompts.append(("ChatGPT", "web_export", dt, txt))
            elif "Gemini" in str(item.get("header", "")) or str(item.get("title", "")).startswith("Prompted "):
                title = re.sub(r'^Prompted\s+', '', str(item.get("title", ""))).strip()
                try: dt = datetime.datetime.fromisoformat(str(item.get("time", "")).replace("Z", "+00:00")).astimezone()
                except Exception: continue
                if dt.year == year and title: prompts.append(("Gemini", "web_export", dt, title))
    return prompts


def main():
    ap = argparse.ArgumentParser(description="Local-first 2026 AI Omni-Wrapped miner")
    ap.add_argument("--year", type=int, default=datetime.date.today().year)
    ap.add_argument("--name", default="")
    ap.add_argument("--git-dir", action="append", default=[])
    ap.add_argument("--author", action="append", default=[])
    ap.add_argument("--vault", default="")
    ap.add_argument("--sub-monthly-usd", type=float, default=400.0, help="Monthly AI subscription spend for arbitrage calculation")
    ap.add_argument("--merge-export", action="append", default=[])
    ap.add_argument("--extra-json", type=pathlib.Path, default=None)
    ap.add_argument("--skip-deep", action="store_true")
    ap.add_argument("--skip-github", action="store_true")
    ap.add_argument("--skip-browser", action="store_true")
    ap.add_argument("--skip-imessage", action="store_true")
    ap.add_argument("--out", type=pathlib.Path, required=True)
    args = ap.parse_args()

    home = pathlib.Path.home()
    workers = max(2, min(12, (os.cpu_count() or 4) - 1))
    git_dirs = args.git_dir or [str(home / d) for d in ("Dev", "Projects", "code", "src") if (home / d).exists()]
    authors = [a.lower() for a in args.author] if args.author else detect_git_author_hints()

    claude = mine_claude(home, args.year, deep=not args.skip_deep, workers=workers)
    codex = mine_codex(home, args.year)
    gemini = mine_gemini_cli(home, args.year)
    cursor = mine_cursor(home, args.year)
    t3 = mine_t3(home, args.year)
    git_stats = mine_git(git_dirs, args.year, authors, deep=not args.skip_deep, workers=workers)
    gh = {"present": False} if args.skip_github else mine_github(args.year)
    vault = mine_vault(home, args.vault)
    imessage = {"present": False} if args.skip_imessage else mine_imessage(home, args.year)
    email_stats = mine_apple_mail(home, args.year)
    shell_hist = mine_shell_history(home, args.year)
    browser = {"present": False} if args.skip_browser else mine_browsers_and_screenshots(home, args.year)

    all_prompts = claude.pop("prompts") + codex.pop("prompts") + gemini.pop("prompts") + cursor.pop("prompts") + t3.pop("prompts")
    for ep in args.merge_export:
        all_prompts.extend(parse_web_export(pathlib.Path(ep), args.year))

    by_synth = collections.Counter(x[0] for x in all_prompts)
    by_surface = collections.Counter(x[1] for x in all_prompts)
    by_hour = [0] * 24; by_dow = collections.Counter(); days = set()
    words_you = please = thanks = lols = 0; phrases = collections.Counter()

    for _, _, dt, txt in all_prompts:
        by_hour[dt.hour] += 1; by_dow[dt.strftime("%A")] += 1; days.add(dt.date())
        words_you += len(txt.split())
        please += len(re.findall(r'\bplease\b|\bpls\b', txt, re.I))
        thanks += len(re.findall(r'\bthank(?:s| you)\b|\bthx\b|\bty\b', txt, re.I))
        lols += len(re.findall(r'\blol+\b|\blmao\b|\bhaha+\b', txt, re.I))
        low = re.sub(r"\s+", " ", re.sub(r"[^a-z0-9\s']", " ", txt.lower())).strip()
        if 3 <= len(low) <= 36: phrases[low] += 1

    sorted_days = sorted(days); best_streak = run = 0; prev = None
    for d in sorted_days:
        run = run + 1 if prev and (d - prev).days == 1 else 1
        best_streak = max(best_streak, run); prev = d

    all_models = collections.Counter(claude["models"])
    all_models.update(codex["models"])
    all_models.update(t3.get("antigravity_models") or {})
    top_models = [[m, v] for m, v in all_models.most_common(8) if v > 0]

    tokens_gemini = t3.get("antigravity_tokens_total", 0)
    tokens_total = claude["tokens_total"] + codex["tokens_total"] + tokens_gemini
    words_back = int((claude["tokens_out"] + t3.get("antigravity_tokens_out", 0)) * 0.75) + t3["antigravity_words"]
    peak_hour = max(range(24), key=lambda h: by_hour[h]) if any(by_hour) else 9
    dawn_pct = round(100 * sum(by_hour[4:8]) / max(1, len(all_prompts))) if all_prompts else 0
    wknd_pct = round(100 * (by_dow["Saturday"] + by_dow["Sunday"]) / max(1, len(all_prompts))) if all_prompts else 0

    # Honest API arbitrage math
    api_gemini_usd = t3.get("antigravity_list_api_usd", 0.0)
    api_total_usd = round(claude["list_api_usd"] + codex["list_api_usd"] + api_gemini_usd, 2)
    annual_sub_usd = round(args.sub_monthly_usd * 12, 2)
    arb_mult = round(api_total_usd / max(1.0, annual_sub_usd), 1)
    cache_denom = claude["tokens_total"] + tokens_gemini
    cache_num = claude["tokens_cache_read"] + t3.get("antigravity_tokens_cached", 0)
    cache_hit_pct = round(100 * cache_num / max(1, cache_denom)) if cache_denom else 0

    # Human vs Agent shell leverage
    agent_cmds = t3["turn_items"].get("command_execution", 0) or claude["tool_calls"]
    human_cmds = shell_hist.get("human_commands", 0) if shell_hist.get("present") else 0
    leverage_ratio = round(agent_cmds / max(1, human_cmds), 1) if (agent_cmds and human_cmds) else 0

    display_name = args.name or (gh.get("login") if gh.get("present") else "") or (os.environ.get("USER") or "You")

    summary = {
        "v": 3,
        "year": args.year,
        "generated_at": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
        "name": display_name,
        "sources": {
            "claude": claude, "codex": codex, "gemini": gemini, "cursor": cursor, "t3": t3,
            "git": git_stats,
            "github": {k: v for k, v in gh.items() if k != "calendar"},
            "github_calendar": gh.get("calendar", []),
            "vault": vault,
            "imessage": imessage,
            "email": email_stats,
            "shell": shell_hist,
            "browser": browser,
            "mcp_inbox": {"present": False},
            "mcp_tasks": {"present": False},
            "fleet": [],
        },
        "totals": {
            "tokens_verified": tokens_total,
            "tokens_claude_full": claude["tokens_total"],
            "tokens_claude_post_cache": claude["tokens_post_cache"],
            "tokens_codex": codex["tokens_total"],
            "tokens_gemini": tokens_gemini,
            "api_list_usd": api_total_usd,
            "api_claude_usd": claude["list_api_usd"],
            "api_codex_usd": codex["list_api_usd"],
            "api_gemini_usd": api_gemini_usd,
            "annual_sub_usd": annual_sub_usd,
            "arbitrage_multiplier": arb_mult,
            "cache_hit_pct": cache_hit_pct,
            "words_back_est": words_back,
            "prompts_human": len(all_prompts),
            "prompts_agent_to_agent": t3["agent_messages"],
            "prompts_mobile": by_surface.get("mobile", 0),
            "words_you": words_you,
            "t3_threads": t3["threads_total"],
            "subagents_spawned": t3["subagents_total"],
            "shell_commands": t3["turn_items"].get("command_execution", 0),
            "human_shell_commands": human_cmds,
            "leverage_ratio": leverage_ratio,
            "reasoning_blocks": t3["turn_items"].get("reasoning", 0),
            "dynamic_tools": t3["turn_items"].get("dynamic_tool", 0),
            "file_edits": t3["turn_items"].get("file_change", 0),
            "compactions": t3["turn_items"].get("compaction", 0),
            "claude_tool_calls": claude["tool_calls"],
            "antigravity_steps": t3["antigravity_steps"] + gemini["steps"],
            "stops_hit": t3["stops_hit"],
            "git_commits": git_stats["commits_unique"],
            "git_repos": git_stats["active_repos"],
            "git_days": git_stats["active_days"],
            "git_streak": git_stats["longest_streak"],
            "git_lines_added": git_stats["lines_added"],
            "git_lines_deleted": git_stats["lines_deleted"],
            "git_lines_net": git_stats["lines_net"],
            "gh_contributions": gh.get("total_contributions", 0),
            "gh_owned_repos": gh.get("owned_repos", 0),
            "gh_active_days": gh.get("active_days", 0),
            "gh_streak": gh.get("longest_streak", 0),
            "gh_peak_day_date": (gh.get("peak_day") or {}).get("date", ""),
            "gh_peak_day_count": (gh.get("peak_day") or {}).get("contributionCount", 0),
            "gh_prs_authored": gh.get("prs_authored", 0),
            "gh_prs_merged": gh.get("prs_merged", 0),
            "vault_total_records": vault["total_records"],
            "vault_atlas": vault["atlas_records"],
            "debates": vault["debates"],
            "prompt_active_days": len(sorted_days),
            "prompt_streak": best_streak,
            "please": please, "thanks": thanks, "lols": lols,
        },
        "breakdowns": {
            "prompts_by_synth": dict(by_synth.most_common()),
            "subagents_by_provider": t3["subagents_by_provider"],
            "top_models": top_models,
            "by_hour_prompts": by_hour,
            "by_dow": dict(by_dow),
            "by_month_git": git_stats["by_month"],
            "peak_hour": peak_hour,
            "dawn_share_pct": dawn_pct,
            "weekend_share_pct": wknd_pct,
            "busiest_day": by_dow.most_common(1)[0][0] if by_dow else "",
            "catchphrases": [[p, c] for p, c in phrases.most_common(3)],
        },
        "editorial": {
            "persona": "The Fleet Builder",
            "persona_line": "You didn't just chat with AI in 2026. You wired it straight into your terminal and shipped.",
            "one_line": f"{tokens_total/1e9:.1f}B tokens, ~${api_total_usd:,.0f} in API compute, and {git_stats['commits_unique']:,} commits.",
            "quote_time": "", "quote_text": "", "quote_2_time": "", "quote_2_text": "",
            "top_tracks": [], "big_ideas": [],
        },
    }

    if args.extra_json and args.extra_json.exists():
        extra = json.loads(args.extra_json.read_text(errors="replace"))
        for section in ("sources", "totals", "breakdowns", "editorial"):
            if isinstance(extra.get(section), dict):
                summary[section].update(extra[section])
        if extra.get("name"):
            summary["name"] = extra["name"]

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(summary, indent=2))
    print(f"Wrote {args.out} ({args.out.stat().st_size:,} B)")


if __name__ == "__main__":
    main()
