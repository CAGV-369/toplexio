"""Stress test: simulated students with edge cases, bad inputs and corrupt files. Run: python3 tests/simulate_students.py"""
import json, os, random, subprocess, sys, tempfile, shutil, traceback
ENGINE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "engine", "toplexio.py")
problems = []
def run(d, *args, env=None):
    e = dict(os.environ); e.update(env or {})
    r = subprocess.run([sys.executable, "-I", ENGINE, "--dir", d, *map(str, args)], capture_output=True, text=True, env=e)
    tag = " ".join(map(str, args))[:120]
    if "Traceback" in r.stderr:
        problems.append(("TRACEBACK", tag, r.stderr.strip().splitlines()[-1]))
        return None
    try:
        j = json.loads(r.stdout)
    except Exception:
        problems.append(("NOJSON", tag, (r.stdout + r.stderr)[:200]))
        return None
    if j.get("error") == "internal_error":
        problems.append(("INTERNAL", tag, j.get("detail"), j.get("where")))
    if r.returncode != 0 and j.get("ok") is not False:
        problems.append(("RC", tag, r.returncode))
    return j

def persona(name, cfgs, extra=None, env=None):
    d = tempfile.mkdtemp(prefix=f"st {name} ñ ")
    run(d, "status", env=env)  # before init
    run(d, "init", env=env)
    run(d, "config", "--set", *cfgs, env=env)
    run(d, "plan", env=env); run(d, "status", env=env); run(d, "dashboard", env=env)
    if extra: extra(d, env)
    run(d, "dashboard", env=env); run(d, "story", "context", env=env); run(d, "status", env=env)
    return d

def normal(d, env):
    run(d, "measure", "--kind", "diagnostic", "--listening", 45, "--structure", 47, "--reading", 44, "--date", "2026-11-01", env=env)
    for i in range(30):
        run(d, "answer", "--section", random.choice(["structure","reading","listening"]), "--correct", random.choice(["true","false"]), "--item", f"x{i}", "--skill", "s", env=env)
    m = run(d, "mock", "build", env=env)
    if m and m.get("mock"):
        mid = m["mock"]["id"]
        for sec in ("listening","structure","reading"): run(d, "mock", "show", "--mock", mid, "--section", sec, env=env)
        run(d, "mock", "grade", "--mock", mid, "--answers", '{"st-c001":"b","st-c002":"Z","st-c003":7,"st-c004":null}', env=env)
    run(d, "story", "checkin", "--data", '{"mood":"9","hardest":"inversion","frustrated":"sí 😤"}', env=env)
    run(d, "story", "save", "--text", "EPISODE 1 ...", "--summary", "primer día", env=env)
    run(d, "story", "link", "--url", "https://www.tiktok.com/@x/video/1", env=env)
    run(d, "story", "link", "--url", "https://www.tiktok.com/@x/video/1", env=env)
    run(d, "log", "--type", "session_end", "--data", '{"minutes": "45"}', env=env)
    for args in [("goal","check"),("goal","check","--target",700),("goal","set","--target",600),("goal","set","--date","2027-02-30"),
                 ("goal","set","--date","2027-09-15","--reason","más tiempo ñ"),("goal","history"),("pace",),("pace","--log"),
                 ("config","--set","study_days=mon,wed","minutes_per_day=30"),("goal","set","--target",310)]:
        run(d, *args, env=env)
    for args in [("profile","show"),("profile","set","--set","age=15","school_level=high_school","english_comfort=1","learning_styles=visual","interests=anime,fútbol"),
                 ("profile","set","--set","age=abc"),("profile","set","--set","learning_styles=dance"),("profile","set","--set","nope=1"),("profile","set","--set","age"),
                 ("adapt","signal","--kind","not_understood","--topic","Inversión ñ","--section","structure"),("adapt","signal","--kind","not_understood","--topic","Inversión ñ","--section","structure"),
                 ("adapt","signal","--kind","frustrated,too_hard","--section","listening"),("adapt","signal","--kind","simpler"),("adapt","signal","--kind","harder","--section","reading"),
                 ("adapt","signal","--kind","understood","--section","speaking"),("adapt","signal"),("adapt","review"),("adapt","show"),("adapt","reset"),
                 ("bank","pick","--section","listening","--n",3)]:
        run(d, *args, env=env)
    run(d, "vocab", "add", "--word", "Ñandú", env=env); run(d, "vocab", "review", "--word", "ñandú", "--quality", 9, env=env)

def bad_inputs(d, env):
    for args in [("config","--set","target_score=abc"),("config","--set","target_score=900"),("config","--set","exam_date=01/06/2027"),
                 ("config","--set","study_days="),("config","--set","minutes_per_day=0"),("config","--set","minutes_per_day=-5"),
                 ("config","--set","nokey=1"),("config","--set","novalue"),("config","--set","audio_accent=australian"),
                 ("measure","--kind","baseline"),("measure","--kind","baseline","--listening",99),
                 ("answer","--section","speaking","--correct","true"),("log","--type","x","--data","not json"),("log","--type","x","--data","[1,2]"),
                 ("mock","grade","--mock","nope","--answers","{}"),("mock","show","--mock","nope"),("mock","grade"),
                 ("key","--ids",""),("bank","pick"),("bank","pick","--section","reading","--n",0),("bank","pick","--section","structure","--n",-3),
                 ("bank","validate","--file","/nonexistent.json"),("vocab","add"),("vocab","review","--word","none"),
                 ("story","checkin"),("story","checkin","--data","{}"),("story","checkin","--data","{bad"),("story","checkin","--data",'{"mood":"happy"}'),
                 ("story","save"),("story","save","--text-file","/nope"),("story","link","--url","tiktok.com/abc"),("story","link","--url","javascript:alert(1)"),
                 ("story","link"),("tts","--script","nope"),("tts","--script","ls-a001"),("player","--scripts","ls-a001"),("player","--scripts",""),
                 ("goal","set"),("goal","set","--target","x"),("goal","bogus"),("pace","--x"),
                 ("dashboard",),("plan",),("status",)]:
        run(d, *args, env=env)

def corrupt(d, env):
    with open(os.path.join(d,"historial.jsonl"),"a") as f: f.write('{"broken\n\n{"ts":"bad","type":"answer"}\n[1,2]\n"str"\n{"type":"mock","sections":{"listening":"50"}}\n')
    with open(os.path.join(d,"banco","mine.json"),"w") as f: f.write("{not json")
    with open(os.path.join(d,"vocab.json"),"w") as f: f.write("[]")
    with open(os.path.join(d,"plan.json"),"w") as f: f.write("{}")
    with open(os.path.join(d,"perfil.json"),"w") as f: f.write("[1,2")
    with open(os.path.join(d,"adaptacion.json"),"w") as f: f.write('{"levels": "x", "topics": [], "reviews": {}}')
    normal(d, env); bad_inputs(d, env)
    run(d, "bank", "validate", env=env); run(d, "bank", "stats", env=env)

def badcfg(d, env):
    with open(os.path.join(d,"config.json"),"w") as f: f.write('{"target_score": "650", "exam_date": "garbage", "study_days": "mon", "minutes_per_day": null}')
    for c in ("status","plan","dashboard",("story","context")):
        run(d, *(c if isinstance(c, tuple) else (c,)), env=env)
    with open(os.path.join(d,"config.json"),"w") as f: f.write('not json')
    run(d, "status", env=env)

random.seed(1)
P = [
 ("parent", ["ui_language=es","target_score=650","exam_date=2027-06-01","minutes_per_day=90"], normal, None),
 ("noexam", ["target_score=500"], normal, None),
 ("tomorrow", ["exam_date=2026-12-10","target_score=677"], normal, None),
 ("past", ["exam_date=2026-01-01"], normal, None),
 ("today", ["exam_date=TODAY"], normal, None),
 ("oneday", ["study_days=sun","minutes_per_day=10","speaking=false"], normal, None),
 ("far", ["exam_date=2030-12-31","minutes_per_day=600"], normal, None),
 ("pt", ["ui_language=pt","video_language=en"], normal, None),
 ("bad", ["exam_date=2027-06-01"], bad_inputs, None),
 ("corrupt", ["exam_date=2027-06-01"], corrupt, None),
 ("badcfg", [], badcfg, None),
 ("tokyo", ["exam_date=2027-06-01"], normal, {"TZ":"Asia/Tokyo"}),
 ("hawaii", ["exam_date=2027-06-01"], normal, {"TZ":"Pacific/Honolulu"}),
]
import datetime
dirs = []
for name, cfg, fn, env in P:
    cfg = [c.replace("TODAY", datetime.date.today().isoformat()) for c in cfg]
    try:
        dirs.append(persona(name, cfg, fn, env))
    except Exception:
        problems.append(("HARNESS", name, traceback.format_exc()[-300:]))
seen = set()
for p in problems:
    k = (p[0], p[2] if isinstance(p[2], str) else str(p[2]))
    if k in seen: continue
    seen.add(k); print(p)
print("TOTAL", len(problems), "unique", len(seen))
for d in dirs: shutil.rmtree(d, ignore_errors=True)
