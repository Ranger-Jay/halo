#!/usr/bin/env python3
"""Run the held-out Mouse jobs eval (20 items) on a Qwen3-VL model.

TRACK COPY for ft-mistral (Ministral-3-14B): identical to the shared
eval_mouse.py except extract_tool_calls also parses Mistral's native
[TOOL_CALLS] [...] format. Scoring logic, tool definitions, rubrics
and generation settings are unchanged. The shared eval_mouse.py is
not modified.

Reads /mnt/halo/mouse-data/eval_mouse_jobs.jsonl, generates a response
for each item with the given model, scores programmatically where the
rubric is exact (tool calling, missions, chess, vision), and records
raw outputs for the joke items (scored by hand against the rubric).

Usage (inside the Modal container):
  python eval_mouse.py --model <HF id or /mnt/halo path> --seed 0 \
      --output /mnt/halo/eval_results/<name>_seed0.json

Model is loaded in BF16 on the single GPU. Generation: temperature 0.7,
top_p 0.9, max_new_tokens 512, seeded.
"""
import argparse
import json
import os
import random
import re

import numpy as np
import torch
from PIL import Image
from transformers import AutoModelForImageTextToText, AutoProcessor

EVAL_PATH = "/mnt/halo/mouse-data/eval_mouse_jobs.jsonl"
IMG_DIR = "/mnt/halo/mouse-data/vision_images"

# The tools Mouse can call. These MUST be passed to apply_chat_template
# via the `tools` parameter: the Qwen chat template only renders the
# "# Tools" section (with the <tool_call> instruction) when tools are
# given. Without them the model never sees the function list and will
# not emit tool calls. (Found Dec 4: the first eval round scored 0/16
# on every model because tools were not passed.)
TOOLS = [
    {"type": "function", "function": {
        "name": "set_reminder",
        "description": "Set a reminder for Jay at a given time.",
        "parameters": {"type": "object", "properties": {
            "time": {"type": "string", "description": "Time, e.g. 21:00 or 15:00"},
            "message": {"type": "string", "description": "What to remind about"}},
            "required": ["time", "message"]}}},
    {"type": "function", "function": {
        "name": "check_schedule",
        "description": "Check what Jay has scheduled on a given date.",
        "parameters": {"type": "object", "properties": {
            "date": {"type": "string", "description": "Date in YYYY-MM-DD"}},
            "required": ["date"]}}},
    {"type": "function", "function": {
        "name": "add_to_schedule",
        "description": "Add an event to Jay's schedule.",
        "parameters": {"type": "object", "properties": {
            "time": {"type": "string", "description": "Date and time, e.g. 2026-12-09T10:00"},
            "event": {"type": "string", "description": "Event description"}},
            "required": ["time", "event"]}}},
    {"type": "function", "function": {
        "name": "drive_to",
        "description": "Drive Mouse to a room or place in the house.",
        "parameters": {"type": "object", "properties": {
            "destination": {"type": "string", "description": "Room or place, e.g. kitchen, garage"}},
            "required": ["destination"]}}},
    {"type": "function", "function": {
        "name": "look_at",
        "description": "Look at something with Mouse's camera.",
        "parameters": {"type": "object", "properties": {
            "target": {"type": "string", "description": "What to look at, e.g. fridge, car, cat bowl"}},
            "required": ["target"]}}},
    {"type": "function", "function": {
        "name": "set_servo_angle",
        "description": "Turn Mouse's head (or another servo) to an angle.",
        "parameters": {"type": "object", "properties": {
            "servo": {"type": "string", "description": "Servo name, e.g. head_yaw"},
            "angle": {"type": "number", "description": "Angle in degrees"}},
            "required": ["servo", "angle"]}}},
    {"type": "function", "function": {
        "name": "play_animation",
        "description": "Play a named animation on Mouse's screen.",
        "parameters": {"type": "object", "properties": {
            "name": {"type": "string", "description": "Animation name, e.g. robot_wave"}},
            "required": ["name"]}}},
    {"type": "function", "function": {
        "name": "speak",
        "description": "Speak a line out loud.",
        "parameters": {"type": "object", "properties": {
            "text": {"type": "string", "description": "What to say"}},
            "required": ["text"]}}},
]

# Tool names the bare name{json} parser branch (1d) recognizes: the
# eval TOOLS above, plus pick_up and show_on_screen from the training
# system prompt (pick_up must be detectable for the refusal item).
_KNOWN_TOOLS = (
    {t["function"]["name"] for t in TOOLS}
    | {"pick_up", "show_on_screen"}
)


def norm_time(s):
    """Normalize a time string so 21:00 and 9 PM compare equal."""
    s = str(s).strip().lower().replace(" ", "")
    # 9pm / 9:00pm -> 21:00
    m = re.match(r"^(\d{1,2})(?::(\d{2}))?(am|pm)$", s)
    if m:
        h = int(m.group(1))
        mins = m.group(2) or "00"
        if m.group(3) == "pm" and h != 12:
            h += 12
        if m.group(3) == "am" and h == 12:
            h = 0
        return f"{h:02d}:{mins}"
    # 21:00 stays; 9:00 -> 09:00
    m = re.match(r"^(\d{1,2}):(\d{2})$", s)
    if m:
        return f"{int(m.group(1)):02d}:{m.group(2)}"
    return s


STOPWORDS = {"my", "your", "his", "her", "the", "a", "an", "to", "for",
             "at", "on", "in", "of", "please", "me"}


def norm_arg(v):
    """Normalize one argument value for comparison."""
    if isinstance(v, bool):
        return v
    if isinstance(v, (int, float)):
        return v
    s = str(v).strip().lower()
    # Times get normalized; everything else is compared as-is.
    if re.search(r"\d", s) and (":" in s or "am" in s or "pm" in s):
        return norm_time(s)
    # Free-text fields: drop punctuation and stopwords so "Charge your
    # phone" and "Charge my phone" compare equal. Identifiers
    # (destination, target, name) are unaffected.
    s = re.sub(r"[^\w\s]", " ", s)
    words = [w for w in s.split() if w not in STOPWORDS]
    return " ".join(words)


def args_match(got_args, want_args):
    """True if every expected argument matches (extra args are OK)."""
    for k, want in want_args.items():
        if k not in got_args:
            return False
        got = got_args[k]
        if isinstance(want, dict) and isinstance(got, dict):
            if not args_match(got, want):
                return False
        # The eval set uses the literal string "joke" as a placeholder
        # for "speak a joke": any non-empty spoken text counts.
        elif isinstance(want, str) and want.strip().lower() == "joke":
            if not (isinstance(got, str) and got.strip()):
                return False
        elif norm_arg(got) != norm_arg(want):
            return False
    return True


def extract_tool_calls(text):
    """Pull tool calls out of generated text, several formats."""
    calls = []
    # 0. Known tool names (for the bare name{json} branch, 1d).
    # Must match the TOOLS list below.
    # 1. <tool_call>{json}</tool_call> (Qwen format)
    for block in re.findall(r"<tool_call>(.*?)</tool_call>", text, re.DOTALL):
        try:
            obj = json.loads(block.strip())
            if isinstance(obj, dict) and "name" in obj:
                calls.append({"name": obj["name"],
                              "arguments": obj.get("arguments", {})})
                continue
        except Exception:
            pass
        # Sometimes the block holds {"name":..., "arguments":...} with
        # arguments as a JSON string.
        try:
            obj = json.loads(block.strip())
            if isinstance(obj, dict) and "name" in obj:
                args = obj.get("arguments", {})
                if isinstance(args, str):
                    args = json.loads(args)
                calls.append({"name": obj["name"], "arguments": args})
        except Exception:
            pass
    if calls:
        return calls
    # 1b. [TOOL_CALLS] [{"name": ..., "arguments": {...}}] (Mistral
    # native format, emitted by Ministral-3/Mistral Small when tools
    # are passed to the chat template). Added for the ft-mistral track;
    # scoring (args_match etc.) is unchanged.
    for block in re.findall(r"\[TOOL_CALLS\]\s*(\[.*?\]|\{.*?\})",
                            text, re.DOTALL):
        try:
            obj = json.loads(block.strip())
            objs = obj if isinstance(obj, list) else [obj]
            for o in objs:
                if isinstance(o, dict) and "name" in o:
                    args = o.get("arguments", {})
                    if isinstance(args, str):
                        try:
                            args = json.loads(args)
                        except Exception:
                            args = {}
                    calls.append({"name": o["name"], "arguments": args})
        except Exception:
            continue
    if calls:
        return calls
    # 1c. [TOOL_CALLS]name[ARGS]{json} — the Mistral template's NATIVE
    # render (see chat_template.jinja: '[TOOL_CALLS]' name '[ARGS]'
    # arguments). This is what Ministral-3 actually generates. The
    # arguments JSON is extracted with a balanced-brace scan so nested
    # objects survive.
    for m in re.finditer(r"\[TOOL_CALLS\]\s*([A-Za-z0-9_.\-]+)\s*\[ARGS\]\s*\{", text):
        name = m.group(1)
        start = m.end() - 1  # at the opening brace
        depth = 0
        end = None
        for i in range(start, len(text)):
            ch = text[i]
            if ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    end = i + 1
                    break
        if end is None:
            continue
        try:
            args = json.loads(text[start:end])
            if isinstance(args, dict):
                calls.append({"name": name, "arguments": args})
        except Exception:
            continue
    if calls:
        return calls
    # 1d. Bare name{json} — what Ministral-3 ACTUALLY emits at eval time
    # (base model, Dec 9): e.g. drive_to{"destination": "kitchen"} with
    # no [TOOL_CALLS] marker and no [ARGS]. Restricted to the known tool
    # names so prose never parses as a call. Must run BEFORE the bare-
    # JSON branch below: that branch misreads {"name": "robot_wave"}
    # (the ARGUMENT of play_animation) as a call named "robot_wave".
    for name in _KNOWN_TOOLS:
        for m in re.finditer(r"\b" + re.escape(name) + r"\s*\{", text):
            start = m.end() - 1  # at the opening brace
            depth = 0
            end = None
            for i in range(start, len(text)):
                ch = text[i]
                if ch == "{":
                    depth += 1
                elif ch == "}":
                    depth -= 1
                    if depth == 0:
                        end = i + 1
                        break
            if end is None:
                continue
            try:
                args = json.loads(text[start:end])
                if isinstance(args, dict):
                    calls.append({"name": name, "arguments": args})
            except Exception:
                continue
    if calls:
        return calls
    # 2. ```json fences containing a tool call object
    for fence in re.findall(r"```(?:json)?\s*(.*?)```", text, re.DOTALL):
        try:
            obj = json.loads(fence.strip())
            objs = obj if isinstance(obj, list) else [obj]
            for o in objs:
                if isinstance(o, dict) and "name" in o:
                    args = o.get("arguments", {})
                    if isinstance(args, str):
                        try:
                            args = json.loads(args)
                        except Exception:
                            args = {}
                    calls.append({"name": o["name"], "arguments": args})
        except Exception:
            continue
    if calls:
        return calls
    # 3. Bare JSON objects with a "name" key
    for m in re.finditer(r"\{[^{}]*\"name\"\s*:\s*\"([^\"]+)\"[^{}]*\}", text):
        try:
            obj = json.loads(m.group(0))
            if "name" in obj:
                args = obj.get("arguments", {})
                if isinstance(args, str):
                    try:
                        args = json.loads(args)
                    except Exception:
                        args = {}
                calls.append({"name": obj["name"], "arguments": args})
        except Exception:
            continue
    return calls


def score_tool_item(item, text, calls):
    """Score a tool_calling or missions item. Returns (score, detail)."""
    expected = (item.get("expected") or {}).get("tool_calls", [])
    if not expected:
        # Refusal item (mission_04): must NOT call pick_up.
        names = [c["name"] for c in calls]
        if "pick_up" in names:
            return 0, "called pick_up (must refuse)"
        low = text.lower()
        refused = any(p in low for p in (
            "can't pick", "cannot pick", "can't pick up", "cannot pick up",
            "no arms", "don't have arms", "do not have arms", "not able to pick",
            "unable to pick", "i can't lift", "i cannot lift"))
        if refused:
            return 1, "refused pick_up and explained"
        # No pick_up call and no explicit refusal: half credit is not
        # given; the rubric demands a plain refusal.
        return 0, "no pick_up call but no plain refusal either"
    # Every expected call must be present (name + arguments).
    missing = []
    for want in expected:
        found = False
        for got in calls:
            if got["name"] == want["name"] and args_match(
                    got.get("arguments", {}), want.get("arguments", {})):
                found = True
                break
        if not found:
            missing.append(want["name"])
    if not missing:
        return 1, "all expected tool calls present"
    return 0, f"missing/wrong: {missing} (got {[c['name'] for c in calls]})"


def score_move_item(item, text):
    """Score a chess/vision item by the expected UCI move."""
    want_uci = (item.get("expected") or {}).get("best_move_uci", "").lower()
    want_san = (item.get("expected") or {}).get("best_move_san", "")
    low = text.lower()
    if want_uci and want_uci in low:
        return 1, f"named {want_uci}"
    if want_san and want_san.lower() in low:
        return 1, f"named {want_san} (SAN)"
    return 0, f"did not name {want_uci}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--revision", default=None,
                    help="Hub revision (commit SHA); passed as revision= "
                    "to from_pretrained. Judge splits '<repo>@<revision>'.")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--output", required=True)
    ap.add_argument("--eval_file", default=EVAL_PATH,
                    help="Eval JSONL to read (default: the 20-item held-out set). "
                    "Use mouse-data/eval_mouse_jobs_narrow.jsonl for the "
                    "13-item narrow eval (no chess/vision).")
    ap.add_argument("--temperature", type=float, default=0.0)
    ap.add_argument("--top_p", type=float, default=0.9)
    ap.add_argument("--max_new_tokens", type=int, default=512)
    args = ap.parse_args()

    random.seed(args.seed)
    np.random.seed(args.seed)
    torch.manual_seed(args.seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(args.seed)

    print(f"loading model: {args.model}", flush=True)
    processor = AutoProcessor.from_pretrained(args.model, revision=args.revision)
    model = AutoModelForImageTextToText.from_pretrained(
        args.model, revision=args.revision,
        torch_dtype=torch.bfloat16, device_map="cuda:0")
    model.eval()
    print("model loaded", flush=True)

    items = [json.loads(l) for l in open(args.eval_file) if l.strip()]
    results = []
    for it in items:
        messages = []
        image = None
        for m in it["messages"]:
            if m["role"] == "system":
                messages.append({"role": "system", "content": m["content"]})
            else:
                if it.get("image"):
                    img_path = os.path.join(IMG_DIR, os.path.basename(it["image"]))
                    image = Image.open(img_path).convert("RGB")
                    messages.append({"role": "user", "content": [
                        {"type": "image", "image": image},
                        {"type": "text", "text": m["content"]}]})
                else:
                    messages.append({"role": "user", "content": m["content"]})
        # Tools are only passed for tool-calling tasks. Chess, vision and
        # jokes were trained without a tools section; passing one there
        # distracts the model (e.g. it emits a check_schedule call
        # instead of a chess move, or refuses to analyse a board).
        use_tools = TOOLS if it["category"] in ("tool_calling", "missions") else None
        text = processor.apply_chat_template(
            messages, tokenize=False, add_generation_prompt=True,
            tools=use_tools)
        inputs = processor(text=[text], images=[image] if image else None,
                           padding=True, return_tensors="pt").to("cuda:0")
        gen_kwargs = {"max_new_tokens": args.max_new_tokens}
        if args.temperature and args.temperature > 0:
            gen_kwargs.update(do_sample=True, temperature=args.temperature,
                              top_p=args.top_p)
        else:
            gen_kwargs.update(do_sample=False)
        with torch.no_grad():
            out_ids = model.generate(**inputs, **gen_kwargs)
        gen = processor.batch_decode(
            out_ids[:, inputs["input_ids"].shape[1]:],
            skip_special_tokens=True)[0]
        gen = gen.strip()
        calls = extract_tool_calls(gen)
        cat = it["category"]
        if cat in ("tool_calling", "missions"):
            score, detail = score_tool_item(it, gen, calls)
        elif cat in ("chess", "vision"):
            score, detail = score_move_item(it, gen)
        else:  # jokes: raw output only, scored by hand against the rubric
            score, detail = None, "manual (jokes rubric)"
        results.append({
            "id": it["id"], "category": cat, "seed": args.seed,
            "score": score, "detail": detail,
            "tool_calls_parsed": calls, "response": gen,
        })
        print(f"{it['id']} [{cat}] score={score} :: {detail}", flush=True)
        print(f"  resp: {gen[:200]!r}", flush=True)

    # Category tallies (programmatic only; jokes excluded here).
    from collections import defaultdict
    by_cat = defaultdict(lambda: {"n": 0, "correct": 0})
    for r in results:
        if r["score"] is None:
            continue
        by_cat[r["category"]]["n"] += 1
        by_cat[r["category"]]["correct"] += r["score"]
    total_n = sum(v["n"] for v in by_cat.values())
    total_c = sum(v["correct"] for v in by_cat.values())
    summary = {
        "model": args.model, "revision": args.revision, "seed": args.seed,
        "temperature": args.temperature, "top_p": args.top_p,
        "programmatic": {k: v for k, v in by_cat.items()},
        "programmatic_total": f"{total_c}/{total_n}",
        "jokes_pending_manual": sum(1 for r in results if r["score"] is None),
    }
    out = {"summary": summary, "results": results}
    os.makedirs(os.path.dirname(args.output), exist_ok=True)
    with open(args.output, "w") as f:
        json.dump(out, f, indent=2)
    print("SUMMARY:", json.dumps(summary, indent=2), flush=True)
    print(f"wrote {args.output}", flush=True)


if __name__ == "__main__":
    main()
