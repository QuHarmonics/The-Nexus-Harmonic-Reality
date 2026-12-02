#!/usr/bin/env python3
"""
flatten_chats.py - turn claude.ai chat exports into chronological training JSONL.

Input  : a .json file or a directory of .json files. Each file may be
         - one conversation: {"metadata": {...}, "messages": [...]}
         - a list of such conversations
Output : <out>/train.jsonl, <out>/holdout.jsonl, <out>/stats.json

Usage:
  python flatten_chats.py INPUT --out data/                       # everything
  python flatten_chats.py INPUT --out data/ --no-assistant        # your turns only
  python flatten_chats.py INPUT --out data/ --tools full          # keep tool results too
  python flatten_chats.py INPUT --out data/ --holdout 5           # last 5 convos held out

Chat-format records (default):
  {"messages":[{"role":"system|user|assistant","content":"..."}], "meta":{...}}
With --no-assistant, records are plain text of your turns only:
  {"text":"...", "meta":{...}}
"""
import argparse, json, os, sys
from pathlib import Path


# ---------- loading ----------

def iter_conversations(path):
    p = Path(path)
    files = sorted(p.rglob("*.json")) if p.is_dir() else [p]
    for f in files:
        try:
            data = json.loads(f.read_text(encoding="utf-8"))
        except Exception as e:
            print(f"skip {f}: {e}", file=sys.stderr)
            continue
        items = data if isinstance(data, list) else [data]
        for c in items:
            if isinstance(c, dict) and isinstance(c.get("messages"), list):
                yield f.name, c
            else:
                print(f"skip item in {f}: no 'messages' list", file=sys.stderr)


# ---------- formatting ----------

def clip(s, n):
    s = s or ""
    return s if len(s) <= n else s[:n] + f"\n...[truncated {len(s) - n} chars]"


def render_tool_use(b):
    name, inp = b.get("name", "tool"), b.get("input", {}) or {}
    if name == "bash_tool":
        return f"```bash\n{inp.get('command', '')}\n```"
    if name == "create_file":
        return f"[create_file {inp.get('path', '')}]\n```\n{inp.get('file_text', '')}\n```"
    if name == "str_replace":
        return (f"[str_replace {inp.get('path', '')}]\n"
                f"--- old\n{inp.get('old_str', '')}\n+++ new\n{inp.get('new_str', '')}")
    if name == "view":
        return f"[view {inp.get('path', '')}]"
    return f"[{name}] " + json.dumps(inp, ensure_ascii=False)[:500]


def render_message(m, a):
    """Return the text for one message, honoring options. '' if nothing to keep."""
    parts = []
    for b in m.get("content", []) or []:
        t = b.get("type")
        if t == "text":
            parts.append(b.get("text", ""))
        elif t == "thinking" and a.thinking:
            parts.append("<thinking>\n" + b.get("text", "") + "\n</thinking>")
        elif t == "tool_use" and a.tools in ("code", "full"):
            parts.append(render_tool_use(b))
        elif t == "tool_result" and a.tools == "full":
            parts.append("[result]\n" + clip(b.get("text", ""), a.max_result_chars))
    if not parts and m.get("text"):           # older exports keep text at top level
        parts.append(m["text"])
    return "\n\n".join(p for p in parts if p.strip()).strip()


def conversation_turns(conv, a):
    """Ordered list of (role, text); consecutive same-role messages are merged."""
    turns = []
    for m in sorted(conv["messages"], key=lambda x: (x.get("created_at") or "", int(x.get("index") or 0))):
        role = "user" if m.get("sender") == "human" else "assistant"
        if role == "assistant" and a.no_assistant:
            continue
        text = render_message(m, a)
        if not text:
            continue
        if turns and turns[-1][0] == role:
            turns[-1] = (role, turns[-1][1] + "\n\n" + text)
        else:
            turns.append((role, text))
    return turns


def chunk_turns(turns, max_chars):
    """Split at turn boundaries so each chunk stays under max_chars (one oversized turn stays whole)."""
    chunks, cur, size = [], [], 0
    for role, text in turns:
        if cur and size + len(text) > max_chars:
            chunks.append(cur)
            cur, size = [], 0
        cur.append((role, text))
        size += len(text)
    if cur:
        chunks.append(cur)
    return chunks


# ---------- main ----------

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input")
    ap.add_argument("--out", default="data")
    ap.add_argument("--no-assistant", action="store_true", help="keep only your turns (plain text records)")
    ap.add_argument("--thinking", action="store_true", help="include assistant thinking blocks (default off)")
    ap.add_argument("--tools", choices=["none", "code", "full"], default="code",
                    help="none: prose only | code: + code/commands the assistant ran | full: + tool outputs")
    ap.add_argument("--max-result-chars", type=int, default=1500)
    ap.add_argument("--max-chars", type=int, default=32000, help="max chars per training record (~8k tokens)")
    ap.add_argument("--holdout", type=int, default=3, help="number of LAST conversations held out for eval")
    a = ap.parse_args()

    convs = []
    for fname, c in iter_conversations(a.input):
        msgs = c["messages"]
        if not msgs:
            continue
        start = min((m.get("created_at") or "") for m in msgs)
        title = (c.get("metadata") or {}).get("title") or fname
        convs.append((start, title, c))
    convs.sort(key=lambda x: x[0])           # chronological: preserves the "waves"

    os.makedirs(a.out, exist_ok=True)
    n_hold = min(a.holdout, max(len(convs) - 1, 0)) if convs else 0
    split_at = len(convs) - n_hold

    stats = {"conversations": len(convs), "train_records": 0, "holdout_records": 0,
             "train_chars": 0, "holdout_chars": 0, "options": vars(a)}
    with open(Path(a.out) / "train.jsonl", "w", encoding="utf-8") as ftr, \
         open(Path(a.out) / "holdout.jsonl", "w", encoding="utf-8") as fho:
        for i, (start, title, c) in enumerate(convs):
            held = i >= split_at
            turns = conversation_turns(c, a)
            for k, chunk in enumerate(chunk_turns(turns, a.max_chars)):
                meta = {"title": title, "start": start, "chunk": k, "conv_index": i}
                if a.no_assistant:
                    text = "\n\n".join(t for _, t in chunk)
                    rec, n = {"text": text, "meta": meta}, len(text)
                else:
                    msgs = [{"role": "system", "content": f"Session: {title} ({start[:10]})"}]
                    msgs += [{"role": r, "content": t} for r, t in chunk]
                    rec, n = {"messages": msgs, "meta": meta}, sum(len(x["content"]) for x in msgs)
                (fho if held else ftr).write(json.dumps(rec, ensure_ascii=False) + "\n")
                key = "holdout" if held else "train"
                stats[f"{key}_records"] += 1
                stats[f"{key}_chars"] += n

    (Path(a.out) / "stats.json").write_text(json.dumps(stats, indent=2))
    tot = stats["train_chars"] + stats["holdout_chars"]
    print(f"{stats['conversations']} conversations -> "
          f"{stats['train_records']} train / {stats['holdout_records']} holdout records, "
          f"{tot:,} chars (~{tot // 4:,} tokens)")


if __name__ == "__main__":
    main()
