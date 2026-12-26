"""Build all mechanical web previews, or just refresh their offline hub."""
import argparse
import os
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
MODES = ("PREVIEW", "HX08_OEM", "HX08_FIT")


def refresh_portal(root=ROOT):
    out = root / "build"
    out.mkdir(exist_ok=True)
    template = (root / "viewer" / "portal.tpl").read_text(encoding="utf-8")
    missing = set()

    def render_link(match):
        href, label = match.groups()
        # The exploded view shares the installation review's HTML file.
        target = href.partition("#")[0]
        page = out / target
        if page.is_file() and page.stat().st_size:
            return match.group()
        missing.add(target)
        hint = "缺少快照，请从 Git 恢复" if target.startswith("../") else "未生成，请运行全部预览"
        return f'<span class="missing">{label}（{hint}）</span>'

    html = re.sub(r'<a class="open" href="([^"]+)">([^<]+)</a>', render_link, template)
    (out / "index.html").write_text(html, encoding="utf-8")
    return missing


def build_all():
    env = os.environ.copy()
    for key in (*MODES, "HX08_STEP"):
        env.pop(key, None)
    env["HX08_MESH_ONLY"] = "1"
    # Also find Node installed in the virtual environment without activation.
    env["PATH"] = os.pathsep.join((str(Path(sys.executable).parent), env.get("PATH", "")))
    for mode in MODES:
        print(f"Building {mode} ...", flush=True)
        subprocess.run([sys.executable, str(ROOT / "src" / "build.py")],
                       cwd=ROOT.parent, env={**env, mode: "1"}, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Refresh links without rebuilding models")
    args = parser.parse_args()
    try:
        if not args.check:
            build_all()
    finally:
        missing = refresh_portal()
        for target in sorted(missing):
            print(f"Missing or empty: {target}", file=sys.stderr)
    print(ROOT / "build" / "index.html")
    return int(bool(missing))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
