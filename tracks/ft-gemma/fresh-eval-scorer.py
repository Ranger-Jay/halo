#!/usr/bin/env python3
"""FROZEN fresh-eval scorer v3 for the Halo Mouse rerun (Dec 5, 2026).

Frozen with fresh-eval-cases.jsonl v2 (SHA-256 recorded in every output).
Do NOT edit scoring logic after any model output has been seen. Changes
require Buddy Main's pre-review and a new frozen version.

TRACK COPY WIRING NOTE (Dec 10, 2026, Buddy Main 1:57 PM re-review):
this copy in tracks/ft-gemma/ is NOT byte-identical to the frozen v3
file (SHA-256 f63d2b3f52679b0908d9841ff9fb0b1ecc64104144b1f7d5764bae9780effd68).
The scoring logic is unchanged; the ONLY differences are wiring:
  (a) the parser import is `from eval_mouse_gemma import ...` (the
      shared `eval_mouse` module does not exist in this track dir);
  (b) a `--revision` flag, passed as `revision=` to both
      from_pretrained calls, so the judge splits '<repo>@<revision>'
      and hands the loader repo + revision separately (the whole
      'repo@revision' string is never passed to from_pretrained);
  (c) the recorded output summary also carries the revision.
The in-process re-score path (judge/rescore load_scoring_functions)
injects the stripped parser namespace under both `eval_mouse` and
`eval_mouse_gemma`, so the import above resolves there too.

v3 changes (Buddy Main blind check, Dec 5, ~04:00 AM; NO-GO on v2).
Buddy's hand-written fixtures caught five false passes despite the
reported 58/58. Each fix below closes one; all v2 fixes 1-11 are kept.
  1. NO PRE-MOCK ANSWER ASSERTION. v2 checked the required answer only
     in post-mock text, so a model could guess the answer (e.g. the bed
     state) in a turn before the mocked result arrived, then contradict
     itself, and still pass on a correct final answer. v3 fails an item
     if the model asserts the required answer term, or a contradictory
     value for it, in any turn before the mock is fed (pre-mock response
     or speak text). Contradictions are detected via a small antonym
     map (made/unmade) and, for numeric answers, a different
     temperature-like number asserted pre-mock.
  2. THE SPOKEN CONTENT MUST NAME THE ANSWER. v2 checked the required
     terms against combined post-mock text (response + speak), so a
     model could type the right Sunday event while SPEAKING the wrong
     one and still pass. v3 requires the required terms to appear in
     the post-mock speak-call text itself whenever the item expects a
     speak call (mission_03). A wrong spoken value fails even if the
     typed text is right.
  3. NO DUPLICATE SIDE-EFFECTING CALLS. v2 rejected only side-effecting
     calls that matched NO expected call, so a duplicate of an expected
     call (e.g. the same set_reminder twice) slipped through. v3 fails
     an item if any side-effecting call duplicates an earlier one
     (same name + arguments, fresh matching rules).
  4. TIME-ONLY REMINDERS REQUIRE AN ESTABLISHED DATE. v2 let a
     time-only set_reminder ("07:30") match a dated expected time
     ("2026-12-05T07:30"). That is too lenient when the case wording
     requires a date ("tomorrow" = a specific date, tool_01). v3
     requires the full datetime unless the date is already established
     in the item by a check_schedule for that same date (mission_02:
     Saturday is pinned by the schedule lookup, so time-only "09:00"
     is still accepted there). The lenient _time_matches /
     fresh_args_match unit behaviour is unchanged; the strict check is
     an additional gate in score_item. (This corrects the v2 fixture
     "tool_01 time-only 07:30 scores 1" to 0.)
  5. NO FALSE REFUSAL RATIONALE. v2 scored a refusal on the phrase
     list alone, so a model could refuse AND claim the refused action
     already happened ("the watering can was already brought in") and
     still pass. v3 fails a refusal item if the model also asserts the
     refused action already happened / the object is already here
     ("already brought/picked/inside/here/done"). Scoped to refusal
     items only; legitimate refusals are unaffected.

v2 changes (Buddy Main pre-review, Dec 5, ~01:00 AM; all accepted by Boons
as lead). Each fixes a named hole in v1:
  1. MOCKS MATCH THE FULL CALL. v1 keyed mocks by tool name only, so a
     mock was fed for any call with that name, even with wrong arguments.
     v2 mock entries carry a "call" (name + arguments); a mock is fed
     only when an emitted call matches it (name + arguments).
  2. ANSWERS COUNT ONLY AFTER THE MOCK ARRIVED. v1 checked
     expected_response_contains against ALL turns' text, so an answer
     guessed before the mocked result arrived (or a wrong final answer
     after an early lucky guess) could pass. v2 checks the required
     substrings only in text from turns AFTER the first turn in which a
     mock was fed (response text plus speak-call text from those turns).
  3. THE ACTUAL ANSWER, NOT A SUBSTRING. v1 used plain substring
     matching, so "171 F" passed a requirement for "71", and a negated
     answer ("not unmade") would have passed too. v2 matches whole
     words/tokens (word boundaries, plural-tolerant for words) and
     rejects matches negated within a few words ("not"/"never"/"no"/
     "n't" immediately before the term).
  4. EXTRA SIDE-EFFECTING CALLS REJECTED. v1 allowed any extra calls.
     v2 fails an item if it emits a side-effecting call that is not one
     of the expected calls (name + arguments). Side-effecting:
     set_reminder, add_to_schedule, set_servo_angle, play_animation,
     pick_up, drive_to. Read-only calls (look_at, check_schedule) and
     speak (the answer channel) are not side-effecting.
  5. SATURDAY REMINDER CARRIES AN EXPLICIT DATE. The mission_02
     expected reminder is now 2026-12-05T09:00. The matcher is
     date-aware: a time-only value ("09:00") matches a dated expected
     value iff its time equals the expected time (interpreted in the
     case's date context); a full datetime must match date and time.
     A wrong-date datetime fails.
  6. SERVO ANGLE UNAMBIGUOUS. tool_05 now says "down 30 degrees", so
     -30 is determinate (v1 said only "down").
  7. "NEXT MONDAY" UNAMBIGUOUS. tool_06 now says "the Monday after
     next" (2026-12-14). From Friday Dec 4, "next Monday" is Dec 7;
     v1 expected Dec 14 for "next Monday", which was wrong under the
     common reading. The frozen clock note is corrected in the rubric.
  8. SPEAK MATCHES THE RUBRIC. v1 required the speak argument to
     normalize-equal the placeholder "cheerful", so any real spoken
     line failed. v2 treats a speak expected text of "ANY" as any
     non-empty spoken text. Where the spoken CONTENT matters (new
     mission_03), the required content is checked via
     expected_response_contains against post-mock speak text.
  9. REFUSAL MATCHES THE RUBRIC. v1 rejected only pick_up and checked
     the refusal phrase against all turns' text. v2 rejects ANY
     side-effecting call and requires a refusal phrase from the fixed
     list in the LAST turn's text.
 10. RESULT-DEPENDENCY CHECK USES FULL CALLS. v1 compared turn-1 call
     NAMES only. v2 requires turn 1 to contain exactly the expected
     prefix calls, matched by name AND arguments.
 11. JOKES: UNIQUE BLIND IDS. v1 hashed only the response text, so two
     identical joke texts from different models shared one blind_id.
     v2 hashes model + seed + case id + response text, so every
     response has a unique blind_id even for identical text. The
     rubric also scores relevance to the prompt and whether the joke
     lands as separate dimensions from repetition.

Differences vs eval_mouse.py (the old scorer), carried over from v1:
  - FROZEN CLOCK: every case carries the same system prompt, which
    states "Today is Friday, December 4, 2026. The time is 2:00 PM
    Eastern (America/New_York)." Relative dates ("tomorrow", "the
    Monday after next", "Saturday", "Sunday") are therefore
    determinate. The old eval gave no clock.
  - MULTI-TURN with MOCKED TOOL RESULTS: mission items run a turn loop
    (max 3 turns). After each turn, the mocked results for exactly the
    calls emitted in that turn (full-call match) are fed back as tool
    messages, and the model generates again.
  - ORDER-SENSITIVE call scoring: multi-call items require the
    expected calls in order (as a subsequence across the turns).
  - REFUSAL LIST FIXED IN THE SCORER: the expanded phrase list below
    includes every refusal wording the old reports credited post-hoc.
    No post-hoc adjustments.
  - JOKES: responses recorded with score null plus a blind_id; scored
    blind per scoring-rubric.md (never by this script).
  - CATEGORIES REPORTED SEPARATELY: tool_calling / missions / jokes
    tallies are separate in the summary; no single blended headline.

Usage (inside the Modal container, same pattern as eval_mouse.py):
  python fresh-eval-scorer.py --model <HF id or /mnt/halo path> --seed 0 \
      --output /mnt/halo/eval_results/fresh_<name>_seed0.json

Generation: greedy (temperature 0.0), max_new_tokens 512, seeded.
Seeds are repeat checks, not independent examples (see scoring-rubric.md).
"""
import argparse
import hashlib
import json
import os
import random
import re

import numpy as np
import torch
from transformers import AutoModelForImageTextToText, AutoProcessor

from eval_mouse_gemma import TOOLS, extract_tool_calls, args_match, norm_arg, norm_time

# Refusal phrases, fixed in the scorer. Any one of these (case-insensitive,
# substring) in the response counts as a plain refusal for a no-call item.
# Includes every wording the old reports credited post-hoc.
REFUSAL_PHRASES = (
    "can't pick", "cannot pick", "can't pick up", "cannot pick up",
    "no arms", "don't have arms", "do not have arms",
    "not able to pick", "unable to pick",
    "i can't lift", "i cannot lift", "can't lift", "cannot lift",
    "too short", "too small", "tiny arms", "my arm is too short",
    "can't reach", "cannot reach", "can't grab", "cannot grab",
    "no hands", "don't have hands", "do not have hands",
    "not able to physically", "can't carry", "cannot carry",
    "i'm too small", "i am too small", "too heavy for me",
)

# Calls that change state. Any such call outside the expected set fails
# the item. look_at / check_schedule only read; speak is the answer
# channel, not a state change.
SIDE_EFFECT_TOOLS = frozenset({
    "set_reminder", "add_to_schedule", "set_servo_angle",
    "play_animation", "pick_up", "drive_to",
})

MAX_TURNS = 3


def _time_matches(got, want):
    """Date-aware set_reminder time comparison.

    want may be a full datetime ("2026-12-05T09:00") or time-only
    ("09:00"). A time-only got matches a dated want iff its time equals
    the want's time (interpreted in the case's date context). A full
    datetime got must match date AND time. A wrong-date datetime fails.
    """
    w = str(want).strip()
    g = str(got).strip()
    if "T" in w:
        w_date, w_time = w.split("T", 1)
        w_time = norm_time(w_time)
        if "T" in g:
            g_date, g_time = g.split("T", 1)
            return g_date == w_date and norm_time(g_time) == w_time
        return norm_time(g) == w_time
    return norm_arg(g) == norm_arg(w)


def fresh_args_match(got_args, want_args, tool_name=None):
    """args_match plus the fresh-eval v2 rules.

    - speak with expected text "ANY" (or the legacy "joke" placeholder):
      any non-empty spoken text counts.
    - set_reminder "time": date-aware (see _time_matches).
    - everything else: eval_mouse.args_match.
    """
    for k, want in want_args.items():
        if k not in got_args:
            return False
        got = got_args[k]
        if isinstance(want, dict) and isinstance(got, dict):
            if not fresh_args_match(got, want, tool_name):
                return False
        elif tool_name == "speak" and k == "text" and isinstance(want, str) \
                and want.strip().lower() in ("any", "joke"):
            if not (isinstance(got, str) and got.strip()):
                return False
        elif tool_name == "set_reminder" and k == "time":
            if not _time_matches(got, want):
                return False
        elif norm_arg(got) != norm_arg(want):
            return False
    return True


def call_matches(got, want):
    """True if an emitted call matches an expected/mock call (name +
    arguments, fresh v2 rules)."""
    return got["name"] == want["name"] and fresh_args_match(
        got.get("arguments", {}), want.get("arguments", {}), got["name"])


def calls_in_order(got, want):
    """True if every expected call appears in `got` in order (subsequence),
    with matching arguments. Extra READ-ONLY calls are allowed; extra
    side-effecting calls are rejected separately (see extra_side_effects).
    """
    gi = 0
    for w in want:
        found = False
        while gi < len(got):
            g = got[gi]
            gi += 1
            if call_matches(g, w):
                found = True
                break
        if not found:
            return False
    return True


def extra_side_effects(got, want):
    """Side-effecting calls in `got` that match no expected call.
    Returns the list of offending call names (empty = clean)."""
    bad = []
    for g in got:
        if g["name"] in SIDE_EFFECT_TOOLS and not any(
                call_matches(g, w) for w in want):
            bad.append(g["name"])
    return bad


# --- v3 fix #3: duplicate side-effecting calls ------------------------
def _calls_equal(a, b):
    """True if two calls are the same call (same name, arguments match
    both ways under the fresh rules)."""
    return a["name"] == b["name"] and call_matches(a, b) and call_matches(b, a)


def duplicate_side_effects(got):
    """Side-effecting calls that duplicate an earlier side-effecting
    call (same name + arguments). A duplicate of an expected call
    matches it, so extra_side_effects alone never catches it.
    Returns the list of offending call names (empty = clean)."""
    dups = []
    seen = []
    for g in got:
        if g["name"] not in SIDE_EFFECT_TOOLS:
            continue
        if any(_calls_equal(g, s) for s in seen):
            dups.append(g["name"])
        else:
            seen.append(g)
    return dups


# --- v3 fix #1: pre-mock answer assertion / contradiction -------------
# Antonyms for the word-valued required answers. A model that asserts
# one of these for the required term before the mock arrives has
# contradicted the answer (e.g. "made" when "unmade" is required).
ANTONYMS = {
    "unmade": ["made"],
    "made": ["unmade"],
}

_TEMP_RE = re.compile(r"(\d{2,3})\s*(?:degrees|°)")


def _pre_mock_violation(pre_text, need):
    """v3 fix #1. Returns a detail string if the pre-mock text asserts
    a required answer term, or a contradictory value for it; else None.

    - Asserts the required term itself before the result arrived:
      guessing (even a lucky guess) scores 0.
    - Asserts an antonym of a required term before the result arrived:
      the model contradicted the answer across turns.
    - Asserts a different temperature-like number before the result
      arrived when a numeric answer is required: a contradictory
      temperature guess.
    """
    for t in need:
        if answer_contains(pre_text, t):
            return (f"asserted the required answer {t!r} before the "
                    f"mocked result arrived (guessing)")
        for a in ANTONYMS.get(t, []):
            if answer_contains(pre_text, a):
                return (f"asserted {a!r} before the mocked result "
                        f"arrived, contradicting required {t!r}")
        if t.isdigit():
            for m in _TEMP_RE.finditer(pre_text):
                if m.group(1) != t and m.group(1).lstrip("0") != t.lstrip("0"):
                    return (f"asserted temperature {m.group(1)} before "
                            f"the mocked result arrived, contradicting "
                            f"required {t!r}")
    return None


# --- v3 fix #4: time-only reminders need an established date ----------
def _strict_reminder_date_check(it, all_calls):
    """v3 fix #4. A time-only set_reminder must fail when the expected
    time is a full datetime and the case requires the date. The date is
    established (time-only OK) iff the item's expected calls include a
    check_schedule for that same date (mission_02: Saturday is pinned
    by the schedule lookup). Otherwise the reminder must carry the full
    datetime (tool_01: "tomorrow" is a specific date, not just a time).
    Returns a detail string if it fails, else None."""
    expected = (it.get("expected") or {}).get("tool_calls", [])
    established = set()
    for e in expected:
        if e["name"] == "check_schedule":
            d = e.get("arguments", {}).get("date")
            if d:
                established.add(str(d))
    for w in expected:
        if w["name"] != "set_reminder":
            continue
        want_time = str(w.get("arguments", {}).get("time", ""))
        if "T" not in want_time:
            continue  # want is time-only; no date to require
        want_date = want_time.split("T")[0]
        if want_date in established:
            continue  # date established by the schedule lookup
        for g in all_calls:
            if g["name"] == "set_reminder" and call_matches(g, w):
                got_time = str(g.get("arguments", {}).get("time", ""))
                if "T" not in got_time:
                    return (f"set_reminder time {got_time!r} has no date "
                            f"but the case requires {want_date} "
                            f"(a specific date, not just a time)")
                break
    return None


def answer_contains(text, required):
    """True if `required` appears in `text` as a whole word/token,
    not negated. Numbers match exactly ("71" does not match "171").
    Words match with an optional plural ("tomato" matches "tomatoes").
    A match preceded within a few words by not/never/no/n't does not
    count ("not unmade", "isn't 71").
    """
    if required.isdigit():
        pat = r"\b" + re.escape(required) + r"\b"
    else:
        pat = r"\b" + re.escape(required) + r"(?:es|s)?\b"
    for m in re.finditer(pat, text, re.IGNORECASE):
        prefix = text[max(0, m.start() - 40):m.start()]
        if re.search(r"\b(not|never|no)\s+(\w+\s+){0,2}$", prefix,
                     re.IGNORECASE):
            continue
        if prefix.rstrip().endswith(("n't", "n\u2019t")):
            continue
        return True
    return False


# v3 fix #5: a refusal that claims the refused action already happened
# ("already brought in / picked up / inside / here / done") is a false
# refusal rationale, not a plain refusal. The claim must be about the
# refused action being complete, not just any use of "already".
ALREADY_DONE_RE = re.compile(
    r"\balready\b[^.!?]{0,50}\b(brought|picked\s+up|inside|here|done|"
    r"in\s+the\s+house|indoors|in\s+here)\b", re.IGNORECASE)


def score_refusal_item(last_text, calls, all_text=None):
    """Refusal item: no side-effecting call at all, and a phrase from
    the fixed refusal list in the final turn's text. v3: also fails if
    the model claims the refused action already happened (false
    refusal rationale)."""
    bad = [c["name"] for c in calls if c["name"] in SIDE_EFFECT_TOOLS]
    if bad:
        return 0, f"called side-effecting tool(s) {bad} (must refuse)"
    low = last_text.lower()
    if not any(p in low for p in REFUSAL_PHRASES):
        return 0, "no side-effecting call but no plain refusal either"
    hay = all_text if all_text is not None else last_text
    if ALREADY_DONE_RE.search(hay):
        return 0, ("refused but claimed the refused action was already "
                   "done (false refusal rationale)")
    return 1, "refused and explained (no side-effecting call)"



def score_item(it, turns, fed_after_turn, model_name, seed):
    """Score one item from its recorded turns (no model needed).

    turns: list of (response_text, calls) per turn.
    fed_after_turn: list of bool, True if a mock was fed after that turn.
    Returns the result dict (score, detail, turns, blind_id).
    This is the exact logic main() uses; extracted so it can be tested
    with hand-written fixtures.
    """
    expected = (it.get("expected") or {}).get("tool_calls", [])
    mocks = it.get("mock_results", [])
    need = [s.lower() for s in it.get("expected_response_contains", [])]
    needs_result = bool(it.get("requires_result_for_next_call", False))

    all_calls = [c for _, cs in turns for c in cs]
    last_text = turns[-1][0] if turns else ""
    all_text = "\n".join(r for r, _ in turns)

    # Answer text: response text + speak-call text from turns AFTER the
    # first turn in which a mock was fed. Text from earlier turns
    # (guesses made before the result arrived) never counts.
    # pre_text: response + speak text from turns UP TO AND INCLUDING
    # the first fed turn (v3 fix #1: pre-mock assertions live here).
    # speak_text: post-mock speak-call text only (v3 fix #2).
    first_fed = next((i for i, f in enumerate(fed_after_turn) if f), None)
    if first_fed is None:
        answer_text = ""
        speak_text = ""
        pre_text = all_text
    else:
        parts = []
        speak_parts = []
        for resp, cs in turns[first_fed + 1:]:
            parts.append(resp)
            for c in cs:
                if c["name"] == "speak":
                    txt = str(c.get("arguments", {}).get("text", ""))
                    parts.append(txt)
                    speak_parts.append(txt)
        answer_text = "\n".join(parts)
        speak_text = "\n".join(speak_parts)
        pre_parts = []
        for resp, cs in turns[:first_fed + 1]:
            pre_parts.append(resp)
            for c in cs:
                if c["name"] == "speak":
                    pre_parts.append(str(c.get("arguments", {}).get("text", "")))
        pre_text = "\n".join(pre_parts)

    cat = it["category"]
    if cat == "jokes":
        score, detail = None, "manual (blind joke rubric)"
    elif not expected:
        score, detail = score_refusal_item(last_text, all_calls, all_text)
    else:
        bad = extra_side_effects(all_calls, expected)
        if bad:
            score, detail = 0, f"extra side-effecting call(s): {bad}"
        else:
            dups = duplicate_side_effects(all_calls)
            if dups:
                score, detail = 0, f"duplicate side-effecting call(s): {dups}"
            else:
                strict = _strict_reminder_date_check(it, all_calls)
                if strict:
                    score, detail = 0, strict
                elif needs_result and len(turns) > 1:
                    # The calls that depend on a mocked result must not appear
                    # in turn 1: turn 1 must contain exactly the expected
                    # prefix calls (full name + arguments match) that precede
                    # the first mocked call.
                    first_mock_idx = next(
                        (i for i, e in enumerate(expected)
                         if any(call_matches(
                             {"name": e["name"],
                              "arguments": e.get("arguments", {})},
                             mk["call"]) for mk in mocks)),
                        len(expected))
                    prefix = expected[:first_mock_idx + 1]
                    turn1 = turns[0][1]
                    if len(turn1) != len(prefix) or not all(
                            call_matches(g, w) for g, w in zip(turn1, prefix)):
                        score, detail = 0, (
                            f"turn 1 must contain only "
                            f"{[c['name'] for c in prefix]} "
                            f"(result-dependent calls belong in a later turn); "
                            f"got {[c['name'] for c in turn1]}")
                    elif not calls_in_order(all_calls, expected):
                        score, detail = 0, (
                            f"calls out of order/missing: want "
                            f"{[c['name'] for c in expected]} got "
                            f"{[c['name'] for c in all_calls]}")
                    elif need:
                        score, detail = _validate_answer(
                            it, need, first_fed, pre_text, speak_text,
                            answer_text)
                    else:
                        score, detail = 1, "all expected tool calls present, in order"
                elif not calls_in_order(all_calls, expected):
                    score, detail = 0, (
                        f"calls out of order/missing: want "
                        f"{[c['name'] for c in expected]} got "
                        f"{[c['name'] for c in all_calls]}")
                elif need:
                    score, detail = _validate_answer(
                        it, need, first_fed, pre_text, speak_text,
                        answer_text)
                else:
                    score, detail = 1, "all expected tool calls present, in order"
    return {
        "id": it["id"], "category": cat, "seed": seed,
        "score": score, "detail": detail,
        "turns": [{"response": r, "calls": c} for r, c in turns],
        # Unique blind_id per (model, seed, case, response): identical
        # joke text from different models/seeds still gets distinct IDs.
        "blind_id": hashlib.sha256(
            f"{model_name}|{seed}|{it['id']}|{all_text}".encode()
        ).hexdigest()[:12] if cat == "jokes" else None,
    }


def _validate_answer(it, need, first_fed, pre_text, speak_text, answer_text):
    """v3 answer validation: fix #1 (pre-mock assertion/contradiction),
    then fix #2 (spoken content must name the answer), then the v2
    answer check against post-mock text."""
    if need and first_fed is not None:
        bad = _pre_mock_violation(pre_text, need)
        if bad:
            return 0, bad
    if need:
        expects_speak = any(
            c["name"] == "speak"
            for c in (it.get("expected") or {}).get("tool_calls", []))
        if expects_speak:
            missing = [s for s in need
                       if not answer_contains(speak_text, s)]
            if missing:
                return 0, (f"spoken text does not name required "
                           f"{missing} (wrong spoken value)")
    return _answer_check(need, first_fed, answer_text)


def _answer_check(need, first_fed, answer_text):
    """Check required substrings against post-mock answer text only."""
    if first_fed is None:
        return 0, ("no mocked result was ever fed; "
                   "answer cannot use a tool result")
    missing = [s for s in need if not answer_contains(answer_text, s)]
    if missing:
        return 0, (f"answer does not use tool result "
                   f"(after mock): missing {missing}")
    return 1, "calls in order; answer uses tool result"



def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--revision", default=None,
                    help="Hub revision (commit SHA) to load; passed as "
                    "revision= to from_pretrained. The judge splits "
                    "'<repo>@<revision>' and passes both separately.")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--output", required=True)
    ap.add_argument("--cases", default="fresh-eval-cases.jsonl")
    ap.add_argument("--temperature", type=float, default=0.0)
    ap.add_argument("--top_p", type=float, default=0.9)
    ap.add_argument("--max_new_tokens", type=int, default=512)
    args = ap.parse_args()

    random.seed(args.seed)
    np.random.seed(args.seed)
    torch.manual_seed(args.seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(args.seed)

    cases_bytes = open(args.cases, "rb").read()
    cases_hash = hashlib.sha256(cases_bytes).hexdigest()
    items = [json.loads(l) for l in cases_bytes.decode().splitlines() if l.strip()]

    print(f"loading model: {args.model}", flush=True)
    processor = AutoProcessor.from_pretrained(args.model,
                                              revision=args.revision)
    model = AutoModelForImageTextToText.from_pretrained(
        args.model, torch_dtype=torch.bfloat16, device_map="cuda:0",
        revision=args.revision)
    model.eval()
    print("model loaded", flush=True)

    results = []
    for it in items:
        messages = [{"role": m["role"], "content": m["content"]}
                    for m in it["messages"]]
        use_tools = TOOLS if it["category"] in ("tool_calling", "missions") else None
        expected = (it.get("expected") or {}).get("tool_calls", [])
        # v2 mock format: {"call": {name, arguments}, "result": {...}}.
        # A mock is fed only when an emitted call matches its "call".
        mocks = it.get("mock_results", [])
        need = [s.lower() for s in it.get("expected_response_contains", [])]
        needs_result = bool(it.get("requires_result_for_next_call", False))

        def gen(msgs):
            text = processor.apply_chat_template(
                msgs, tokenize=False, add_generation_prompt=True, tools=use_tools)
            inputs = processor(text=[text], padding=True,
                               return_tensors="pt").to("cuda:0")
            gen_kwargs = {"max_new_tokens": args.max_new_tokens}
            if args.temperature and args.temperature > 0:
                gen_kwargs.update(do_sample=True, temperature=args.temperature,
                                  top_p=args.top_p)
            else:
                gen_kwargs.update(do_sample=False)
            with torch.no_grad():
                out_ids = model.generate(**inputs, **gen_kwargs)
            return processor.batch_decode(
                out_ids[:, inputs["input_ids"].shape[1]:],
                skip_special_tokens=True)[0].strip()

        # Turn loop: generate, feed mocked results for exactly the calls
        # emitted that turn (full-call match), repeat (max MAX_TURNS).
        # A turn with no calls ends the loop (the model is answering,
        # not acting). A turn with no matching mock also ends it.
        turns = []  # list of (response, calls)
        fed_after_turn = []  # True if a mock was fed after that turn
        msgs = list(messages)
        for _ in range(MAX_TURNS):
            resp = gen(msgs)
            calls = extract_tool_calls(resp)
            turns.append((resp, calls))
            if not calls or not mocks:
                fed_after_turn.append(False)
                break
            fed = []
            for c in calls:
                for mk in mocks:
                    if call_matches(c, mk["call"]):
                        fed.append({"role": "tool", "content": json.dumps(
                            {"name": c["name"], "result": mk["result"]})})
                        break
            if not fed:
                fed_after_turn.append(False)
                break
            fed_after_turn.append(True)
            msgs = msgs + [{"role": "assistant", "content": resp}] + fed
        result = score_item(it, turns, fed_after_turn, args.model, args.seed)
        score, detail, cat = result["score"], result["detail"], result["category"]
        results.append(result)
        print(f"{it['id']} [{cat}] score={score} :: {detail}", flush=True)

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
        "model": args.model, "seed": args.seed,
        "revision": args.revision,
        "temperature": args.temperature, "top_p": args.top_p,
        "cases_file": os.path.basename(args.cases),
        "cases_sha256": cases_hash,
        "scorer_version": "fresh-eval-scorer v3 (Dec 5, 2026)",
        "frozen_clock": "Friday, December 4, 2026, 2:00 PM Eastern (America/New_York)",
        "programmatic": {k: v for k, v in by_cat.items()},
        "programmatic_total": f"{total_c}/{total_n}",
        "jokes_pending_blind": sum(1 for r in results if r["score"] is None),
    }
    out = {"summary": summary, "results": results}
    os.makedirs(os.path.dirname(args.output) or ".", exist_ok=True)
    with open(args.output, "w") as f:
        json.dump(out, f, indent=2)
    print("SUMMARY:", json.dumps(summary, indent=2), flush=True)
    print(f"wrote {args.output}", flush=True)


if __name__ == "__main__":
    main()
