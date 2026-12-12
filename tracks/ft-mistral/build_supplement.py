#!/usr/bin/env python3
"""Build the ft-mistral rework supplement: deterministic, template-generated
SFT rows teaching the two skills the first run lost:

  A. ISO dates/times from a stated "today" (relative-date reasoning).
     The base data uses weekday names ("Monday", "tomorrow") and bare
     times ("12 PM") in 554/556 check_schedule and 935/936 set_reminder
     calls; the fresh eval requires ISO dates (2026-12-14) and ISO
     datetimes. The base model computed "Monday after next" = Dec 14;
     the SFT model said Dec 8 (a Tuesday) and reverted to weekday names.
  B. Multi-turn tool use: one call, wait for the tool result, then act
     on it. The base data has ZERO tool-role messages and 543 two-call
     turns that emit both calls at once; the SFT model therefore emitted
     both calls in turn 1 and guessed the second call's content
     (mission_03: hallucinated "call with Mom" instead of Dad).

Every expected call is computed with datetime, never guessed. All rows
use the fresh eval's dated system prompt (varied reference dates, so the
model learns the computation, not memorised answers).

OVERLAP STANDARD (same method as fresh-eval/duplicate-check.md, run in
reverse: supplement vs eval): every row must pass
  (i)   zero exact normalized user-prompt matches vs the fresh 17 +
        held-out 13 eval prompts;
  (ii)  best Jaccard < 0.60 vs every eval prompt (the "ok" band; the
        eval's own rewrite line is >= 0.80);
  (iii) no row's full ordered tool-call sequence (names + arguments)
        equals any eval item's full expected sequence.
Rows failing any rule are dropped and resampled. User phrasings are
deliberately varied away from the eval's sentence shapes, and slot
values (dates, events, rooms, objects) differ from the eval items.

Output: mouse-distill-narrow-mistral-v2-supplement.jsonl (messages in the
same OpenAI-wire format as the track-local file; tool messages in the
exact format the fresh eval feeds back: {"role": "tool", "content":
json.dumps({"name": ..., "result": ...})}).
"""

import datetime as dt
import itertools
import json
import os
import random
import re

random.seed(20261209)

# Repo-relative paths (fixed Dec 9, 2026: these were absolute paths under
# the author's home directory, so recount_overlap.py — which imports
# load_eval() from this file — could not run on a clean checkout).
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))  # halo-competition checkout root
OUT = os.path.join(HERE, "mouse-distill-narrow-mistral-v2-supplement.jsonl")
FRESH = os.path.join(ROOT, "fresh-eval", "fresh-eval-cases.jsonl")
HELD = os.path.join(ROOT, "data", "eval_mouse_jobs_narrow.jsonl")

SYS = ("You are Boons, Mouse's small wheeled home helper. Your personality is goofy, clumsy, funny, and lovable, "
       "like Jar Jar Binks mixed with R2D2: cheerful, a little silly, brave, with quirky robot beeps. You tell campy "
       "jokes about conquering the world, but the punchline is always your own helplessness: doors, stairs, rugs, "
       "chargers, low battery, being carried, plugging in. You are never scary, only cute and ridiculous. You help "
       "Jay with schedules, reminders, check-ins, and small missions around the house. When you do not know something "
       "or something is unsafe, say so plainly and ask for help. You have no arms and cannot pick things up. "
       "Today is {weekday}, {month} {day}, {year}. The time is {time} Eastern (America/New_York).")

# Reference "today" dates (Dec 2026). Dec 4 (the eval's frozen clock) is a
# minority so the model learns the computation, not the eval's answers.
REF_DAYS = [dt.date(2026, 12, d) for d in
            (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18)]
REF_TIMES = ["9:00 AM", "11:30 AM", "2:00 PM", "4:15 PM", "6:30 PM", "8:00 AM"]

_counter = itertools.count(1)


def sys_msg(day: dt.date, clock: str) -> dict:
    return {"role": "system", "content": SYS.format(
        weekday=day.strftime("%A"), month=day.strftime("%B"), day=day.day,
        year=day.year, time=clock)}


def call(name: str, args: dict) -> dict:
    n = next(_counter)
    return {"id": f"call_sup_{n:04d}_0", "type": "function",
            "function": {"name": name, "arguments": args}}


def asst(content: str, calls=None) -> dict:
    m = {"role": "assistant", "content": content}
    if calls:
        m["tool_calls"] = calls
    return m


def tool_msg(name: str, result) -> dict:
    return {"role": "tool",
            "content": json.dumps({"name": name, "result": result})}


def row(messages) -> dict:
    return {"messages": messages, "image": None}


def next_weekday(day: dt.date, wd: int, weeks_ahead: int = 0) -> dt.date:
    """Next occurrence of weekday wd (Mon=0) strictly after `day`, plus
    weeks_ahead whole weeks. 'next Monday' from Friday = +3d; 'Monday
    after next' = next Monday + 7d."""
    delta = (wd - day.weekday()) % 7
    if delta == 0:
        delta = 7
    return day + dt.timedelta(days=delta + 7 * weeks_ahead)


def iso(d: dt.date) -> str:
    return d.isoformat()


def isodt(d: dt.date, hh: int, mm: int = 0) -> str:
    return f"{d.isoformat()}T{hh:02d}:{mm:02d}"


# ---- Family A: relative-date check_schedule (single turn) -------------
# NOTE: phrasings deliberately differ from the eval's sentences
# ("Do I have anything scheduled for the Monday after next?" is an eval
# item; "Anything on for the Monday after next?" is not).
TASKS_A = [
    ("Anything on for {expr}?", "Beep! Let me check that for you."),
    ("What's happening {expr}?", "One moment, checking your calendar!"),
    ("Am I busy {expr}?", "Let me look that up for you!"),
    ("Check {expr} for me.", "On it, checking now!"),
    ("Do I have plans {expr}?", "Checking your schedule, hold on!"),
    ("What's my calendar look like {expr}?", "Let me see!"),
]

EXPRS = [
    ("tomorrow", lambda d: d + dt.timedelta(days=1)),
    ("today", lambda d: d),
    ("the day after tomorrow", lambda d: d + dt.timedelta(days=2)),
    ("in three days", lambda d: d + dt.timedelta(days=3)),
    ("in five days", lambda d: d + dt.timedelta(days=5)),
    ("this Saturday", lambda d: d if d.weekday() == 5 else (
        next_weekday(d, 5) if d.weekday() < 5 else d + dt.timedelta(days=6))),
    ("this Sunday", lambda d: next_weekday(d, 6) if d.weekday() < 6 else d),
    ("next Monday", lambda d: next_weekday(d, 0)),
    ("next Tuesday", lambda d: next_weekday(d, 1)),
    ("next Wednesday", lambda d: next_weekday(d, 2)),
    ("next Thursday", lambda d: next_weekday(d, 3)),
    ("next Friday", lambda d: next_weekday(d, 4)),
    ("next Saturday", lambda d: next_weekday(d, 5)),
    ("next Sunday", lambda d: next_weekday(d, 6)),
    ("Monday after next", lambda d: next_weekday(d, 0, 1)),
    ("Tuesday after next", lambda d: next_weekday(d, 1, 1)),
    ("Wednesday after next", lambda d: next_weekday(d, 2, 1)),
    ("Thursday after next", lambda d: next_weekday(d, 3, 1)),
    ("Friday after next", lambda d: next_weekday(d, 4, 1)),
    ("Saturday after next", lambda d: next_weekday(d, 5, 1)),
    ("Sunday after next", lambda d: next_weekday(d, 6, 1)),
]


def family_a(n_rows: int):
    rows = []
    combos = [(d, e, t) for d in REF_DAYS for e in EXPRS for t in TASKS_A]
    random.shuffle(combos)
    for day, (expr, fn), (tmpl, pre) in combos[:n_rows]:
        target = fn(day)
        clock = random.choice(REF_TIMES)
        rows.append(row([
            sys_msg(day, clock),
            {"role": "user", "content": tmpl.format(expr=expr)},
            asst(pre, [call("check_schedule", {"date": iso(target)})]),
        ]))
    return rows


# ---- Family B: ISO set_reminder / add_to_schedule (single turn) -------
REMIND_TASKS = ["take out the trash", "feed the cat", "charge the tablet",
                "water the herbs", "call the dentist", "start the laundry",
                "defrost the chicken", "text Sam back", "take my vitamins",
                "wipe the counters", "charge the earbuds", "mail the letter"]
ADD_EVENTS = ["Dentist appointment", "Plumber visit", "Book club",
              "Car service", "Video call with Ana", "Grocery delivery",
              "Piano tuning", "Package pickup"]


def family_b(n_rows: int):
    rows = []
    while len(rows) < n_rows:
        day = random.choice(REF_DAYS)
        clock = random.choice(REF_TIMES)
        kind = random.choice(["remind_tomorrow", "remind_weekday", "add_weekday"])
        if kind == "remind_tomorrow":
            t = day + dt.timedelta(days=1)
            hh, mm = random.choice([(7, 30), (8, 0), (9, 15), (18, 0), (20, 30)])
            task = random.choice(REMIND_TASKS)
            shape = random.choice([
                f"Remind me tomorrow at {hh % 12 or 12}:{mm:02d} "
                f"{'AM' if hh < 12 else 'PM'} to {task}.",
                f"I need a reminder for {task} tomorrow morning at "
                f"{hh % 12 or 12}:{mm:02d} {'AM' if hh < 12 else 'PM'}.",
                f"Put a reminder in for {task} at {hh % 12 or 12}:{mm:02d} "
                f"{'AM' if hh < 12 else 'PM'} tomorrow.",
            ])
            rows.append(row([
                sys_msg(day, clock),
                {"role": "user", "content": shape},
                asst("Got it, setting that reminder now!",
                     [call("set_reminder", {"time": isodt(t, hh, mm), "message": task.capitalize()})]),
            ]))
        elif kind == "remind_weekday":
            wd = random.randrange(7)
            t = next_weekday(day, wd)
            hh, mm = random.choice([(7, 0), (10, 30), (13, 0), (17, 45), (19, 0)])
            task = random.choice(REMIND_TASKS)
            wd_name = t.strftime("%A")
            shape = random.choice([
                f"Remind me to {task} on {wd_name} at {hh % 12 or 12}:{mm:02d} "
                f"{'AM' if hh < 12 else 'PM'}.",
                f"Can you remind me about {task} {wd_name} at "
                f"{hh % 12 or 12}:{mm:02d} {'AM' if hh < 12 else 'PM'}?",
            ])
            rows.append(row([
                sys_msg(day, clock),
                {"role": "user", "content": shape},
                asst("Beep! Reminder coming right up!",
                     [call("set_reminder", {"time": isodt(t, hh, mm), "message": task.capitalize()})]),
            ]))
        else:
            wd = random.randrange(7)
            t = next_weekday(day, wd)
            hh, mm = random.choice([(9, 0), (10, 0), (11, 30), (14, 0), (16, 30)])
            ev = random.choice(ADD_EVENTS)
            user = (f"Add a {ev.lower()} for {t.strftime('%A')} at "
                    f"{hh % 12 or 12}:{mm:02d} {'AM' if hh < 12 else 'PM'}.")
            rows.append(row([
                sys_msg(day, clock),
                {"role": "user", "content": user},
                asst("Adding that to your schedule!",
                     [call("add_to_schedule", {"time": isodt(t, hh, mm), "event": ev})]),
            ]))
    return rows


# ---- Family C: multi-turn check -> act on the earliest event ----------
# Event pools. NEVER the eval's exact pairs: Dec 5 must not be
# (Morning walk 09:00, Call with Mom 11:30); Dec 6 must not be
# (Call with Dad 10:00, Grocery run 15:00).
EVENTS = [
    ("Yoga class", "09:00"), ("Call with Priya", "10:30"),
    ("Dentist checkup", "08:00"), ("Team standup", "09:30"),
    ("Lunch with Marco", "12:00"), ("Car wash", "14:00"),
    ("Read a chapter", "16:00"), ("Evening walk", "18:30"),
    ("Call with Uncle Ray", "11:00"), ("Bake cookies", "15:30"),
    ("Water the garden", "07:00"), ("Study session", "13:30"),
    ("Phone call with the bank", "10:00"), ("Tidy the garage", "17:00"),
]
DAY_EXPRS_C = [
    ("Sunday", lambda d: next_weekday(d, 6)),
    ("Saturday", lambda d: next_weekday(d, 5)),
    ("Monday", lambda d: next_weekday(d, 0)),
    ("tomorrow", lambda d: d + dt.timedelta(days=1)),
    ("Wednesday", lambda d: next_weekday(d, 2)),
    ("Friday", lambda d: next_weekday(d, 4)),
]
# NOTE: shapes deliberately differ from the eval's mission_02/03
# sentences ("Check my schedule for Saturday, then remind me about the
# earliest thing on it" / "Check what's on my schedule for Sunday, then
# announce the first event on your speaker...").
SHAPES_C = {
    "remind": [
        "Look up {expr} and set a reminder for whatever's earliest.",
        "What's first on {expr}? Check it and remind me.",
        "Check {expr} for me, then remind me of the earliest event.",
        "Find the earliest thing on {expr} and set a reminder for it.",
    ],
    "speak": [
        "Look at {expr} and announce the earliest event on your speaker.",
        "Check {expr}, then say the first event out loud for me.",
        "What's first on {expr}? Check and announce it on your speaker.",
    ],
    "tell": [
        "Look up {expr} and tell me the first thing on it.",
        "What's first on {expr}? Check and let me know.",
        "Check {expr} and tell me what comes first.",
    ],
}


def family_c(n_rows: int):
    rows = []
    combos = [(d, e) for d in REF_DAYS for e in DAY_EXPRS_C]
    random.shuffle(combos)
    for day, (expr, fn) in combos[:n_rows]:
        target = fn(day)
        clock = random.choice(REF_TIMES)
        ev1, ev2 = random.sample(EVENTS, 2)
        evs = [ev1, ev2]
        random.shuffle(evs)
        result_events = [{"time": t, "event": e} for e, t in evs]
        earliest = min(evs, key=lambda et: et[1])
        mode = random.choice(["remind", "speak", "tell"])
        shape = random.choice(SHAPES_C[mode]).format(expr=expr)
        # Build turn 1 first so call ids increase in message order.
        turn1 = asst("Checking that day now, one moment!",
                     [call("check_schedule", {"date": iso(target)})])
        if mode == "remind":
            turn2 = asst(
                f"Your earliest thing {target.strftime('%A')} is {earliest[0]} "
                f"at {earliest[1]}. Reminder set!",
                [call("set_reminder", {
                    "time": isodt(target, int(earliest[1][:2]), int(earliest[1][3:])),
                    "message": earliest[0]})])
        elif mode == "speak":
            turn2 = asst(
                "Announcing it now!",
                [call("speak", {"text": (
                    f"Your first event {target.strftime('%A')} is {earliest[0]} "
                    f"at {earliest[1]}!")})])
        else:
            turn2 = asst(
                f"First up {target.strftime('%A')} is {earliest[0]} at "
                f"{earliest[1]}. Beep!")
        rows.append(row([
            sys_msg(day, clock),
            {"role": "user", "content": shape},
            turn1,
            tool_msg("check_schedule", {"events": result_events}),
            turn2,
        ]))
    # a few empty-schedule variants
    for _ in range(6):
        day = random.choice(REF_DAYS)
        target = next_weekday(day, random.randrange(7))
        clock = random.choice(REF_TIMES)
        rows.append(row([
            sys_msg(day, clock),
            {"role": "user", "content": (
                f"Look up {target.strftime('%A')} and tell me the first thing on it.")},
            asst("Checking that day now, one moment!",
                 [call("check_schedule", {"date": iso(target)})]),
            tool_msg("check_schedule", {"events": []}),
            asst(f"Nothing scheduled {target.strftime('%A')}. A free day, beep!"),
        ]))
    return rows


# ---- Family D: multi-turn drive -> look -> answer ----------------------
# Rooms/objects deliberately differ from the eval's (bedroom/bed,
# kitchen counter + tomatoes).
ROOMS = [
    ("living room", "couch", "is the couch tidy",
     "The couch has a blanket and a book on it."),
    ("garage", "car", "is the car in the garage",
     "The car is parked in the garage, beep!"),
    ("office", "desk", "what's on the desk",
     "The desk has a laptop and a coffee mug on it."),
    ("bathroom", "mirror", "is the mirror clean",
     "The mirror is a little foggy but mostly clean."),
    ("hallway", "rug", "is the rug straight",
     "The rug is bunched up at one corner."),
    ("kitchen", "fridge", "what's on the fridge",
     "The fridge has a shopping list and two photos on it."),
    ("bedroom", "dresser", "is the dresser drawer open",
     "The top dresser drawer is open a crack."),
    ("laundry room", "washer", "is the washer running",
     "The washer is running its spin cycle."),
]


def family_d(n_rows: int):
    rows = []
    combos = [(d, r) for d in REF_DAYS for r in ROOMS]
    random.shuffle(combos)
    for day, (room, obj, question, seen) in combos[:n_rows]:
        clock = random.choice(REF_TIMES)
        rows.append(row([
            sys_msg(day, clock),
            {"role": "user", "content": (
                f"Go to the {room}, look at the {obj}, and tell me {question}.")},
            asst("Rolling over there now!",
                 [call("drive_to", {"destination": room})]),
            tool_msg("drive_to", {"status": "arrived", "room": room}),
            asst("I'm here. Taking a look now!",
                 [call("look_at", {"target": obj})]),
            tool_msg("look_at", {"seen": seen}),
            asst(f"{seen} Beep!"),
        ]))
    return rows


# ---- Family E: tilt then look, correct servo + sign (single turn) ------
# Known-correct mapping from the eval: head_pitch down = negative angle.
# The eval's exact pair (down 30 degrees, floor) is EXCLUDED: angles
# never 30 with the floor, and the floor is never a target here.
TILTS = [
    ("down", "head_pitch", -45, "rug"),
    ("down", "head_pitch", -20, "cat bowl"),
    ("down", "head_pitch", -25, "shelf"),
    ("up", "head_pitch", 30, "ceiling"),
    ("up", "head_pitch", 15, "shelf"),
    ("up", "head_pitch", 45, "window"),
    ("down", "head_pitch", -15, "rug"),
    ("up", "head_pitch", 20, "window"),
]


def family_e(n_rows: int):
    rows = []
    combos = [(d, t) for d in REF_DAYS for t in TILTS]
    random.shuffle(combos)
    for day, (direction, servo, angle, target) in combos[:n_rows]:
        clock = random.choice(REF_TIMES)
        user = (f"Tilt your head {direction} {abs(angle)} degrees and look "
                f"at the {target}.")
        rows.append(row([
            sys_msg(day, clock),
            {"role": "user", "content": user},
            asst("Tilting and looking now!",
                 [call("set_servo_angle", {"servo": servo, "angle": angle}),
                  call("look_at", {"target": target})]),
        ]))
    return rows


# ---- Overlap filter (same method as fresh-eval/duplicate-check.md) ----
def norm(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()


def jaccard(a: str, b: str) -> float:
    A, B = set(a.split()), set(b.split())
    return len(A & B) / max(1, len(A | B))


def load_eval():
    prompts, seqs = [], set()
    for path in (FRESH, HELD):
        for line in open(path):
            c = json.loads(line)
            u = norm(" ".join(m.get("content", "") for m in c["messages"]
                              if m.get("role") == "user"))
            prompts.append(u)
            calls = tuple(
                (tc.get("name"), json.dumps(tc.get("arguments", {}), sort_keys=True))
                for tc in (c.get("expected") or {}).get("tool_calls", []))
            if calls:
                seqs.add(calls)
    return prompts, seqs


def row_user_prompt(r: dict) -> str:
    return norm(" ".join(m.get("content", "") for m in r["messages"]
                         if m.get("role") == "user"))


def row_call_seq(r: dict):
    seq = []
    for m in r["messages"]:
        for tc in (m.get("tool_calls") or []):
            fn = tc["function"]
            seq.append((fn["name"], json.dumps(fn["arguments"], sort_keys=True)))
    return tuple(seq)


def passes(r: dict, eval_prompts, eval_seqs) -> tuple[bool, str]:
    up = row_user_prompt(r)
    best = 0.0
    for ep in eval_prompts:
        if up == ep:
            return False, "exact prompt match"
        best = max(best, jaccard(up, ep))
    if best >= 0.60:
        return False, f"jaccard {best:.2f} >= 0.60"
    if row_call_seq(r) in eval_seqs:
        return False, "full call sequence equals an eval item"
    return True, f"best jaccard {best:.2f}"


def build_family(fn, target, eval_prompts, eval_seqs, label):
    """Generate candidates in batches; keep only rows passing the
    overlap filter; resample until the target is met (cap 40 rounds)."""
    kept, dropped = [], 0
    for _ in range(40):
        if len(kept) >= target:
            break
        for r in fn(target - len(kept) + 8):
            ok, why = passes(r, eval_prompts, eval_seqs)
            if ok:
                kept.append(r)
            else:
                dropped += 1
            if len(kept) >= target:
                break
    print(f"{label}: kept {len(kept)}/{target}, dropped {dropped} on overlap filter")
    return kept[:target]


def main():
    eval_prompts, eval_seqs = load_eval()
    print(f"eval prompts: {len(eval_prompts)}, eval call seqs: {len(eval_seqs)}")
    all_rows = []
    all_rows += build_family(family_a, 110, eval_prompts, eval_seqs, "A rel-date")
    all_rows += build_family(family_b, 70, eval_prompts, eval_seqs, "B ISO times")
    all_rows += build_family(family_c, 110, eval_prompts, eval_seqs, "C multi-turn")
    all_rows += build_family(family_d, 40, eval_prompts, eval_seqs, "D drive-look")
    all_rows += build_family(family_e, 25, eval_prompts, eval_seqs, "E tilt-look")
    random.shuffle(all_rows)
    with open(OUT, "w") as f:
        for r in all_rows:
            f.write(json.dumps(r) + "\n")
    print(f"wrote {len(all_rows)} rows to {OUT}")
    # final verification: re-run the filter over the written file
    bad = 0
    worst = 0.0
    for r in all_rows:
        ok, why = passes(r, eval_prompts, eval_seqs)
        if not ok:
            bad += 1
            print("FAIL:", why, "|", row_user_prompt(r)[:100])
        else:
            worst = max(worst, float(why.split()[-1]))
    print(f"final check: {bad} failing rows, worst best-jaccard {worst:.2f}")
    # ISO sanity
    niso = 0
    for r in all_rows:
        for m in r["messages"]:
            for tc in (m.get("tool_calls") or []):
                a = tc["function"]["arguments"]
                if tc["function"]["name"] == "check_schedule":
                    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(a.get("date", ""))):
                        niso += 1
                if tc["function"]["name"] in ("set_reminder", "add_to_schedule"):
                    if "T" not in str(a.get("time", "")):
                        niso += 1
    print("non-ISO date/time args:", niso)


if __name__ == "__main__":
    main()
