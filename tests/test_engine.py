"""End-to-end tests for the Toplexio engine. Run: python3 -m unittest discover -s tests"""
import json, os, subprocess, sys, tempfile, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENGINE = os.path.join(ROOT, "engine", "toplexio.py")


def run(d, *args):
    r = subprocess.run([sys.executable, "-I", ENGINE, "--dir", d, *args], capture_output=True, text=True)
    return json.loads(r.stdout) if r.stdout.strip() else {"ok": False, "stderr": r.stderr}


class EngineTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.d = self.tmp.name
        run(self.d, "init")
        run(self.d, "config", "--set", "target_score=650", "exam_date=2027-06-01", "ui_language=es")

    def tearDown(self):
        self.tmp.cleanup()

    def test_bank_is_valid(self):
        r = run(self.d, "bank", "validate")
        self.assertTrue(r["ok"], r.get("problems"))
        self.assertGreater(r["checked"], 50)

    def test_answers_hidden_by_default(self):
        r = run(self.d, "bank", "pick", "--section", "structure", "--n", "5")
        self.assertEqual(r["count"], 5)
        for it in r["items"]:
            self.assertNotIn("answer", it)
            self.assertNotIn("explanation", it)

    def test_baseline_plan_status(self):
        r = run(self.d, "measure", "--kind", "baseline", "--listening", "50", "--structure", "52", "--reading", "49", "--date", "2026-11-01")
        self.assertEqual(r["event"]["total"], 503)
        plan = run(self.d, "plan")["plan"]
        self.assertEqual(plan["exam_date"], "2027-06-01")
        self.assertEqual([p["key"] for p in plan["phases"]][-1], "taper")
        self.assertTrue(plan["mock_dates"])
        st = run(self.d, "status")
        self.assertEqual(st["current"]["total"], 503)
        self.assertFalse(st["needs_start_point"])

    def test_mock_cycle_and_dashboard(self):
        m = run(self.d, "mock", "build", "--seed", "1")["mock"]
        shown = run(self.d, "mock", "show", "--mock", m["id"], "--section", "structure")
        self.assertTrue(all("answer" not in x for x in shown["items"]))
        g = run(self.d, "mock", "grade", "--mock", m["id"], "--answers", "{}")
        self.assertEqual(g["total"], 310)
        run(self.d, "log", "--type", "session_end", "--data", '{"minutes": 30}')
        dash = run(self.d, "dashboard")
        html = open(dash["path"], encoding="utf-8").read()
        self.assertNotIn("/*__TOPLEXIO_DATA__*/null", html)
        self.assertIn('lang="es"', html)

    def test_vocab_sm2(self):
        run(self.d, "vocab", "add", "--word", "thrive", "--meaning", "prosperar")
        self.assertEqual(run(self.d, "vocab", "due")["total_due"], 1)
        c = run(self.d, "vocab", "review", "--word", "thrive", "--quality", "5")["card"]
        self.assertEqual(c["interval"], 1)
        self.assertEqual(run(self.d, "vocab", "due")["total_due"], 0)

    def test_history_is_append_only_jsonl(self):
        run(self.d, "answer", "--section", "structure", "--correct", "true", "--item", "st-c001")
        lines = open(os.path.join(self.d, "historial.jsonl"), encoding="utf-8").read().strip().splitlines()
        evs = [json.loads(x) for x in lines]
        self.assertTrue(all("ts" in e and "type" in e for e in evs))
        self.assertEqual(evs[-1]["type"], "answer")

    def test_config_rejects_bad_values(self):
        for kv in ("target_score=abc", "target_score=900", "exam_date=01/06/2027", "exam_date=2020-01-01",
                   "study_days=", "minutes_per_day=0", "audio_accent=australian", "nokey=1"):
            r = run(self.d, "config", "--set", kv)
            self.assertFalse(r["ok"], kv)
        self.assertEqual(run(self.d, "status")["config"]["target_score"], 650)

    def test_story_cycle(self):
        ctx = run(self.d, "story", "context")
        self.assertEqual(ctx["episode"], 1)
        self.assertEqual(ctx["language"], "es")
        self.assertTrue(run(self.d, "story", "checkin", "--data", '{"mood": 4, "hardest": "inversion"}')["ok"])
        self.assertFalse(run(self.d, "story", "checkin", "--data", "{bad")["ok"])
        sv = run(self.d, "story", "save", "--text", "EPISODE 1", "--summary", "first day")
        self.assertTrue(os.path.exists(sv["path"]))
        self.assertFalse(run(self.d, "story", "link", "--url", "javascript:alert(1)")["ok"])
        ln = run(self.d, "story", "link", "--url", "https://www.instagram.com/reel/abc/")
        self.assertEqual(ln["event"]["platform"], "instagram")
        self.assertEqual(ln["new_achievements"], ["first_video"])
        self.assertTrue(run(self.d, "story", "link", "--url", "https://www.instagram.com/reel/abc/")["duplicate"])
        self.assertEqual(run(self.d, "story", "context")["episode"], 2)

    def test_corrupt_files_never_crash(self):
        with open(os.path.join(self.d, "historial.jsonl"), "a") as f:
            f.write('{"broken\n[1]\n{"ts":"x","type":"answer"}\n')
        with open(os.path.join(self.d, "vocab.json"), "w") as f:
            f.write("[]")
        with open(os.path.join(self.d, "banco", "mine.json"), "w") as f:
            f.write("{oops")
        for args in (("status",), ("plan",), ("dashboard",), ("vocab", "due"), ("bank", "stats"), ("story", "context")):
            r = run(self.d, *args)
            self.assertTrue(r.get("ok"), (args, r))

    def test_goal_change_replans_and_keeps_history(self):
        run(self.d, "measure", "--kind", "diagnostic", "--listening", "48", "--structure", "50", "--reading", "47")
        run(self.d, "plan")
        chk = run(self.d, "goal", "check", "--target", "677", "--date", "2026-12-31")
        self.assertIn(chk["feasibility"]["level"], ("very_demanding", "unrealistic"))
        r = run(self.d, "goal", "set", "--target", "600", "--date", "2027-08-01", "--reason", "more time")
        self.assertTrue(r["changed"])
        self.assertEqual(r["plan"]["exam_date"], "2027-08-01")
        self.assertEqual(r["plan"]["target_total"], 600)
        h = run(self.d, "goal", "history")
        self.assertEqual(h["changes"][-1]["to"]["target"], 600)
        self.assertTrue(h["plans_archived"])
        self.assertFalse(run(self.d, "goal", "set", "--date", "2020-01-01")["ok"])
        self.assertTrue(run(self.d, "config", "--set", "minutes_per_day=45")["replanned"])

    def test_pace_report(self):
        p = run(self.d, "pace")
        self.assertEqual(p["status"], "insufficient_data")
        self.assertEqual(p["recommendations"][0]["code"], "take_diagnostic")
        run(self.d, "measure", "--kind", "diagnostic", "--listening", "45", "--structure", "45", "--reading", "45", "--date", "2026-10-01")
        run(self.d, "measure", "--kind", "mock", "--listening", "46", "--structure", "46", "--reading", "46", "--date", "2026-11-01")
        run(self.d, "plan")
        p = run(self.d, "pace", "--log")
        self.assertEqual(p["status"], "behind")
        self.assertIsNotNone(p["required_per_week"])
        self.assertTrue(any(r["code"] == "focus_section" for r in p["recommendations"]))


    def test_bank_add_personalized_scripts(self):
        script = {"kind": "script", "part": "A", "level": 1, "topic": "football",
                  "lines": [{"speaker": "W", "text": "Did you see the match?"}, {"speaker": "M", "text": "I wouldn't miss it for the world."}],
                  "questions": [{"prompt": "What does the man mean?", "options": ["a", "b", "c", "d"], "answer": 1, "skill": "idiom"}]}
        f = os.path.join(self.d, "new.json")
        with open(f, "w", encoding="utf-8") as fh:
            json.dump([script, {"kind": "script", "part": "A", "lines": []}], fh)
        r = run(self.d, "bank", "add", "--file", f)
        self.assertEqual(len(r["added"]), 1)
        self.assertEqual(len(r["problems"]), 1)
        self.assertIn(os.sep + "guiones" + os.sep, r["file"])
        sid = r["added"][0]
        self.assertTrue(sid.startswith("my-"))
        again = run(self.d, "bank", "add", "--file", f)
        self.assertNotEqual(again["added"][0], sid)
        self.assertTrue(run(self.d, "bank", "validate")["ok"])
        p = run(self.d, "player", "--scripts", "ls-a001," + sid)
        self.assertTrue(p["ok"])
        self.assertEqual(p["live_scripts"], 1)
        k = run(self.d, "key", "--ids", sid + "-q1")
        self.assertEqual(k["keys"][sid + "-q1"]["answer"], 1)
        m = run(self.d, "mock", "build", "--seed", "1")
        self.assertNotIn(sid, m["mock"]["listening_scripts"])
        self.assertNotIn(again["added"][0], m["mock"]["listening_scripts"])

    def test_listening_pick_prefers_level_and_topic(self):
        r = run(self.d, "bank", "pick", "--section", "listening", "--part", "A", "--n", "3", "--level", "3", "--seed", "2")
        self.assertEqual(r["count"], 3)
        r = run(self.d, "bank", "pick", "--section", "listening", "--part", "C", "--n", "1", "--topic", "biology", "--seed", "2")
        self.assertEqual(r["count"], 1)

    def test_shipped_audio_exists_for_every_script(self):
        bank = os.path.join(ROOT, "data", "bank")
        audio = os.path.join(ROOT, "data", "audio", "american")
        missing = []
        for name in sorted(os.listdir(bank)):
            if name.startswith("listening") and name.endswith(".json"):
                with open(os.path.join(bank, name), encoding="utf-8") as fh:
                    for s in json.load(fh):
                        if not any(os.path.exists(os.path.join(audio, s["id"] + ext)) for ext in (".m4a", ".mp3", ".wav")):
                            missing.append(s["id"])
        self.assertEqual(missing, [])

    def test_profile_and_teaching_style(self):
        r = run(self.d, "profile", "set", "--set", "age=16", "school_level=high_school", "english_comfort=2",
                "learning_styles=examples,visual", "interests=fútbol,música")
        t = r["teaching"]
        self.assertEqual(t["tone"], "teen")
        self.assertTrue(t["minor"])
        self.assertFalse(t["publish_allowed"])
        self.assertEqual(t["native_share_pct"], 50)
        self.assertEqual(t["max_block_minutes"], 20)
        self.assertFalse(run(self.d, "profile", "set", "--set", "age=3")["ok"])
        self.assertFalse(run(self.d, "profile", "set", "--set", "school_level=kinder")["ok"])
        hist = open(os.path.join(self.d, "historial.jsonl"), encoding="utf-8").read()
        self.assertNotIn('"age"', hist.replace('"fields": ["age"', ""))
        run(self.d, "story", "save", "--text", "x")
        self.assertEqual(run(self.d, "story", "link", "--url", "https://tiktok.com/@a/video/1")["error"], "publish_not_allowed")
        run(self.d, "profile", "set", "--set", "guardian_ok_publish=true")
        self.assertTrue(run(self.d, "story", "link", "--url", "https://tiktok.com/@a/video/1")["ok"])

    def test_adapt_rules(self):
        run(self.d, "measure", "--kind", "diagnostic", "--listening", "56", "--structure", "56", "--reading", "56")
        lvl0 = run(self.d, "adapt", "show")["teaching"]["levels"]["structure"]
        self.assertEqual(lvl0, 2)
        r1 = run(self.d, "adapt", "signal", "--kind", "not_understood", "--topic", "inversion", "--section", "structure")
        self.assertEqual(r1["actions"], [])
        r2 = run(self.d, "adapt", "signal", "--kind", "not_understood", "--topic", "inversion", "--section", "structure")
        dos = [x["do"] for x in r2["actions"]]
        self.assertIn("lower_difficulty", dos)
        self.assertIn("mini_lesson", dos)
        self.assertEqual(r2["teaching"]["levels"]["structure"], 1)
        self.assertEqual(r2["teaching"]["native_share_by_topic"]["inversion"], 15)
        s = run(self.d, "adapt", "signal", "--kind", "simpler")
        self.assertTrue(s["teaching"]["simpler_mode"])
        self.assertEqual(s["teaching"]["explanation_length"], "short")
        for _ in range(3):
            r = run(self.d, "adapt", "signal", "--kind", "understood", "--topic", "inversion", "--section", "structure")
        self.assertEqual(r["teaching"]["levels"]["structure"], 2)
        self.assertFalse(run(self.d, "adapt", "signal", "--kind", "bored")["ok"])
        for i in range(12):
            run(self.d, "answer", "--section", "reading", "--correct", "true", "--item", f"r{i}")
        rv = run(self.d, "adapt", "review")
        self.assertTrue(any(a["do"] == "raise_difficulty" and a["section"] == "reading" for a in rv["actions"]))
        st = run(self.d, "status")
        self.assertIn("teaching", st)
        self.assertTrue(all("chunks" in b for b in st["today_plan"]))


if __name__ == "__main__":
    unittest.main()
