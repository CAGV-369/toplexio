#!/usr/bin/env python3
"""Toplexio engine: history, scoring, plan, spaced repetition, item bank, mock tests and dashboard.

Standard library only. Every command prints JSON so Claude can read the result.
The student's folder holds all state; the plugin folder holds code and the shared item bank.

Usage: python3 toplexio.py --dir STUDENT_DIR <command> [options]
Run with --help to list commands.
"""
import argparse
import datetime as dt
import glob
import json
import math
import os
import random
import sys

ENGINE_DIR = os.path.dirname(os.path.abspath(__file__))
PLUGIN_ROOT = os.path.dirname(ENGINE_DIR)
VERSION = "0.5.0"

# --------------------------------------------------------------------------- scale
# TOEFL ITP Level 1 section scales and the CEFR cut scores ETS publishes
# (https://www.ets.org/toefl/itp/scoring.html). Raw-to-scaled conversion tables are not
# public, so Toplexio uses a linear approximation and always labels results as estimates.
SECTIONS = ["listening", "structure", "reading"]
SCALE = {
    "listening": {"min": 31, "max": 68, "items": 50, "cefr": {"B1": 46, "B2": 55, "C1": 62}},
    "structure": {"min": 31, "max": 68, "items": 40, "cefr": {"B1": 43, "B2": 53, "C1": 64}},
    "reading": {"min": 31, "max": 67, "items": 50, "cefr": {"B1": 41, "B2": 55, "C1": 60}},
}
TOTAL = {"min": 310, "max": 677, "cefr": {"B1": 433, "B2": 543, "C1": 620}}
MOCK_BLUEPRINT = {
    "listening": {"A": 30, "B": 8, "C": 12},
    "structure": {"completion": 15, "error": 25},
    "reading": {"passages": 5, "per_passage": 10},
}
MOCK_MINUTES = {"listening": 35, "structure": 25, "reading": 55}

DEFAULT_CONFIG = {
    "version": VERSION,
    "target_score": 550,
    "exam_date": None,
    "study_days": ["mon", "tue", "wed", "thu", "fri", "sat"],
    "minutes_per_day": 60,
    "speaking": True,
    "ui_language": "en",
    "native_language": None,
    "audio_accent": "american",
    "start_mode": None,  # "diagnostic" or "baseline"
    "video_language": None,  # language of the video scripts; defaults to ui_language
    "video_scripts": True,  # offer a short video script after each lesson (publishing is always optional)
}
DAY_KEYS = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]


# --------------------------------------------------------------------------- helpers
def now_iso():
    return dt.datetime.now().astimezone().isoformat(timespec="seconds")


def today():
    return dt.date.today()


def parse_date(s):
    return dt.date.fromisoformat(str(s)[:10])


def out(obj):
    if WARNINGS and isinstance(obj, dict):
        obj = dict(obj, warnings=list(WARNINGS))
    json.dump(obj, sys.stdout, ensure_ascii=False, indent=2)
    sys.stdout.write("\n")


def fail(msg, **extra):
    out(dict({"ok": False, "error": msg}, **extra))
    sys.exit(1)


class CorruptFile(Exception):
    pass


def read_json(path, default=None):
    if not os.path.exists(path):
        return default
    try:
        with open(path, encoding="utf-8-sig") as f:
            return json.load(f)
    except (json.JSONDecodeError, UnicodeDecodeError) as e:
        raise CorruptFile(f"{path}: {e}")


def read_state(path, default, check):
    """Read a state file; if it is corrupt or has the wrong shape, keep a backup and start from the default."""
    try:
        data = read_json(path, None)
    except CorruptFile:
        data = "__corrupt__"
    if data is None:
        return default
    if data == "__corrupt__" or not check(data):
        backup = path + ".corrupt-" + dt.datetime.now().strftime("%Y%m%d%H%M%S")
        os.replace(path, backup)
        WARNINGS.append(f"{os.path.basename(path)} was damaged; a backup was saved as {os.path.basename(backup)} and it was reset.")
        return default
    return data


WARNINGS = []


def write_json(path, data):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    os.replace(tmp, path)


def scaled(section, correct, total):
    s = SCALE[section]
    if total <= 0:
        return None
    pct = max(0.0, min(1.0, correct / total))
    return round(s["min"] + pct * (s["max"] - s["min"]))


def total_from_sections(sc):
    if any(sc.get(k) is None for k in SECTIONS):
        return None
    return round(sum(sc[k] for k in SECTIONS) * 10 / 3)


def cefr_section(section, value):
    if value is None:
        return None
    cuts = SCALE[section]["cefr"]
    for lvl in ("C1", "B2", "B1"):
        if value >= cuts[lvl]:
            return lvl
    return "A2"


def cefr_total(value):
    if value is None:
        return None
    for lvl in ("C1", "B2", "B1"):
        if value >= TOTAL["cefr"][lvl]:
            return lvl
    return "A2"


def section_targets(target_total):
    """Split a total target into section targets, keeping each inside its scale."""
    need = target_total * 3 / 10
    base = {k: need / 3 for k in SECTIONS}
    # reading tops out at 67, give the remainder to the other two
    if base["reading"] > SCALE["reading"]["max"]:
        extra = base["reading"] - SCALE["reading"]["max"]
        base["reading"] = SCALE["reading"]["max"]
        base["listening"] += extra / 2
        base["structure"] += extra / 2
    return {k: round(min(SCALE[k]["max"], v)) for k, v in base.items()}


# --------------------------------------------------------------------------- student folder
class Student:
    def __init__(self, root):
        self.root = os.path.abspath(root)

    def p(self, *parts):
        return os.path.join(self.root, *parts)

    @property
    def config(self):
        try:
            cfg = read_json(self.p("config.json"), None)
        except CorruptFile:
            fail("config_corrupt", hint="config.json is not valid JSON. Fix it or delete it and run init/setup again.")
        if cfg is None:
            return None
        if not isinstance(cfg, dict):
            fail("config_corrupt", hint="config.json must be a JSON object.")
        return normalize_config(cfg)

    def save_config(self, cfg):
        write_json(self.p("config.json"), cfg)

    def log(self, etype, **data):
        ev = {"ts": now_iso(), "type": etype}
        ev.update({k: v for k, v in data.items() if v is not None})
        os.makedirs(self.root, exist_ok=True)
        with open(self.p("historial.jsonl"), "a", encoding="utf-8") as f:
            f.write(json.dumps(ev, ensure_ascii=False) + "\n")
        return ev

    def events(self, etype=None):
        path = self.p("historial.jsonl")
        evs = []
        if os.path.exists(path):
            with open(path, encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        ev = json.loads(line)
                    except json.JSONDecodeError:
                        continue
                    if not isinstance(ev, dict) or not isinstance(ev.get("ts"), str) or not isinstance(ev.get("type"), str):
                        continue
                    try:
                        parse_date(ev["ts"])
                    except ValueError:
                        continue
                    if etype is None or ev.get("type") == etype:
                        evs.append(ev)
        return evs


def normalize_config(cfg):
    """Coerce config values to valid types; invalid values fall back to defaults with a warning."""
    out_cfg = dict(DEFAULT_CONFIG)
    out_cfg.update(cfg)
    for k, v in list(out_cfg.items()):
        if k not in DEFAULT_CONFIG:
            continue
        try:
            out_cfg[k] = coerce_config(k, v)
        except ValueError as e:
            WARNINGS.append(f"config '{k}' had an invalid value ({v!r}): {e}. Using {DEFAULT_CONFIG[k]!r}.")
            out_cfg[k] = DEFAULT_CONFIG[k]
    return out_cfg


def _valid_plan(p):
    return (isinstance(p, dict) and isinstance(p.get("created"), str) and isinstance(p.get("weekly"), dict)
            and isinstance(p.get("phases"), list) and isinstance(p.get("mock_dates"), list))


def load_plan(st):
    return read_state(st.p("plan.json"), None, _valid_plan)


def load_vocab(st):
    deck = read_state(st.p("vocab.json"), {"cards": []},
                      lambda d: isinstance(d, dict) and isinstance(d.get("cards"), list))
    deck["cards"] = [c for c in deck["cards"] if isinstance(c, dict) and isinstance(c.get("word"), str)]
    return deck


def load_mock(st, mock_id):
    if not mock_id:
        fail("missing_mock", hint="Pass --mock <id> (from mock build).")
    path = st.p("simulacros", os.path.basename(mock_id) + ".json")
    try:
        mock = read_json(path, None)
    except CorruptFile:
        fail("mock_corrupt", mock=mock_id)
    if not isinstance(mock, dict) or "structure_items" not in mock:
        fail("mock_not_found", mock=mock_id)
    return mock


def require_config(st):
    cfg = st.config
    if not cfg:
        fail("not_initialized", hint="Run the init command first (toplexio-setup skill).")
    return cfg


# --------------------------------------------------------------------------- measures and projection
MEASURE_TYPES = ("diagnostic", "baseline", "mock")


def measures(st):
    ms = []
    for ev in st.events():
        secs = ev.get("sections")
        if ev.get("type") in MEASURE_TYPES and isinstance(secs, dict):
            clean = {}
            for k in SECTIONS:
                try:
                    v = int(secs[k]) if secs.get(k) is not None else None
                except (TypeError, ValueError):
                    v = None
                if v is not None and SCALE[k]["min"] <= v <= SCALE[k]["max"]:
                    clean[k] = v
            if clean:
                try:
                    parse_date(ev.get("date") or ev["ts"])
                except ValueError:
                    ev = dict(ev, date=None)
                ms.append(dict(ev, sections=clean))
    ms.sort(key=lambda e: e.get("date") or e["ts"][:10])
    return ms


def current_level(st):
    """Latest formal measure per section, plus a practice-based estimate from recent answers."""
    cur = {k: None for k in SECTIONS}
    src = {}
    for m in measures(st):
        for k in SECTIONS:
            v = m["sections"].get(k)
            if v is not None:
                cur[k] = v
                src[k] = {"type": m["type"], "date": m.get("date") or m["ts"][:10]}
    practice = {}
    answers = [e for e in st.events("answer") if e.get("section") in SECTIONS]
    for k in SECTIONS:
        last = [a for a in answers if a["section"] == k][-60:]
        if len(last) >= 15:
            c = sum(1 for a in last if a.get("correct"))
            practice[k] = {"answers": len(last), "accuracy": round(c / len(last), 3), "estimate": scaled(k, c, len(last))}
    total = total_from_sections(cur)
    return {
        "sections": cur,
        "total": total,
        "cefr": {k: cefr_section(k, cur[k]) for k in SECTIONS},
        "cefr_total": cefr_total(total),
        "source": src,
        "practice": practice,
    }


def projection(st, cfg):
    pts = []
    for m in measures(st):
        t = total_from_sections(m["sections"])
        if t is not None:
            pts.append((parse_date(m.get("date") or m["ts"][:10]).toordinal(), t))
    if not cfg.get("exam_date") or len(pts) < 2:
        return None
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    n = len(pts)
    mx, my = sum(xs) / n, sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    if sxx == 0:
        return None
    slope = sum((x - mx) * (y - my) for x, y in pts) / sxx
    exam = parse_date(cfg["exam_date"]).toordinal()
    proj = my + slope * (exam - mx)
    proj = max(TOTAL["min"], min(TOTAL["max"], round(proj)))
    return {"projected_total": proj, "points_per_week": round(slope * 7, 1), "based_on": n}


# --------------------------------------------------------------------------- plan
def build_plan(cfg, cur):
    start = today()
    exam = parse_date(cfg["exam_date"]) if cfg.get("exam_date") else start + dt.timedelta(weeks=12)
    days_left = (exam - start).days
    weeks = max(1, days_left // 7)
    # phase split: setup 1 week, foundations 35%, exam format 35%, mocks 25%, final week taper
    body = max(0, weeks - 2)
    f1 = max(1, round(body * 0.37)) if body else 0
    f2 = max(1, round(body * 0.37)) if body > 1 else 0
    f3 = max(0, body - f1 - f2)
    phases = []
    d = start

    def add(key, nweeks):
        nonlocal d
        if nweeks <= 0:
            return
        end = min(exam - dt.timedelta(days=1), d + dt.timedelta(weeks=nweeks) - dt.timedelta(days=1))
        if end < d:
            return
        phases.append({"key": key, "start": d.isoformat(), "end": end.isoformat()})
        d = end + dt.timedelta(days=1)

    add("setup", 1 if weeks > 2 else 0)
    add("foundations", f1)
    add("format", f2)
    add("mocks", f3)
    if d < exam:
        phases.append({"key": "taper", "start": d.isoformat(), "end": (exam - dt.timedelta(days=1)).isoformat()})
    mocks = []
    for ph in phases:
        if ph["key"] in ("foundations", "format"):
            # a checkpoint mock about every 4 weeks, and always at the end of the phase
            s, e = parse_date(ph["start"]), parse_date(ph["end"])
            x = s + dt.timedelta(days=27)
            while x < e - dt.timedelta(days=13):
                mocks.append(x.isoformat())
                x += dt.timedelta(days=28)
            mocks.append(ph["end"])
        if ph["key"] == "mocks":
            s, e = parse_date(ph["start"]), parse_date(ph["end"])
            x = s + dt.timedelta(days=6)
            while x <= e:
                mocks.append(x.isoformat())
                x += dt.timedelta(days=7)

    targets = section_targets(cfg.get("target_score", 550))
    gaps = {}
    for k in SECTIONS:
        c = cur["sections"].get(k)
        gaps[k] = max(1, targets[k] - (c if c is not None else SCALE[k]["min"] + 10))
    gsum = sum(gaps.values())
    minutes = int(cfg.get("minutes_per_day", 60))
    days = [x for x in cfg.get("study_days", DAY_KEYS[:6]) if x in DAY_KEYS]
    speaking_days = []
    if cfg.get("speaking") and days:
        step = max(1, len(days) // 3)
        speaking_days = days[::step][:3]
    weekly = {}
    for i, day in enumerate(days):
        avail = minutes
        blocks = []
        if day in speaking_days:
            sp = min(20, max(10, minutes // 4))
            blocks.append({"activity": "speaking", "minutes": sp})
            avail -= sp
        vocab = min(10, max(5, minutes // 8))
        blocks.append({"activity": "vocab_review", "minutes": vocab})
        avail -= vocab
        # rotate the main section, weighted by gap
        order = sorted(SECTIONS, key=lambda k: -gaps[k])
        main = order[i % 3] if gaps[order[0]] / gsum < 0.5 else (order[0] if i % 2 == 0 else order[1 + (i // 2) % 2])
        blocks.append({"activity": main, "minutes": max(10, avail)})
        weekly[day] = blocks
    status = "ok"
    if days_left < 0:
        status = "exam_passed"
    elif days_left == 0:
        status = "exam_today"
    elif days_left < 7:
        status = "final_days"
    return {
        "created": now_iso(),
        "status": status,
        "assumed_exam_date": not cfg.get("exam_date"),
        "exam_date": exam.isoformat(),
        "days_left": days_left,
        "target_total": cfg.get("target_score"),
        "section_targets": targets,
        "gaps": gaps,
        "phases": phases,
        "mock_dates": mocks,
        "weekly": weekly,
        "notes": "Estimated plan. It is recalculated after every mock test or configuration change.",
    }


def phase_for(plan, day):
    for ph in plan.get("phases", []):
        if ph["start"] <= day.isoformat() <= ph["end"]:
            return ph["key"]
    return None


# --------------------------------------------------------------------------- spaced repetition (SM-2, public algorithm)
def sm2(card, quality):
    q = max(0, min(5, int(quality)))
    ef = card.get("ef", 2.5)
    reps = card.get("reps", 0)
    interval = card.get("interval", 0)
    if q < 3:
        reps = 0
        interval = 1
    else:
        reps += 1
        interval = 1 if reps == 1 else 6 if reps == 2 else round(interval * ef)
    ef = max(1.3, ef + (0.1 - (5 - q) * (0.08 + (5 - q) * 0.02)))
    card.update({"ef": round(ef, 3), "reps": reps, "interval": interval, "due": (today() + dt.timedelta(days=interval)).isoformat()})
    return card


# --------------------------------------------------------------------------- item bank
def bank_dirs(st):
    dirs = [os.path.join(PLUGIN_ROOT, "data", "bank")]
    for sub in ("banco", "guiones"):  # guiones/ = personalized listening scripts written for this student
        if os.path.isdir(st.p(sub)):
            dirs.append(st.p(sub))
    return dirs


def load_bank(st):
    items, passages, scripts = [], [], []
    for d in bank_dirs(st):
        for path in sorted(glob.glob(os.path.join(d, "*.json"))):
            try:
                data = read_json(path, [])
            except CorruptFile:
                WARNINGS.append(f"Skipped bank file {os.path.basename(path)}: not valid JSON (run bank validate).")
                continue
            origin = "plugin" if d.startswith(PLUGIN_ROOT) else "student"
            for it in data if isinstance(data, list) else [data]:
                if not isinstance(it, dict) or validate_entry(it):
                    if isinstance(it, dict) and origin == "student":
                        WARNINGS.append(f"Skipped invalid entry {it.get('id')} in {os.path.basename(path)} (run bank validate).")
                    continue
                it = dict(it, _origin=origin, _folder=os.path.basename(d))
                kind = it.get("kind", "item")
                if kind == "passage":
                    passages.append(it)
                elif kind == "script":
                    scripts.append(it)
                else:
                    items.append(it)
    return items, passages, scripts


def validate_entry(it):
    errs = []
    kind = it.get("kind", "item")
    if not it.get("id"):
        errs.append("missing id")
    def check_q(q, where):
        opts = q.get("options")
        if not isinstance(opts, list) or len(opts) != 4:
            errs.append(f"{where}: options must be a list of 4")
        if not isinstance(q.get("answer"), int) or not 0 <= q.get("answer", -1) <= 3:
            errs.append(f"{where}: answer must be 0-3")
    if kind == "item":
        if it.get("section") != "structure":
            errs.append("items must have section 'structure'")
        if it.get("type") == "completion":
            if "___" not in it.get("stem", ""):
                errs.append("completion stem needs a blank (___)")
            check_q(it, it.get("id", "?"))
        elif it.get("type") == "error":
            parts = it.get("parts")
            if not isinstance(parts, list) or len(parts) != 9:
                errs.append("error item needs 9 parts (text, A, text, B, text, C, text, D, text)")
            if not isinstance(it.get("answer"), int) or not 0 <= it.get("answer", -1) <= 3:
                errs.append("answer must be 0-3")
        else:
            errs.append("type must be completion or error")
    elif kind == "passage":
        if not it.get("paragraphs"):
            errs.append("passage needs paragraphs")
        for i, q in enumerate(it.get("questions", [])):
            check_q(q, f"{it.get('id')} q{i + 1}")
    elif kind == "script":
        if it.get("part") not in ("A", "B", "C"):
            errs.append("script part must be A, B or C")
        if not it.get("lines"):
            errs.append("script needs lines")
        for i, q in enumerate(it.get("questions", [])):
            check_q(q, f"{it.get('id')} q{i + 1}")
            if not q.get("prompt"):
                errs.append(f"{it.get('id')} q{i + 1}: spoken prompt missing")
    return errs


def answered_ids(st):
    return {e.get("item") for e in st.events("answer") if e.get("item")}


def pick(pool, n, seen, rng):
    fresh = [x for x in pool if x["id"] not in seen]
    old = [x for x in pool if x["id"] in seen]
    rng.shuffle(fresh)
    rng.shuffle(old)
    return (fresh + old)[:n]


def strip(it):
    return {k: v for k, v in it.items() if not k.startswith("_")}


def public_question(q):
    return {k: v for k, v in q.items() if k not in ("answer", "explanation")}


# --------------------------------------------------------------------------- commands
def cmd_init(st, a):
    os.makedirs(st.root, exist_ok=True)
    for sub in ("guiones", "audio", "banco", "simulacros", "i18n", "videos", "planes"):
        os.makedirs(st.p(sub), exist_ok=True)
    cfg = st.config
    created = False
    if not cfg:
        cfg = dict(DEFAULT_CONFIG)
        st.save_config(cfg)
        st.log("init", version=VERSION)
        created = True
    out({"ok": True, "created": created, "dir": st.root, "config": cfg})


def _bool(v):
    if isinstance(v, bool):
        return v
    return str(v).strip().lower() in ("1", "true", "yes", "si", "s\u00ed", "y", "on")


LANG_RE = __import__("re").compile(r"^[a-z]{2,3}(-[A-Za-z0-9]{2,8})?$")


def coerce_config(k, v):
    """Return a valid value for key k or raise ValueError with a short reason."""
    if k == "target_score":
        v = int(str(v).strip())
        if not TOTAL["min"] <= v <= TOTAL["max"]:
            raise ValueError(f"must be between {TOTAL['min']} and {TOTAL['max']}")
        return v
    if k == "minutes_per_day":
        v = int(str(v).strip())
        if not 10 <= v <= 480:
            raise ValueError("must be between 10 and 480")
        return v
    if k == "exam_date":
        if v in (None, "", "none", "null"):
            return None
        try:
            return dt.date.fromisoformat(str(v).strip()[:10]).isoformat()
        except ValueError:
            raise ValueError("use the format YYYY-MM-DD")
    if k == "study_days":
        days = v if isinstance(v, list) else str(v).split(",")
        days = [str(x).strip().lower()[:3] for x in days if str(x).strip()]
        bad = [x for x in days if x not in DAY_KEYS]
        if bad or not days:
            raise ValueError(f"use a comma list of {','.join(DAY_KEYS)}")
        return [d for d in DAY_KEYS if d in days]
    if k in ("speaking", "video_scripts"):
        return _bool(v)
    if k == "audio_accent":
        v = str(v).strip().lower()
        if v not in ("american", "british"):
            raise ValueError("american or british")
        return v
    if k in ("ui_language", "video_language", "native_language"):
        if v in (None, "", "none", "null"):
            if k == "ui_language":
                raise ValueError("a language code such as es or en")
            return None
        v = str(v).strip()
        if k != "native_language" and not LANG_RE.match(v.lower()):
            raise ValueError("a language code such as es, en, pt or pt-BR")
        return v.lower() if k != "native_language" else v
    if k == "start_mode":
        if v in (None, "", "none", "null"):
            return None
        if v not in ("diagnostic", "baseline"):
            raise ValueError("diagnostic or baseline")
        return v
    return v


def cmd_config(st, a):
    cfg = require_config(st)
    changes = {}
    for kv in a.set or []:
        if "=" not in kv:
            fail("bad_pair", pair=kv, hint="Use key=value")
        k, v = kv.split("=", 1)
        k = k.strip()
        if k not in DEFAULT_CONFIG or k == "version":
            fail("unknown_key", key=k, valid=[x for x in DEFAULT_CONFIG if x != "version"])
        try:
            v = coerce_config(k, v)
        except ValueError as e:
            fail("bad_value", key=k, value=v, reason=str(e))
        if k == "exam_date" and v and v < today().isoformat():
            fail("exam_date_in_past", value=v, today=today().isoformat())
        if cfg.get(k) != v:
            changes[k] = {"from": cfg.get(k), "to": v}
            cfg[k] = v
    plan = None
    if changes:
        st.save_config(cfg)
        st.log("config_change", changes=changes)
        goal_keys = {"target_score": "target", "exam_date": "exam_date"}
        if any(k in changes for k in goal_keys):
            st.log("goal_change", **{"from": {v: changes[k]["from"] if k in changes else cfg.get(k) for k, v in goal_keys.items()},
                                     "to": {v: cfg.get(k) for k, v in goal_keys.items()}, "reason": "config"})
        if load_plan(st) and any(k in changes for k in ("target_score", "exam_date", "study_days", "minutes_per_day", "speaking")):
            plan = replan(st, cfg, "config_change")
    out({"ok": True, "changes": changes, "config": cfg, "replanned": plan is not None})


def cmd_measure(st, a):
    require_config(st)
    secs = {}
    for k in SECTIONS:
        v = getattr(a, k)
        if v is not None:
            lo, hi = SCALE[k]["min"], SCALE[k]["max"]
            if not lo <= v <= hi:
                fail("section_out_of_range", section=k, min=lo, max=hi)
            secs[k] = v
    if not secs:
        fail("no_sections")
    date = a.date or today().isoformat()
    ev = st.log(a.kind, sections=secs, total=total_from_sections(secs), date=date, source=a.source, note=a.note)
    out({"ok": True, "event": ev, "cefr": {k: cefr_section(k, v) for k, v in secs.items()}})


def cmd_answer(st, a):
    require_config(st)
    if a.section not in SECTIONS:
        fail("bad_section", valid=SECTIONS)
    ev = st.log("answer", item=a.item, section=a.section, qtype=a.qtype, skill=a.skill, given=a.given,
                correct=bool(a.correct), seconds=a.seconds, error_type=a.error_type, context=a.context)
    out({"ok": True, "event": ev})


def cmd_log(st, a):
    require_config(st)
    try:
        data = json.loads(a.data) if a.data else {}
    except json.JSONDecodeError as e:
        fail("bad_json", detail=str(e))
    if not isinstance(data, dict):
        fail("data_must_be_object")
    data = {k: v for k, v in data.items() if k not in ("ts", "type")}
    if a.type in ("session_end", "session_start", "speaking") and "minutes" in data:
        try:
            data["minutes"] = max(0, int(float(data["minutes"])))
        except (TypeError, ValueError):
            fail("minutes_must_be_number")
    ev = st.log(a.type.strip()[:40] or "note", **data)
    out({"ok": True, "event": ev})


def chunk_blocks(blocks, max_block):
    """Split long study blocks into chunks no longer than the student's max block, with short breaks between."""
    out_blocks = []
    for b in blocks:
        b = dict(b)
        m = int(b.get("minutes", 0))
        n = max(1, -(-m // max_block))
        b["chunks"] = [m // n + (1 if i < m % n else 0) for i in range(n)]
        out_blocks.append(b)
    return out_blocks


def cmd_status(st, a):
    cfg = require_config(st)
    cur = current_level(st)
    plan = load_plan(st)
    t = today()
    day_key = DAY_KEYS[t.weekday()]
    vocab = load_vocab(st)
    due = [c for c in vocab["cards"] if c.get("due", "") <= t.isoformat()]
    sessions = st.events("session_end")
    out({
        "ok": True,
        "today": t.isoformat(),
        "weekday": day_key,
        "config": cfg,
        "current": cur,
        "target": {"total": cfg.get("target_score"), "sections": section_targets(cfg.get("target_score", 550))},
        "days_left": (parse_date(cfg["exam_date"]) - t).days if cfg.get("exam_date") else None,
        "phase": phase_for(plan, t) if plan else None,
        "today_plan": chunk_blocks((plan or {}).get("weekly", {}).get(day_key, []), teaching_style(st, cfg)["max_block_minutes"]),
        "next_mock": next((d for d in (plan or {}).get("mock_dates", []) if d >= t.isoformat()), None),
        "vocab_due": len(due),
        "projection": projection(st, cfg),
        "sessions_logged": len(sessions),
        "needs_start_point": cur["total"] is None,
        "teaching": teaching_style(st, cfg),
        "pace": {k: v for k, v in pace_report(st, cfg).items() if k in ("status", "required_per_week", "actual_per_week", "recommendations")},
        "plan_exists": plan is not None,
    })


def replan(st, cfg, reason="manual"):
    """Rebuild plan.json, archiving the previous plan in planes/ so the history is never lost."""
    old = load_plan(st)
    if old:
        os.makedirs(st.p("planes"), exist_ok=True)
        stamp = old.get("created", now_iso())[:19].replace(":", "").replace("-", "")
        write_json(st.p("planes", f"plan-{stamp}.json"), old)
    plan = build_plan(cfg, current_level(st))
    plan["reason"] = reason
    plan["target_total"] = cfg.get("target_score")
    write_json(st.p("plan.json"), plan)
    st.log("plan_built", exam_date=plan["exam_date"], target=cfg.get("target_score"), reason=reason,
           phases=len(plan["phases"]), mocks=len(plan["mock_dates"]))
    return plan


def cmd_plan(st, a):
    cfg = require_config(st)
    out({"ok": True, "plan": replan(st, cfg, "manual")})


# --------------------------------------------------------------------------- goal changes and pace
# Heuristic bands for the total-score gain needed per week. ETS publishes no hours-to-points data,
# so these are starting values to be calibrated with real students' data.
PACE_BANDS = [(5, "comfortable"), (10, "demanding"), (15, "very_demanding")]


def feasibility(st, target, exam_date, minutes_per_day=None, study_days=None):
    cur = current_level(st)
    now_total = cur["total"]
    res = {"target": target, "exam_date": exam_date, "current": now_total}
    if not exam_date:
        res.update(level="no_date")
        return res
    days = (parse_date(exam_date) - today()).days
    weeks = max(days / 7, 1 / 7)
    res["days_left"] = days
    if now_total is None:
        res.update(level="unknown", reason="no_score")
        return res
    need = target - now_total
    res["points_needed"] = need
    if need <= 0:
        res.update(level="reached", required_per_week=0)
        return res
    rate = round(need / weeks, 1)
    res["required_per_week"] = rate
    level = "unrealistic"
    for limit, name in PACE_BANDS:
        if rate <= limit:
            level = name
            break
    res["level"] = level
    if minutes_per_day and study_days:
        res["weekly_minutes"] = int(minutes_per_day) * len(study_days)
    proj = projection(st, st.config)
    if proj:
        res["current_pace_per_week"] = proj["points_per_week"]
    return res


def cmd_goal(st, a):
    cfg = require_config(st)
    target = cfg.get("target_score") if a.target is None else a.target
    date = cfg.get("exam_date") if a.date is None else a.date
    try:
        target = coerce_config("target_score", target)
        date = coerce_config("exam_date", date)
    except ValueError as e:
        fail("bad_value", reason=str(e))
    if date and date < today().isoformat():
        fail("exam_date_in_past", value=date, today=today().isoformat())
    feas = feasibility(st, target, date, cfg.get("minutes_per_day"), cfg.get("study_days"))
    if a.action == "check":
        out({"ok": True, "feasibility": feas})
        return
    if a.action == "history":
        out({"ok": True, "changes": st.events("goal_change"), "plans_archived": sorted(os.listdir(st.p("planes"))) if os.path.isdir(st.p("planes")) else []})
        return
    before = {"target": cfg.get("target_score"), "exam_date": cfg.get("exam_date")}
    after = {"target": target, "exam_date": date}
    if before == after:
        out({"ok": True, "changed": False, "feasibility": feas})
        return
    cfg["target_score"], cfg["exam_date"] = target, date
    st.save_config(cfg)
    direction = []
    if before["target"] != target:
        direction.append("target_up" if target > (before["target"] or 0) else "target_down")
    if before["exam_date"] != date:
        direction.append("date_later" if not before["exam_date"] or (date and date > before["exam_date"]) else "date_earlier")
    st.log("goal_change", **{"from": before, "to": after, "reason": a.reason, "kinds": direction, "feasibility": feas.get("level")})
    plan = replan(st, cfg, "goal_change")
    out({"ok": True, "changed": True, "from": before, "to": after, "feasibility": feas, "plan": plan})


def adherence(st, plan, days=14):
    """Minutes studied vs minutes planned over the last `days` days (only days since the plan existed)."""
    if not plan:
        return None
    start = max(parse_date(plan["created"]), today() - dt.timedelta(days=days - 1))
    planned, planned_days = 0, 0
    d = start
    while d <= today():
        m = sum(b.get("minutes", 0) for b in plan["weekly"].get(DAY_KEYS[d.weekday()], []))
        planned += m
        planned_days += 1 if m else 0
        d += dt.timedelta(days=1)
    studied, studied_days = 0, set()
    for e in st.events("session_end"):
        day = e["ts"][:10]
        if day >= start.isoformat():
            studied += int(e.get("minutes") or 0)
            studied_days.add(day)
    span = (today() - start).days + 1
    return {"since": start.isoformat(), "days": span, "planned_minutes": planned, "studied_minutes": studied,
            "planned_days": planned_days, "studied_days": len(studied_days),
            "ratio": round(studied / planned, 2) if planned else None}


def section_trends(st):
    res = {}
    answers = [e for e in st.events("answer") if e.get("section") in SECTIONS]
    for k in SECTIONS:
        xs = [bool(e.get("correct")) for e in answers if e["section"] == k]
        last, prev = xs[-30:], xs[-60:-30]
        res[k] = {"answers": len(xs),
                  "recent_accuracy": round(sum(last) / len(last), 2) if len(last) >= 10 else None,
                  "previous_accuracy": round(sum(prev) / len(prev), 2) if len(prev) >= 10 else None}
    return res


def pace_report(st, cfg):
    plan = load_plan(st)
    feas = feasibility(st, cfg.get("target_score"), cfg.get("exam_date"), cfg.get("minutes_per_day"), cfg.get("study_days"))
    proj = projection(st, cfg)
    adh = adherence(st, plan)
    trends = section_trends(st)
    cur = current_level(st)
    targets = section_targets(cfg.get("target_score", 550))
    last_measure = (measures(st) or [None])[-1]
    days_since_measure = (today() - parse_date(last_measure.get("date") or last_measure["ts"])).days if last_measure else None
    required = feas.get("required_per_week")
    actual = proj["points_per_week"] if proj else None
    if feas.get("level") == "reached":
        status = "reached"
    elif required is None:
        status = "insufficient_data"
    elif actual is None:
        status = "insufficient_data"
    elif actual >= required * 1.2:
        status = "ahead"
    elif actual >= required * 0.9:
        status = "on_track"
    else:
        status = "behind"
    recs = []
    minutes = int(cfg.get("minutes_per_day", 60))
    days = list(cfg.get("study_days", []))
    ratio = adh["ratio"] if adh else None
    if cur["total"] is None:
        recs.append({"code": "take_diagnostic"})
    elif days_since_measure is None or days_since_measure > 30:
        recs.append({"code": "take_mock", "days": days_since_measure})
    if ratio is not None and adh["days"] >= 5 and ratio < 0.7:
        weekly = minutes * len(days)
        free = [d for d in DAY_KEYS if d not in days]
        if free and len(days) < 7:
            new_days = [d for d in DAY_KEYS if d in days + free[:1]]
            new_min = max(15, round(weekly / len(new_days) / 5) * 5)
            recs.append({"code": "low_adherence", "ratio": ratio,
                         "change": {"study_days": ",".join(new_days), "minutes_per_day": new_min}})
        else:
            recs.append({"code": "low_adherence", "ratio": ratio,
                         "change": {"minutes_per_day": max(15, round(minutes * 0.75 / 5) * 5)}})
    elif status == "behind" and (ratio is None or ratio >= 0.8):
        if minutes < 180:
            recs.append({"code": "more_time", "change": {"minutes_per_day": min(240, minutes + 15)}})
        elif len(days) < 7:
            recs.append({"code": "more_days", "change": {"study_days": ",".join([d for d in DAY_KEYS if d in days + [x for x in DAY_KEYS if x not in days][:1]])}})
        recs.append({"code": "change_method"})
    elif status == "ahead":
        recs.append({"code": "ahead"})
    if feas.get("level") == "unrealistic":
        recs.append({"code": "goal_unrealistic", "required": required})
    # weakest section: biggest gap to its target, or a falling accuracy
    gaps = {k: targets[k] - cur["sections"][k] for k in SECTIONS if cur["sections"].get(k) is not None}
    if gaps:
        k = max(gaps, key=gaps.get)
        if gaps[k] > 0:
            recs.append({"code": "focus_section", "section": k, "gap": gaps[k]})
    for k, t in trends.items():
        if t["recent_accuracy"] is not None and t["previous_accuracy"] is not None and t["recent_accuracy"] < t["previous_accuracy"] - 0.1:
            recs.append({"code": "falling_accuracy", "section": k, "from": t["previous_accuracy"], "to": t["recent_accuracy"]})
    return {"status": status, "required_per_week": required, "actual_per_week": actual, "feasibility": feas,
            "adherence": adh, "trends": trends, "days_since_measure": days_since_measure, "recommendations": recs}


def cmd_pace(st, a):
    cfg = require_config(st)
    rep = pace_report(st, cfg)
    if a.log:
        st.log("pace_check", status=rep["status"], required=rep["required_per_week"], actual=rep["actual_per_week"],
               adherence=(rep["adherence"] or {}).get("ratio"), recs=[r["code"] for r in rep["recommendations"]])
    out(dict({"ok": True}, **rep))



# --------------------------------------------------------------------------- adaptive teaching
# The profile lives only in the student's folder (perfil.json). Age is never written to historial.jsonl.
SCHOOL_LEVELS = ["primary", "middle_school", "high_school", "university", "graduate", "working", "other"]
STYLES = ["examples", "rules", "visual", "practice_first", "conversation", "step_by_step"]
PROFILE_DEFAULT = {"name": None, "age": None, "school_level": None, "exam_purpose": None, "learning_styles": [], "english_comfort": None,
                   "interests": [], "guardian_ok_publish": None}
ADAPT_DEFAULT = {"levels": {}, "topics": {}, "simpler_until": None, "block_delta": 0, "reviews": [], "mini_lessons": [], "recent": []}
SIGNALS = {"not_understood", "too_hard", "frustrated", "understood", "too_easy", "simpler", "harder", "normal"}


def load_profile(st):
    prof = read_state(st.p("perfil.json"), dict(PROFILE_DEFAULT), lambda d: isinstance(d, dict))
    return dict(PROFILE_DEFAULT, **prof)


def coerce_profile(k, v):
    if k not in PROFILE_DEFAULT:
        raise ValueError("unknown field")
    if v in (None, "", "none", "null"):
        return [] if k in ("learning_styles", "interests") else None
    if k == "age":
        v = int(str(v).strip())
        if not 8 <= v <= 99:
            raise ValueError("between 8 and 99")
        return v
    if k == "english_comfort":
        v = int(str(v).strip())
        if not 1 <= v <= 5:
            raise ValueError("1 (very uncomfortable) to 5 (very comfortable)")
        return v
    if k == "school_level":
        v = str(v).strip().lower()
        if v not in SCHOOL_LEVELS:
            raise ValueError("one of " + ", ".join(SCHOOL_LEVELS))
        return v
    if k == "learning_styles":
        vals = [x.strip().lower() for x in (v if isinstance(v, list) else str(v).split(",")) if str(x).strip()]
        bad = [x for x in vals if x not in STYLES]
        if bad:
            raise ValueError("use any of " + ", ".join(STYLES))
        return vals
    if k == "interests":
        return [str(x).strip()[:40] for x in (v if isinstance(v, list) else str(v).split(",")) if str(x).strip()][:10]
    if k == "guardian_ok_publish":
        return _bool(v)
    if k == "name":
        return str(v).strip()[:40]
    return str(v).strip()[:200]


def load_adapt(st):
    ad = read_state(st.p("adaptacion.json"), json.loads(json.dumps(ADAPT_DEFAULT)), lambda d: isinstance(d, dict))
    for k, v in ADAPT_DEFAULT.items():
        if not isinstance(ad.get(k), type(v)) and not (k == "simpler_until" and isinstance(ad.get(k), str)):
            ad[k] = json.loads(json.dumps(v))
    clean = {}
    for k, v in ad["levels"].items():
        try:
            if k in SECTIONS:
                clean[k] = max(1, min(3, int(v)))
        except (TypeError, ValueError):
            pass
    ad["levels"] = clean
    ad["topics"] = {k: v for k, v in ad["topics"].items() if isinstance(v, dict)}
    for v in ad["topics"].values():
        for f in ("not_understood", "struggles", "successes", "native_extra"):
            v[f] = v[f] if isinstance(v.get(f), int) else 0
    ad["reviews"] = [r for r in ad["reviews"] if isinstance(r, dict)]
    ad["mini_lessons"] = [r for r in ad["mini_lessons"] if isinstance(r, dict)]
    ad["recent"] = [r for r in ad["recent"] if isinstance(r, dict) and "kind" in r]
    try:
        ad["block_delta"] = max(-10, min(15, int(ad.get("block_delta", 0))))
    except (TypeError, ValueError):
        ad["block_delta"] = 0
    return ad


def base_level(st, section):
    """Starting difficulty 1-3 for a section, from the latest measured CEFR level."""
    cur = current_level(st)
    cefr = cur["cefr"].get(section)
    return {"A2": 1, "B1": 1, "B2": 2, "C1": 3}.get(cefr, 2 if cur["total"] else 1)


def teaching_style(st, cfg=None):
    cfg = cfg or st.config
    prof = load_profile(st)
    ad = load_adapt(st)
    age, comfort = prof.get("age"), prof.get("english_comfort")
    minor = age is not None and age < 18
    if age is not None and age < 15:
        tone = "kid"
    elif minor:
        tone = "teen"
    elif age is not None and age <= 25:
        tone = "young_adult"
    else:
        tone = "adult" if age is not None else "neutral"
    share = {1: 70, 2: 50, 3: 30, 4: 15, 5: 5}.get(comfort, 30)
    length = {1: "short", 2: "short", 3: "medium", 4: "medium", 5: "long"}.get(comfort, "medium")
    simpler = bool(ad.get("simpler_until") and ad["simpler_until"] >= today().isoformat())
    if simpler:
        share, length = min(90, share + 20), "short"
    block = 15 if tone == "kid" else 20 if tone == "teen" else 25
    block = max(10, min(40, block + int(ad.get("block_delta", 0))))
    domain = {"primary": "school", "middle_school": "school", "high_school": "school", "university": "university",
              "graduate": "academic", "working": "work"}.get(prof.get("school_level"), "general")
    levels = {k: int(ad["levels"].get(k, base_level(st, k))) for k in SECTIONS}
    t = today().isoformat()
    topics = {k: v.get("native_extra", 0) for k, v in ad["topics"].items() if v.get("native_extra")}
    return {
        "tone": tone, "minor": minor,
        "native_language": cfg.get("native_language") or cfg.get("ui_language"),
        "native_share_pct": share, "native_share_by_topic": topics,
        "explanation_length": length, "simpler_mode": simpler,
        "examples_domain": domain, "interests": prof.get("interests", []),
        "learning_styles": prof.get("learning_styles", []) or ["examples"],
        "max_block_minutes": block, "levels": levels,
        "reviews_due": [r for r in ad["reviews"] if r.get("due", "") <= t],
        "mini_lessons": ad["mini_lessons"][-5:],
        "publish_allowed": (not minor) or bool(prof.get("guardian_ok_publish")),
        "profile_complete": all(prof.get(k) is not None for k in ("age", "school_level", "english_comfort")),
    }


def _topic(ad, topic):
    return ad["topics"].setdefault(topic or "general", {"not_understood": 0, "struggles": 0, "successes": 0, "native_extra": 0})


def apply_signal(st, ad, kind, topic, section):
    """Rules that turn a student's feedback into teaching changes. Returns the actions taken."""
    actions = []
    t = _topic(ad, topic)
    lvl = lambda: int(ad["levels"].get(section, base_level(st, section))) if section in SECTIONS else None
    ad["recent"] = (ad.get("recent", []) + [{"kind": kind, "topic": topic, "section": section, "date": today().isoformat()}])[-20:]
    if kind == "not_understood":
        t["not_understood"] += 1
        t["successes"] = 0
        if t["not_understood"] >= 2:
            t["not_understood"] = 0
            if section in SECTIONS and lvl() > 1:
                ad["levels"][section] = lvl() - 1
                actions.append({"do": "lower_difficulty", "section": section, "level": ad["levels"][section]})
            t["native_extra"] = min(40, t.get("native_extra", 0) + 15)
            ad["mini_lessons"].append({"topic": topic, "section": section, "date": today().isoformat()})
            due = (today() + dt.timedelta(days=2)).isoformat()
            ad["reviews"] = [r for r in ad["reviews"] if r.get("topic") != topic] + [{"topic": topic, "section": section, "due": due}]
            actions += [{"do": "mini_lesson", "topic": topic}, {"do": "more_native_language", "topic": topic},
                        {"do": "schedule_review", "topic": topic, "due": due}]
    elif kind in ("too_hard", "frustrated"):
        t["struggles"] += 1
        t["successes"] = 0
        recent = [r for r in ad["recent"][-4:] if r["kind"] in ("too_hard", "frustrated", "not_understood")]
        if len(recent) >= 2:
            ad["block_delta"] = max(-10, int(ad.get("block_delta", 0)) - 5)
            actions.append({"do": "shorter_blocks", "max_block_delta": ad["block_delta"]})
            if section in SECTIONS and lvl() > 1 and t["struggles"] >= 2:
                ad["levels"][section] = lvl() - 1
                t["struggles"] = 0
                actions.append({"do": "lower_difficulty", "section": section, "level": ad["levels"][section]})
        if kind == "frustrated":
            actions.append({"do": "encourage_and_break"})
    elif kind in ("understood", "too_easy"):
        t["successes"] += 1 if kind == "understood" else 2
        t["not_understood"] = 0
        t["native_extra"] = max(0, t.get("native_extra", 0) - 5)
        if topic:
            ad["reviews"] = [r for r in ad["reviews"] if not (r.get("topic") == topic and r.get("due", "") <= today().isoformat())]
        if t["successes"] >= 3:
            t["successes"] = 0
            if section in SECTIONS and lvl() < 3:
                ad["levels"][section] = lvl() + 1
                actions.append({"do": "raise_difficulty", "section": section, "level": ad["levels"][section]})
            if int(ad.get("block_delta", 0)) < 0:
                ad["block_delta"] = int(ad["block_delta"]) + 5
                actions.append({"do": "longer_blocks", "max_block_delta": ad["block_delta"]})
    elif kind == "simpler":
        ad["simpler_until"] = (today() + dt.timedelta(days=7)).isoformat()
        actions.append({"do": "simpler_mode_on", "until": ad["simpler_until"]})
    elif kind in ("harder", "normal"):
        ad["simpler_until"] = None
        actions.append({"do": "simpler_mode_off"})
        if kind == "harder" and section in SECTIONS and lvl() < 3:
            ad["levels"][section] = lvl() + 1
            actions.append({"do": "raise_difficulty", "section": section, "level": ad["levels"][section]})
    return actions


def review_from_answers(st, ad):
    """Raise or lower a section's level from the last 20 answers (>=80% up, <=40% down)."""
    actions = []
    answers = [e for e in st.events("answer") if e.get("section") in SECTIONS]
    last_check = ad.get("answers_checked", 0)
    if len(answers) - last_check < 10:
        return actions
    ad["answers_checked"] = len(answers)
    for k in SECTIONS:
        xs = [bool(e.get("correct")) for e in answers if e["section"] == k][-20:]
        if len(xs) < 10:
            continue
        acc = sum(xs) / len(xs)
        cur = int(ad["levels"].get(k, base_level(st, k)))
        if acc >= 0.8 and cur < 3:
            ad["levels"][k] = cur + 1
            actions.append({"do": "raise_difficulty", "section": k, "level": cur + 1, "accuracy": round(acc, 2)})
        elif acc <= 0.4 and cur > 1:
            ad["levels"][k] = cur - 1
            actions.append({"do": "lower_difficulty", "section": k, "level": cur - 1, "accuracy": round(acc, 2)})
    return actions


def cmd_profile(st, a):
    require_config(st)
    prof = load_profile(st)
    if a.action == "set":
        changed = []
        for kv in a.set or []:
            if "=" not in kv:
                fail("bad_pair", pair=kv, hint="Use key=value")
            k, v = kv.split("=", 1)
            try:
                prof[k.strip()] = coerce_profile(k.strip(), v)
            except ValueError as e:
                fail("bad_value", key=k, reason=str(e), valid=list(PROFILE_DEFAULT))
            changed.append(k.strip())
        write_json(st.p("perfil.json"), prof)
        st.log("profile_updated", fields=changed)  # values stay in perfil.json only
    out({"ok": True, "profile": prof, "teaching": teaching_style(st)})


def cmd_adapt(st, a):
    cfg = require_config(st)
    ad = load_adapt(st)
    actions = []
    if a.action == "signal":
        kinds = [k.strip() for k in (a.kind or "").split(",") if k.strip()]
        bad = [k for k in kinds if k not in SIGNALS]
        if not kinds or bad:
            fail("bad_kind", valid=sorted(SIGNALS))
        if a.section and a.section not in SECTIONS:
            fail("bad_section", valid=SECTIONS)
        topic = (a.topic or "general").strip().lower()[:60]
        for k in kinds:
            actions += apply_signal(st, ad, k, topic, a.section)
            st.log("adapt_signal", kind=k, topic=topic, section=a.section, note=(a.note or None) and a.note[:200])
    elif a.action == "review":
        actions = review_from_answers(st, ad)
    elif a.action == "reset":
        ad = json.loads(json.dumps(ADAPT_DEFAULT))
        actions = [{"do": "reset"}]
    if actions or a.action in ("signal", "review", "reset"):
        write_json(st.p("adaptacion.json"), ad)
        if actions:
            st.log("adapt_actions", actions=actions)
    out({"ok": True, "actions": actions, "teaching": teaching_style(st, cfg)})


def cmd_vocab(st, a):
    require_config(st)
    path = st.p("vocab.json")
    deck = load_vocab(st)
    if a.action == "add":
        word = (a.word or "").strip()
        if not word:
            fail("missing_word")
        if any(c["word"].lower() == word.lower() for c in deck["cards"]):
            out({"ok": True, "added": False, "reason": "exists"})
            return
        card = {"word": word, "meaning": a.meaning, "example": a.example, "source": a.source,
                "added": today().isoformat(), "ef": 2.5, "reps": 0, "interval": 0, "due": today().isoformat()}
        deck["cards"].append(card)
        write_json(path, deck)
        st.log("vocab_add", word=word)
        out({"ok": True, "added": True, "card": card})
    elif a.action == "due":
        t = today().isoformat()
        due = [c for c in deck["cards"] if c.get("due", "") <= t]
        out({"ok": True, "due": due[: a.limit], "total_due": len(due), "deck_size": len(deck["cards"])})
    elif a.action == "review":
        for c in deck["cards"]:
            if c["word"].lower() == (a.word or "").lower():
                before = c.get("interval", 0)
                sm2(c, a.quality)
                write_json(path, deck)
                st.log("vocab_review", word=c["word"], quality=a.quality, interval_before=before, interval=c["interval"])
                out({"ok": True, "card": c})
                return
        fail("word_not_found", word=a.word)
    else:
        out({"ok": True, "deck_size": len(deck["cards"])})


def cmd_bank(st, a):
    items, passages, scripts = load_bank(st)
    if a.action == "stats":
        def count(pool, key):
            c = {}
            for x in pool:
                c[x.get(key)] = c.get(x.get(key), 0) + 1
            return c
        out({"ok": True,
             "structure_items": count(items, "type"),
             "reading_passages": len(passages),
             "reading_questions": sum(len(p.get("questions", [])) for p in passages),
             "listening_scripts": count(scripts, "part"),
             "listening_questions": sum(len(s.get("questions", [])) for s in scripts)})
        return
    if a.action == "validate":
        paths = [a.file] if a.file else [p for d in bank_dirs(st) for p in glob.glob(os.path.join(d, "*.json"))]
        report, ids = {}, {}
        for path in paths:
            if not os.path.exists(path):
                fail("file_not_found", path=path)
            try:
                data = read_json(path, [])
            except CorruptFile as ex:
                report.setdefault(os.path.basename(path), []).append({"id": None, "errors": [f"not valid JSON: {ex}"]})
                continue
            for it in data if isinstance(data, list) else [data]:
                if not isinstance(it, dict):
                    report.setdefault(os.path.basename(path), []).append({"id": None, "errors": ["entry must be an object"]})
                    continue
                e = validate_entry(it)
                iid = it.get("id")
                if iid in ids:
                    e.append(f"duplicate id (also in {ids[iid]})")
                ids[iid] = os.path.basename(path)
                if e:
                    report.setdefault(os.path.basename(path), []).append({"id": iid, "errors": e})
        out({"ok": not report, "checked": len(ids), "problems": report})
        return
    if a.action == "add":
        bank_add(st, a, items, passages, scripts)
        return
    # pick practice items
    rng = random.Random(a.seed)
    seen = answered_ids(st)
    if a.section == "structure":
        pool = [i for i in items if not a.qtype or i.get("type") == a.qtype]
        chosen = pick(pool, a.n, seen, rng)
        res = [strip(x) if a.with_answers else public_question(strip(x)) for x in chosen]
    elif a.section == "reading":
        rng.shuffle(passages)
        fresh = [p for p in passages if not any(q["id"] in seen for q in p.get("questions", []))] or passages
        res = []
        for p in fresh[: max(1, a.n)]:
            p = strip(p)
            if not a.with_answers:
                p["questions"] = [public_question(q) for q in p["questions"]]
            res.append(p)
    elif a.section == "listening":
        if not a.level and st.config:
            a.level = teaching_style(st)["levels"]["listening"]  # adaptive default difficulty
        pool = [s for s in scripts if not a.part or s.get("part") == a.part]
        fresh = [s for s in pool if not any(q["id"] in seen for q in s.get("questions", []))]
        rng.shuffle(fresh)
        rest = [s for s in pool if s not in fresh]
        rng.shuffle(rest)
        def fit(s):
            lv = s.get("level") if isinstance(s.get("level"), int) else 2
            return (0 if not a.topic or str(s.get("topic", "")).lower() == a.topic.lower() else 1,
                    abs(lv - a.level) if a.level else 0)
        fresh.sort(key=fit)
        rest.sort(key=fit)
        res = []
        for s in (fresh + rest)[: a.n]:
            s = strip(s)
            if not a.with_answers:
                s["questions"] = [public_question(q) for q in s["questions"]]
            res.append(s)
    else:
        fail("bad_section", valid=SECTIONS)
    out({"ok": True, "items": res, "count": len(res), "note": "Answers hidden. Use 'key --ids' to grade after the student answers." if not a.with_answers else None})


def bank_add(st, a, items, passages, scripts):
    """Store listening scripts written for this student in guiones/<date>-<topic>.json after validating them.
    Ids may be left out: the engine assigns my-... ids so they never collide with the shared bank."""
    if not a.file:
        fail("missing_file", hint="Write the scripts to a JSON file and pass --file <path>.")
    if not os.path.exists(a.file):
        fail("file_not_found", path=a.file)
    try:
        data = read_json(a.file, None)
    except CorruptFile as ex:
        fail("bad_json", detail=str(ex))
    entries = data if isinstance(data, list) else [data]
    existing = {x["id"] for x in items + passages + scripts}
    for x in passages + scripts:
        existing |= {q.get("id") for q in x.get("questions", []) if isinstance(q, dict)}
    stamp = dt.datetime.now().strftime("%Y%m%d%H%M%S")
    ok_entries, added, problems = [], [], []
    for n, it in enumerate(entries, 1):
        if not isinstance(it, dict):
            problems.append({"entry": n, "errors": ["entry must be an object"]})
            continue
        it = dict(it)
        it.setdefault("kind", "script")
        it.setdefault("section", "listening")
        if it.get("kind") != "script":
            problems.append({"entry": n, "id": it.get("id"), "errors": ["bank add takes listening scripts (kind: script)"]})
            continue
        if not it.get("id"):
            base, k = f"my-ls-{str(it.get('part', 'x')).lower()}{stamp}-{n}", 1
            it["id"] = base
            while it["id"] in existing:
                k += 1
                it["id"] = f"{base}-{k}"
        qs = it.get("questions") if isinstance(it.get("questions"), list) else []
        for i, q in enumerate(qs, 1):
            if isinstance(q, dict) and not q.get("id"):
                q["id"] = f"{it['id']}-q{i}"
        errs = validate_entry(it)
        qids = [q.get("id") for q in qs if isinstance(q, dict)]
        if it["id"] in existing:
            errs.append("id already exists in the bank")
        if any(q in existing for q in qids) or len(set(qids)) != len(qids):
            errs.append("question ids must be unique")
        if errs:
            problems.append({"entry": n, "id": it.get("id"), "errors": errs})
            continue
        it["custom"] = True
        it.setdefault("created", now_iso())
        ok_entries.append(it)
        existing.add(it["id"])
        existing |= set(qids)
        added.append(it["id"])
    path = None
    if ok_entries:
        topic = "".join(c for c in str(ok_entries[0].get("topic") or "practice").lower() if c.isalnum() or c == "-")[:30] or "practice"
        os.makedirs(st.p("guiones"), exist_ok=True)
        path = st.p("guiones", f"{today().isoformat()}-{topic}.json")
        try:
            current = read_json(path, [])
        except CorruptFile:
            path = st.p("guiones", f"{stamp}-{topic}.json")
            current = []
        current = current if isinstance(current, list) else [current]
        write_json(path, current + ok_entries)
        st.log("scripts_added", ids=added, file=os.path.basename(path))
    out({"ok": not problems, "added": added, "problems": problems or None, "file": path,
         "next": "Build the player with these ids; scripts without pregenerated audio are spoken in the browser with Kokoro." if added else None})


def cmd_key(st, a):
    """Return answers and explanations for given question ids (for grading after the student answers)."""
    items, passages, scripts = load_bank(st)
    want = set(a.ids.split(","))
    found = {}
    for it in items:
        if it["id"] in want:
            found[it["id"]] = {"answer": it["answer"], "explanation": it.get("explanation"), "skill": it.get("skill"), "type": it.get("type"), "section": "structure"}
    for p in passages:
        for q in p.get("questions", []):
            if q["id"] in want:
                found[q["id"]] = {"answer": q["answer"], "explanation": q.get("explanation"), "skill": q.get("skill"), "type": q.get("type"), "section": "reading"}
    for s in scripts:
        for q in s.get("questions", []):
            if q["id"] in want:
                found[q["id"]] = {"answer": q["answer"], "explanation": q.get("explanation"), "skill": q.get("skill"), "type": s.get("part"), "section": "listening", "script": s["id"]}
    out({"ok": True, "keys": found, "missing": sorted(want - set(found))})


def cmd_mock(st, a):
    require_config(st)
    items, passages, scripts = load_bank(st)
    if a.action == "build":
        rng = random.Random(a.seed)
        seen = answered_ids(st)
        bp = MOCK_BLUEPRINT
        lis = []
        for part, need in bp["listening"].items():
            # personalized practice scripts (guiones/) stay out of mocks: mocks use the reviewed shared bank
            pool = [s for s in scripts if s.get("part") == part and s.get("_folder") != "guiones" and not s.get("custom")]
            rng.shuffle(pool)
            got = 0
            for s in sorted(pool, key=lambda s: any(q["id"] in seen for q in s["questions"])):
                if got >= need:
                    break
                lis.append(s["id"])
                got += len(s["questions"])
        struct = []
        for t, need in bp["structure"].items():
            struct += [x["id"] for x in pick([i for i in items if i.get("type") == t], need, seen, rng)]
        rng.shuffle(passages)
        read = [p["id"] for p in sorted(passages, key=lambda p: any(q["id"] in seen for q in p["questions"]))[: bp["reading"]["passages"]]]
        nq = {
            "listening": sum(len(s["questions"]) for s in scripts if s["id"] in lis),
            "structure": len(struct),
            "reading": sum(len(p["questions"]) for p in passages if p["id"] in read),
        }
        mock = {"id": "mock-" + dt.datetime.now().strftime("%Y%m%d-%H%M"), "created": now_iso(), "full": a.full,
                "minutes": MOCK_MINUTES, "listening_scripts": lis, "structure_items": struct, "reading_passages": read,
                "question_counts": nq, "blueprint": bp,
                "complete": nq["listening"] >= 50 and nq["structure"] >= 40 and nq["reading"] >= 50}
        os.makedirs(st.p("simulacros"), exist_ok=True)
        write_json(st.p("simulacros", mock["id"] + ".json"), mock)
        st.log("mock_built", mock=mock["id"], counts=nq, complete=mock["complete"])
        out({"ok": True, "mock": mock, "warning": None if mock["complete"] else "Bank too small for a full 140-question mock; this is a shorter mock and the estimate is less reliable."})
    elif a.action == "show":
        mock = load_mock(st, a.mock)
        sec = a.section or "structure"
        if sec == "structure":
            byid = {i["id"]: i for i in items}
            res = [public_question(strip(byid[i])) for i in mock["structure_items"] if i in byid]
        elif sec == "reading":
            res = []
            for p in passages:
                if p["id"] in mock["reading_passages"]:
                    p = strip(p)
                    p["questions"] = [public_question(q) for q in p["questions"]]
                    res.append(p)
        else:
            res = [{"id": s["id"], "part": s["part"], "questions": [public_question(q) for q in s["questions"]]}
                   for s in scripts if s["id"] in mock["listening_scripts"]]
        out({"ok": True, "mock": mock["id"], "section": sec, "minutes": MOCK_MINUTES[sec], "items": res})
    elif a.action == "grade":
        mock = load_mock(st, a.mock)
        try:
            answers = read_json(a.answers, None) if a.answers and os.path.exists(a.answers) else json.loads(a.answers or "{}")
        except (CorruptFile, json.JSONDecodeError) as e:
            fail("bad_answers", detail=str(e), hint='Use {"question_id": "A"} with letters A-D.')
        if not isinstance(answers, dict):
            fail("bad_answers", hint='Use {"question_id": "A"} with letters A-D.')
        key = {}
        for s in scripts:
            if s["id"] in mock["listening_scripts"]:
                for q in s["questions"]:
                    key[q["id"]] = ("listening", q["answer"], q.get("skill"))
        for i in items:
            if i["id"] in mock["structure_items"]:
                key[i["id"]] = ("structure", i["answer"], i.get("skill"))
        for p in passages:
            if p["id"] in mock["reading_passages"]:
                for q in p["questions"]:
                    key[q["id"]] = ("reading", q["answer"], q.get("skill"))
        tally = {k: [0, 0] for k in SECTIONS}
        wrong = []
        for qid, (sec, ans, skill) in key.items():
            given = answers.get(qid)
            if isinstance(given, str):
                g = given.strip().upper()
                given = "ABCD".index(g) if g in ("A", "B", "C", "D") else (int(g) if g.isdigit() else None)
            ok = given == ans
            tally[sec][1] += 1
            tally[sec][0] += int(ok)
            st.log("answer", item=qid, section=sec, given=given, correct=ok, skill=skill, context=mock["id"])
            if not ok:
                wrong.append({"id": qid, "section": sec, "given": given, "answer": ans, "skill": skill})
        secs = {k: scaled(k, c, n) for k, (c, n) in tally.items() if n}
        total = total_from_sections(secs)
        st.log("mock", sections=secs, total=total, date=today().isoformat(), mock=mock["id"],
               raw={k: {"correct": c, "of": n} for k, (c, n) in tally.items()}, complete=mock.get("complete"))
        out({"ok": True, "sections": secs, "total": total, "cefr_total": cefr_total(total),
             "raw": {k: {"correct": c, "of": n} for k, (c, n) in tally.items()}, "wrong": wrong,
             "estimate_note": "Estimated with a linear conversion; official ETS conversion tables are not public."})
    else:
        fail("bad_action")


def i18n(st, lang):
    base = read_json(os.path.join(PLUGIN_ROOT, "i18n", "en.json"), {})
    for path in (os.path.join(PLUGIN_ROOT, "i18n", f"{lang}.json"), st.p("i18n", f"{lang}.json")):
        data = read_json(path, None)
        if data:
            base.update(data)
    return base


def stats(st, cfg):
    evs = st.events()
    answers = [e for e in evs if e.get("type") == "answer"]
    sessions = [e for e in evs if e.get("type") == "session_end"]
    by_day = {}
    for s in sessions:
        d = s["ts"][:10]
        by_day[d] = by_day.get(d, 0) + int(s.get("minutes") or 0)
    # streak: consecutive days up to today (or yesterday) with a session
    streak = 0
    d = today()
    if d.isoformat() not in by_day:
        d -= dt.timedelta(days=1)
    while d.isoformat() in by_day:
        streak += 1
        d -= dt.timedelta(days=1)
    errors = {}
    skill_acc = {}
    for a in answers:
        key = a.get("error_type") or a.get("skill")
        sk = (a.get("section"), a.get("skill") or "other")
        acc = skill_acc.setdefault(sk, [0, 0])
        acc[1] += 1
        acc[0] += int(bool(a.get("correct")))
        if not a.get("correct") and key:
            errors[key] = errors.get(key, 0) + 1
    planned = 0
    plan = load_plan(st)
    if plan:
        start = parse_date(plan["created"][:10])
        n = (today() - start).days + 1
        for i in range(max(0, n)):
            day = start + dt.timedelta(days=i)
            for b in plan["weekly"].get(DAY_KEYS[day.weekday()], []):
                planned += b["minutes"]
    vocab = load_vocab(st)
    t = today().isoformat()
    speaking = [e for e in evs if e.get("type") == "speaking"]
    return {
        "answers": len(answers),
        "accuracy": round(sum(1 for a in answers if a.get("correct")) / len(answers), 3) if answers else None,
        "minutes_studied": sum(by_day.values()),
        "minutes_planned": planned,
        "study_days": len(by_day),
        "streak": streak,
        "minutes_by_day": by_day,
        "top_errors": sorted(errors.items(), key=lambda x: -x[1])[:8],
        "skills": [{"section": k[0], "skill": k[1], "correct": v[0], "of": v[1]} for k, v in sorted(skill_acc.items(), key=lambda x: (x[1][0] + 1) / (x[1][1] + 2))][:12],
        "vocab": {"cards": len(vocab["cards"]), "due": sum(1 for c in vocab["cards"] if c.get("due", "") <= t),
                  "learned": sum(1 for c in vocab["cards"] if c.get("interval", 0) >= 21)},
        "speaking": [{"date": s["ts"][:10], "topic": s.get("topic"), "scores": s.get("scores")} for s in speaking][-10:],
        "audio_replays": sum(1 for e in evs if e.get("type") == "audio_replay"),
        "story": story_state(st),
    }



# --------------------------------------------------------------------------- story (short video per lesson)
PLATFORMS = [("tiktok.com", "tiktok"), ("instagram.com", "instagram"), ("youtube.com", "youtube"), ("youtu.be", "youtube"),
             ("facebook.com", "facebook"), ("fb.watch", "facebook"), ("x.com", "x"), ("twitter.com", "x"),
             ("linkedin.com", "linkedin"), ("threads.net", "threads"), ("threads.com", "threads")]
ACHIEVEMENTS = [("first_video", 1), ("five_videos", 5), ("ten_videos", 10), ("twenty_five_videos", 25), ("fifty_videos", 50)]
CHECKIN_KEYS = ("lesson", "mood", "hardest", "frustrated", "accompanied", "learned", "takeaway", "proud", "note")


def platform_of(url):
    from urllib.parse import urlparse
    try:
        u = urlparse(url.strip())
    except ValueError:
        return None, None
    if u.scheme not in ("http", "https") or not u.netloc or " " in url.strip():
        return None, None
    host = u.netloc.lower().split("@")[-1].split(":")[0]
    for dom, name in PLATFORMS:
        if host == dom or host.endswith("." + dom):
            return url.strip(), name
    return url.strip(), "other"


def story_state(st):
    scripts = st.events("video_script")
    links = st.events("video_link")
    n = len({l.get("url") for l in links})
    return {
        "episodes": len(scripts),
        "links": n,
        "platforms": sorted({l.get("platform") for l in links if l.get("platform")}),
        "achievements": [k for k, need in ACHIEVEMENTS if n >= need],
        "recent": [
            {"episode": e.get("episode"), "date": e["ts"][:10], "summary": e.get("summary"),
             "url": next((l.get("url") for l in reversed(links) if l.get("episode") == e.get("episode")), None),
             "platform": next((l.get("platform") for l in reversed(links) if l.get("episode") == e.get("episode")), None)}
            for e in scripts[-8:]
        ],
    }


def cmd_story(st, a):
    cfg = require_config(st)
    if a.action == "context":
        t = today().isoformat()
        evs = st.events()
        todays = [e for e in evs if e.get("ts", "")[:10] == t]
        ans = [e for e in todays if e.get("type") == "answer"]
        by_sec = {}
        for e in ans:
            d = by_sec.setdefault(e.get("section"), {"answered": 0, "correct": 0})
            d["answered"] += 1
            d["correct"] += int(bool(e.get("correct")))
        errs = {}
        for e in ans:
            if not e.get("correct"):
                k = e.get("error_type") or e.get("skill")
                if k:
                    errs[k] = errs.get(k, 0) + 1
        first = next((e for e in evs if e.get("type") == "init"), evs[0] if evs else {"ts": now_iso()})
        start = parse_date(first["ts"][:10])
        exam = parse_date(cfg["exam_date"]) if cfg.get("exam_date") else None
        plan = load_plan(st)
        ms = measures(st)
        cur = current_level(st)
        scripts = st.events("video_script")
        checkins = [e for e in todays if e.get("type") == "checkin"]
        out({
            "ok": True,
            "episode": len(scripts) + 1,
            "day_number": (today() - start).days + 1,
            "days_total": (exam - start).days if exam else None,
            "days_left": (exam - today()).days if exam else None,
            "target": cfg.get("target_score"),
            "first_score": total_from_sections(ms[0]["sections"]) if ms else None,
            "current_score": cur["total"],
            "phase": phase_for(plan, today()) if plan else None,
            "streak": stats(st, cfg)["streak"],
            "today": {
                "answers_by_section": by_sec,
                "top_errors": sorted(errs.items(), key=lambda x: -x[1])[:3],
                "speaking": [{"topic": e.get("topic"), "scores": e.get("scores")} for e in todays if e.get("type") == "speaking"],
                "vocab_reviewed": sum(1 for e in todays if e.get("type") == "vocab_review"),
                "vocab_added": [e.get("word") for e in todays if e.get("type") == "vocab_add"],
                "mock": next(({"total": e.get("total"), "sections": e.get("sections")} for e in todays if e.get("type") == "mock"), None),
                "minutes": sum(int(e.get("minutes") or 0) for e in todays if e.get("type") == "session_end"),
            },
            "checkin": checkins[-1] if checkins else None,
            "previous_episodes": [{"episode": e.get("episode"), "date": e["ts"][:10], "summary": e.get("summary"),
                                   "cliffhanger": e.get("cliffhanger")} for e in scripts[-3:]],
            "language": cfg.get("video_language") or cfg.get("ui_language", "en"),
            "format": {"seconds": [20, 30], "beats": ["hook", "what_i_did", "how_i_felt", "progress", "next"]},
        })
    elif a.action == "checkin":
        try:
            data = json.loads(a.data or "{}")
        except json.JSONDecodeError as e:
            fail("bad_json", detail=str(e))
        if not isinstance(data, dict) or not data:
            fail("data_must_be_object")
        clean = {k: data[k] for k in CHECKIN_KEYS if k in data}
        if "mood" in clean:
            try:
                clean["mood"] = max(1, min(5, int(clean["mood"])))
            except (TypeError, ValueError):
                fail("mood_must_be_1_to_5")
        if not clean:
            fail("no_known_keys", valid=list(CHECKIN_KEYS))
        out({"ok": True, "event": st.log("checkin", **clean)})
    elif a.action == "save":
        text = (a.text or "").strip()
        if a.text_file:
            if not os.path.exists(a.text_file):
                fail("file_not_found", path=a.text_file)
            with open(a.text_file, encoding="utf-8") as f:
                text = f.read().strip()
        if not text:
            fail("missing_text")
        ep = len(st.events("video_script")) + 1
        os.makedirs(st.p("videos"), exist_ok=True)
        path = st.p("videos", f"episodio-{ep:03d}.md")
        with open(path, "w", encoding="utf-8") as f:
            f.write(f"# Episode {ep} \u00b7 {today().isoformat()}\n\n{text}\n")
        ev = st.log("video_script", episode=ep, summary=a.summary, cliffhanger=a.cliffhanger, seconds=a.seconds,
                    lesson=a.lesson, file=os.path.relpath(path, st.root))
        out({"ok": True, "episode": ep, "path": path, "event": ev})
    elif a.action == "link":
        if not teaching_style(st, cfg)["publish_allowed"]:
            fail("publish_not_allowed", hint="Student is under 18 and no guardian consent is recorded (profile set --set guardian_ok_publish=true).")
        url, platform = platform_of(a.url or "")
        if not url:
            fail("bad_url", hint="Paste the full public link, starting with https://")
        links = st.events("video_link")
        if any(l.get("url") == url for l in links):
            out({"ok": True, "duplicate": True, "story": story_state(st)})
            return
        scripts = st.events("video_script")
        ep = a.episode or (scripts[-1].get("episode") if scripts else None)
        before = set(story_state(st)["achievements"])
        ev = st.log("video_link", url=url, platform=platform, episode=ep)
        state = story_state(st)
        out({"ok": True, "event": ev, "new_achievements": [x for x in state["achievements"] if x not in before], "story": state})
    else:
        out({"ok": True, "story": story_state(st)})

def brand_inject(html):
    """Embed the brand font (Atkinson Hyperlegible, OFL) and logo so generated pages work offline on any device."""
    import base64
    css = []
    for w in (400, 700):
        fp = os.path.join(PLUGIN_ROOT, "assets", "fonts", f"atkinson-hyperlegible-{w}.woff2")
        if os.path.exists(fp):
            with open(fp, "rb") as f:
                b64 = base64.b64encode(f.read()).decode()
            css.append("@font-face{font-family:'Atkinson Hyperlegible';font-style:normal;font-weight:%d;"
                       "font-display:swap;src:url(data:font/woff2;base64,%s) format('woff2')}" % (w, b64))
    html = html.replace("/*__TOPLEXIO_FONTS__*/", "\n".join(css))
    lp = os.path.join(PLUGIN_ROOT, "assets", "logo", "toplexio-icon-small.svg")
    logo = ""
    if os.path.exists(lp):
        with open(lp, encoding="utf-8") as f:
            logo = f.read().replace('role="img"', 'role="img" class="logo"')
    return html.replace("<!--__TOPLEXIO_LOGO__-->", logo)


def cmd_dashboard(st, a):
    cfg = require_config(st)
    tpl_path = os.path.join(PLUGIN_ROOT, "templates", "dashboard.html")
    with open(tpl_path, encoding="utf-8") as f:
        tpl = f.read()
    cur = current_level(st)
    data = {
        "generated": now_iso(),
        "version": VERSION,
        "config": cfg,
        "current": cur,
        "targets": section_targets(cfg.get("target_score", 550)),
        "scale": SCALE,
        "total_scale": TOTAL,
        "measures": [{"type": m["type"], "date": m.get("date") or m["ts"][:10], "sections": m["sections"],
                      "total": total_from_sections(m["sections"])} for m in measures(st)],
        "projection": projection(st, cfg),
        "pace": pace_report(st, cfg),
        "teaching": {k: v for k, v in teaching_style(st, cfg).items() if k not in ("minor", "native_share_by_topic", "interests")},
        "goal_changes": [{"date": e["ts"][:10], "from": e.get("from"), "to": e.get("to"), "reason": e.get("reason")} for e in st.events("goal_change")],
        "plan": load_plan(st),
        "stats": stats(st, cfg),
        "today": today().isoformat(),
        "student_name": load_profile(st).get("name"),
        "t": i18n(st, cfg.get("ui_language", "en")),
    }
    payload = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    html = tpl.replace("/*__TOPLEXIO_DATA__*/null", payload)
    html = brand_inject(html.replace("__LANG__", str(cfg.get("ui_language", "en"))))
    path = st.p("dashboard.html")
    with open(path, "w", encoding="utf-8") as f:
        f.write(html)
    out({"ok": True, "path": path, "summary": {"total": cur["total"], "target": cfg.get("target_score"), "streak": data["stats"]["streak"]}})


def render_script_audio(script, accent="american", speed=1.0, with_questions=True, out_path=None):
    """Render a listening script to a 24 kHz mono WAV with Kokoro (optional dependency, Apache-2.0)."""
    try:
        import numpy as np
        from kokoro import KPipeline
    except Exception as e:  # pragma: no cover - depends on the environment
        fail("kokoro_missing", detail=str(e),
             hint="pip install kokoro soundfile (Python 3.10-3.12). Pregenerated audio in data/audio is used when available.")
    import wave
    lang = "b" if accent == "british" else "a"
    voices = read_json(os.path.join(PLUGIN_ROOT, "data", "voices.json"), {})[accent]
    pipe = KPipeline(lang_code=lang)
    sr = 24000
    gap = np.zeros(int(sr * 0.6), dtype=np.float32)
    chunks = []
    lines = list(script["lines"])
    if with_questions:
        for q in script.get("questions", []):
            lines.append({"speaker": "N", "text": q["prompt"]})
    for ln in lines:
        voice = voices.get(ln.get("speaker"), voices["N"])
        for _, _, audio in pipe(ln["text"], voice=voice, speed=speed):
            chunks.append(np.asarray(audio, dtype=np.float32))
        chunks.append(gap)
    wav = np.concatenate(chunks) if chunks else gap
    pcm = (np.clip(wav, -1, 1) * 32767).astype("<i2").tobytes()
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with wave.open(out_path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(pcm)
    return round(len(wav) / sr, 1)


def audio_path(st, script_id, accent="american"):
    """Student-generated audio first, then audio shipped with the plugin (data/audio/<accent>/)."""
    for base in (st.p("audio"), os.path.join(PLUGIN_ROOT, "data", "audio", accent)):
        for ext in (".m4a", ".mp3", ".wav"):
            path = os.path.join(base, script_id + ext)
            if os.path.exists(path):
                return path
    return None


AUDIO_MIME = {".m4a": "audio/mp4", ".mp3": "audio/mpeg", ".wav": "audio/wav"}


def cmd_tts(st, a):
    cfg = require_config(st)
    _, _, scripts = load_bank(st)
    script = next((s for s in scripts if s["id"] == a.script), None)
    if script is None and os.path.exists(a.script):
        try:
            script = read_json(a.script)
        except CorruptFile:
            fail("script_corrupt", path=a.script)
        if not isinstance(script, dict) or validate_entry(script) or script.get("kind") != "script":
            fail("script_invalid", path=a.script)
    if script is None:
        fail("script_not_found", script=a.script)
    accent = cfg.get("audio_accent", "american")
    existing = audio_path(st, script["id"], accent)
    if existing and not a.force and a.speed == 1.0:
        out({"ok": True, "path": existing, "pregenerated": True})
        return
    path = st.p("audio", script["id"] + ".wav")
    secs = render_script_audio(script, accent, a.speed, not a.no_questions, path)
    st.log("audio_generated", script=script["id"], seconds=secs)
    out({"ok": True, "path": path, "seconds": secs, "pregenerated": False})


def cmd_player(st, a):
    """Build listening.html: pregenerated audio is embedded; scripts without audio are spoken in the
    browser with Kokoro (kokoro-js, Apache-2.0), so personalized scripts need no installation."""
    cfg = require_config(st)
    _, _, scripts = load_bank(st)
    ids = [x.strip() for x in (a.scripts or "").split(",") if x.strip()]
    if not ids:
        fail("no_scripts", hint="Pass --scripts id1,id2")
    byid = {s["id"]: s for s in scripts}
    missing = [i for i in ids if i not in byid]
    if missing:
        fail("script_not_found", scripts=missing)
    import base64
    accent = cfg.get("audio_accent", "american")
    voices = read_json(os.path.join(PLUGIN_ROOT, "data", "voices.json"), {}).get(accent, {})
    entries, live = [], 0
    for sid in ids:
        s = byid[sid]
        e = {"id": s["id"], "part": s["part"], "questions": [public_question(q) for q in s["questions"]]}
        path = None if a.live else audio_path(st, s["id"], accent)
        if path:
            with open(path, "rb") as f:
                e["audio"] = f"data:{AUDIO_MIME[os.path.splitext(path)[1]]};base64," + base64.b64encode(f.read()).decode()
        else:
            live += 1
            e["speak"] = [{"voice": voices.get(ln.get("speaker"), voices.get("N", "af_heart")), "text": ln["text"]}
                          for ln in s["lines"]] + [{"voice": voices.get("N", "af_heart"), "text": q["prompt"]} for q in s["questions"]]
        entries.append(e)
    tpl = open(os.path.join(PLUGIN_ROOT, "templates", "player.html"), encoding="utf-8").read()
    data = {"entries": entries, "t": i18n(st, cfg.get("ui_language", "en")), "max_plays": a.max_plays,
            "speed": a.speed, "kokoro": {"module": KOKORO_JS, "model": KOKORO_MODEL}}
    html = tpl.replace("/*__TOPLEXIO_DATA__*/null", json.dumps(data, ensure_ascii=False).replace("</", "<\\/"))
    html = brand_inject(html.replace("__LANG__", str(cfg.get("ui_language", "en"))))
    path = st.p("listening.html")
    with open(path, "w", encoding="utf-8") as f:
        f.write(html)
    st.log("player_built", scripts=ids, live=live)
    out({"ok": True, "path": path, "scripts": ids, "live_scripts": live,
         "note": "Scripts without pregenerated audio are spoken in the browser with Kokoro; the first time it downloads the voice model (~90 MB, needs internet), then it is cached." if live else None})


KOKORO_JS = "https://cdn.jsdelivr.net/npm/kokoro-js@1.2.1/+esm"
KOKORO_MODEL = "onnx-community/Kokoro-82M-v1.0-ONNX"


class JsonArgParser(argparse.ArgumentParser):
    """Argument errors are reported as JSON too, so Claude always gets a machine-readable answer."""
    def error(self, message):
        fail("bad_arguments", detail=message, usage=self.format_usage().strip())


def main(argv=None):
    ap = JsonArgParser(prog="toplexio", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dir", default=os.environ.get("TOPLEXIO_DIR", "."), help="Student folder")
    sub = ap.add_subparsers(dest="cmd", required=True)

    sub.add_parser("init", help="Create the student folder and default config")
    p = sub.add_parser("config", help="Show or change settings: --set key=value ...")
    p.add_argument("--set", nargs="*")
    p = sub.add_parser("measure", help="Record a diagnostic, baseline (previous score) or mock result")
    p.add_argument("--kind", choices=MEASURE_TYPES, required=True)
    for k in SECTIONS:
        p.add_argument("--" + k, type=int)
    p.add_argument("--date")
    p.add_argument("--source", help="e.g. 'TOEFL ITP official', 'ETS practice test', 'school placement'")
    p.add_argument("--note")
    p = sub.add_parser("answer", help="Log one answered question")
    p.add_argument("--item")
    p.add_argument("--section", required=True)
    p.add_argument("--qtype")
    p.add_argument("--skill")
    p.add_argument("--given")
    p.add_argument("--correct", type=lambda v: str(v).lower() in ("1", "true", "yes"), required=True)
    p.add_argument("--seconds", type=float)
    p.add_argument("--error-type")
    p.add_argument("--context")
    p = sub.add_parser("log", help="Log any event: --type session_start|session_end|speaking|audio_replay|... --data JSON")
    p.add_argument("--type", required=True)
    p.add_argument("--data")
    sub.add_parser("status", help="Everything Claude needs at the start of a session")
    sub.add_parser("plan", help="Build or rebuild plan.json")
    p = sub.add_parser("vocab", help="Spaced repetition deck")
    p.add_argument("action", choices=["add", "due", "review", "stats"])
    p.add_argument("--word")
    p.add_argument("--meaning")
    p.add_argument("--example")
    p.add_argument("--source")
    p.add_argument("--quality", type=int, default=4, help="0-5, SM-2 scale")
    p.add_argument("--limit", type=int, default=20)
    p = sub.add_parser("bank", help="Item bank: pick, stats, validate")
    p.add_argument("action", choices=["pick", "stats", "validate", "add"])
    p.add_argument("--level", type=int, help="Listening: prefer scripts of this difficulty (1-3)")
    p.add_argument("--topic", help="Listening: prefer scripts with this topic tag")
    p.add_argument("--section")
    p.add_argument("--qtype")
    p.add_argument("--part")
    p.add_argument("--n", type=int, default=10)
    p.add_argument("--seed", type=int)
    p.add_argument("--file")
    p.add_argument("--with-answers", action="store_true")
    p = sub.add_parser("key", help="Answers and explanations for question ids")
    p.add_argument("--ids", required=True)
    p = sub.add_parser("mock", help="Build or grade a mock test")
    p.add_argument("action", choices=["build", "show", "grade"])
    p.add_argument("--section", choices=SECTIONS)
    p.add_argument("--mock")
    p.add_argument("--answers", help="JSON file or JSON string {question_id: option_index}")
    p.add_argument("--seed", type=int)
    p.add_argument("--full", action="store_true", default=True)
    sub.add_parser("dashboard", help="Write dashboard.html in the student folder")
    p = sub.add_parser("tts", help="Generate audio for a listening script with Kokoro")
    p.add_argument("--script", required=True, help="Script id from the bank or a path to a script JSON")
    p.add_argument("--speed", type=float, default=1.0)
    p.add_argument("--no-questions", action="store_true")
    p.add_argument("--force", action="store_true", help="Regenerate even if pregenerated audio exists")
    p = sub.add_parser("player", help="Build listening.html to play generated audio offline")
    p.add_argument("--scripts", required=True, help="Comma-separated script ids")
    p.add_argument("--max-plays", type=int, default=1)
    p.add_argument("--live", action="store_true", help="Speak every script in the browser even if pregenerated audio exists")
    p.add_argument("--speed", type=float, default=1.0)

    p = sub.add_parser("goal", help="Change target score or exam date and replan: check | set | history")
    p.add_argument("action", choices=["check", "set", "history"])
    p.add_argument("--target", type=int)
    p.add_argument("--date")
    p.add_argument("--reason")
    p = sub.add_parser("pace", help="Required vs real progress, adherence and suggested adjustments")
    p.add_argument("--log", action="store_true", help="Record this check in the history")
    p = sub.add_parser("profile", help="Student profile for adaptive teaching: show | set --set key=value")
    p.add_argument("action", choices=["show", "set"])
    p.add_argument("--set", nargs="*")
    p = sub.add_parser("adapt", help="Adaptive teaching: signal --kind ... --topic ... --section ... | review | show | reset")
    p.add_argument("action", choices=["signal", "review", "show", "reset"])
    p.add_argument("--kind", help="not_understood, too_hard, frustrated, understood, too_easy, simpler, harder, normal (comma list ok)")
    p.add_argument("--topic")
    p.add_argument("--section")
    p.add_argument("--note")
    p = sub.add_parser("story", help="Short video per lesson: context, checkin, save, link, list")
    p.add_argument("action", choices=["context", "checkin", "save", "link", "list"])
    p.add_argument("--data", help="checkin answers as JSON")
    p.add_argument("--text")
    p.add_argument("--text-file")
    p.add_argument("--summary")
    p.add_argument("--cliffhanger")
    p.add_argument("--seconds", type=int)
    p.add_argument("--lesson")
    p.add_argument("--url")
    p.add_argument("--episode", type=int)

    a = ap.parse_args(argv)
    st = Student(a.dir)
    try:
        _dispatch(st, a)
    except SystemExit:
        raise
    except CorruptFile as e:
        fail("corrupt_file", detail=str(e))
    except Exception as e:  # last-resort: always answer in JSON
        import traceback
        fail("internal_error", detail=f"{type(e).__name__}: {e}", where=traceback.format_exc().strip().splitlines()[-3:])


def _dispatch(st, a):
    {"init": cmd_init, "config": cmd_config, "measure": cmd_measure, "answer": cmd_answer, "log": cmd_log,
     "status": cmd_status, "plan": cmd_plan, "vocab": cmd_vocab, "bank": cmd_bank, "key": cmd_key,
     "mock": cmd_mock, "dashboard": cmd_dashboard, "tts": cmd_tts, "player": cmd_player, "story": cmd_story, "goal": cmd_goal, "pace": cmd_pace, "profile": cmd_profile, "adapt": cmd_adapt}[a.cmd](st, a)


if __name__ == "__main__":
    main()
