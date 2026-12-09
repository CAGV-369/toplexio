"""Maintainer tool: pregenerate listening audio for every script in data/bank with Kokoro.

Run once on a machine that has Kokoro installed (see build_audio.sh). The WAV files go to
data/audio/<accent>/<script id>.wav and ship with the plugin, so students need no TTS install.

    python3 tools/build_audio.py [--accent american|british] [--only id1,id2] [--force]
"""
import argparse, glob, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "engine"))
import toplexio as tx  # noqa: E402


def compress(wav, m4a):
    import shutil, subprocess
    if shutil.which("afconvert"):
        cmd = ["afconvert", "-f", "m4af", "-d", "aac", "-b", "64000", wav, m4a]
    elif shutil.which("ffmpeg"):
        cmd = ["ffmpeg", "-loglevel", "error", "-y", "-i", wav, "-c:a", "aac", "-b:a", "64k", m4a]
    else:
        sys.exit("Needs afconvert (macOS) or ffmpeg to make m4a; or use --format wav")
    subprocess.run(cmd, check=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--accent", default="american", choices=["american", "british"])
    ap.add_argument("--only")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--format", default="m4a", choices=["m4a", "wav"], help="m4a (AAC, ~10x smaller; uses macOS afconvert or ffmpeg) or wav")
    a = ap.parse_args()
    only = set(a.only.split(",")) if a.only else None
    scripts = []
    for path in sorted(glob.glob(os.path.join(ROOT, "data", "bank", "*.json"))):
        for e in json.load(open(path, encoding="utf-8")):
            if e.get("kind") == "script" and (not only or e["id"] in only):
                scripts.append(e)
    done = 0
    for s in scripts:
        base = os.path.join(ROOT, "data", "audio", a.accent, s["id"])
        final = base + "." + a.format
        if not a.force and any(os.path.exists(base + ext) for ext in (".m4a", ".mp3")):
            continue  # already has compressed audio (any supported format)
        if os.path.exists(final) and not a.force:
            continue
        wav = base + ".wav"
        if not (os.path.exists(wav) and a.format != "wav" and not a.force):
            secs = tx.render_script_audio(s, a.accent, 1.0, True, wav)
        else:
            secs = "reused"
        if a.format == "m4a":
            compress(wav, final)
            os.remove(wav)
        done += 1
        print(f"{s['id']}: {secs}s", flush=True)
    print(json.dumps({"ok": True, "generated": done, "scripts": len(scripts), "dir": os.path.join(ROOT, "data", "audio", a.accent)}))


if __name__ == "__main__":
    main()
