#!/usr/bin/env python3
"""Navi demo: a fake home (made-up sessions, workspaces, repos) + a server on its own port and tmux socket,
for screenshots without real data.   python3 tools/demo.py [outdir]   (Ctrl-C stops it)"""
import json, os, subprocess, sys, time, uuid
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
D = Path(sys.argv[1] if len(sys.argv) > 1 else "/tmp/navi-demo").resolve()
HOME = D / "home"
PORT, SOCK = "7390", "navidemo"
now = time.time()

WS = {"payments": ("Payments", "Checkout, billing and invoicing services."),
      "search": ("Search", "Indexing, ranking and the search API."),
      "mobile": ("Mobile", "iOS/Android apps and their backend-for-frontend."),
      "platform": ("Platform", "Shared infra, CI, observability and cross-team work.")}
REPOS = ["checkout-api", "billing-worker", "search-indexer", "mobile-bff", "web-app", "infra"]
SESSIONS = [  # (title, cwd relative to home, minutes ago, branch)
    ("Fix flaky checkout retry test", "code/checkout-api", 2, "fix/retry-flake"),
    ("Add idempotency keys to refunds", "workspaces/payments", 9, None),
    ("Ranking experiment: BM25 vs hybrid", "workspaces/search", 14, None),
    ("Upgrade React Native to 0.76", "code/mobile-bff", 31, "chore/rn-076"),
    ("Investigate p95 latency spike on /search", "code/search-indexer", 48, "main"),
    ("Dark mode for settings screen", "workspaces/mobile", 75, None),
    ("Terraform: move queues to new VPC", "code/infra", 130, "infra/vpc-move"),
    ("Invoice PDF renders wrong currency", "code/billing-worker", 200, "fix/currency"),
    ("Onboarding: explain the release process", "workspaces/platform", 320, None),
    ("Web app: lazy-load the dashboard charts", "code/web-app", 1500, "perf/lazy-charts"),
    ("Weekly dependency bumps", "code/web-app", 3000, "deps/weekly"),
    ("Spike: event sourcing for orders", "workspaces/payments", 4500, None),
    ("Search synonyms admin page", "code/search-indexer", 6000, "feat/synonyms"),
    ("Clean up old feature flags", "code/checkout-api", 9000, "chore/flags"),
]


def build():
    (HOME / ".claude/projects").mkdir(parents=True, exist_ok=True)
    meta = HOME / "engineering-brain/_meta"; meta.mkdir(parents=True, exist_ok=True)
    meta.joinpath("domains.json").write_text(json.dumps({"domains": {k: {"title": t, "desktop_name": t, "specialty": sp,
                                                                         "repos": ["~/code"]} for k, (t, sp) in WS.items()}}))
    for k in WS:
        (HOME / "workspaces" / k).mkdir(parents=True, exist_ok=True)
    for r in REPOS:
        p = HOME / "code" / r
        if not (p / ".git").exists():
            p.mkdir(parents=True, exist_ok=True)
            subprocess.run(["git", "init", "-q", str(p)])
    sids = {}
    for title, rel, mins, branch in SESSIONS:
        sid = str(uuid.uuid5(uuid.NAMESPACE_URL, title))
        sids[title] = sid
        cwd = str(HOME / rel)
        proj = HOME / ".claude/projects" / cwd.replace("/", "-")
        proj.mkdir(parents=True, exist_ok=True)
        f = proj / f"{sid}.jsonl"
        lines = [{"type": "user", "cwd": cwd, "gitBranch": branch, "message": {"role": "user", "content": title}},
                 {"type": "assistant", "message": {"role": "assistant", "content": [{"type": "text", "text": "On it."}]}},
                 {"type": "ai-title", "aiTitle": title}]
        f.write_text("\n".join(json.dumps(x) for x in lines) + "\n")
        os.utime(f, (now - mins * 60, now - mins * 60))
    return sids


SCREEN = r"""sleep 0.6; clear
printf '\e[38;5;141m✻\e[0m \e[1m%s\e[0m\n\n' "$T"
printf '\e[1m>\e[0m %s\n\n' "$P"
printf '  \e[38;5;114m●\e[0m Read \e[2m%s\e[0m\n  \e[38;5;114m●\e[0m Search \e[2m"retry" in src/ (12 matches)\e[0m\n  \e[38;5;114m●\e[0m Edit \e[2m%s\e[0m\n' "$F1" "$F2"
printf '\e[38;5;114m    +\e[0m await withRetry(() => charge(o))\n\e[38;5;203m    -\e[0m await charge(o)\n\n'
printf '  \e[38;5;114m●\e[0m Bash \e[2mnpm test\e[0m\n    \e[38;5;114m✓ 48 passed\e[0m \e[2m(3.1s)\e[0m\n\n'
printf '%b\n' "$S"
exec sleep infinity"""


def term(name, sid, cwd, title, prompt, f1, f2, status):
    tm = ["tmux", "-L", SOCK, "-f", str(HERE / "tmux.conf")]
    env = {"T": title, "P": prompt, "F1": f1, "F2": f2, "S": status}
    envs = [a for k, v in env.items() for a in ("-e", f"{k}={v}")]
    subprocess.run([*tm, "new-session", "-d", "-s", name, "-x", "120", "-y", "36", "-c", cwd, *envs, "bash", "--norc", "-c", SCREEN])
    for k, v in (("@sid", sid), ("@cwd", cwd), ("@title", title)):
        subprocess.run([*tm, "set", "-t", name, k, v])


def main():
    sids = build()
    tabs = [("Fix flaky checkout retry test", "code/checkout-api", "the retry test fails ~1 in 20 runs, find out why",
             "src/payments/retry.ts", "src/payments/charge.ts", "\e[38;5;221m✻ Thinking…\e[0m \e[2m(esc to interrupt)\e[0m"),
            ("Add idempotency keys to refunds", "workspaces/payments", "add idempotency keys to the refunds endpoint",
             "docs/refunds.md", "src/refunds/handler.ts", "\e[38;5;114m✔ Done.\e[0m Refunds now dedupe on Idempotency-Key."),
            ("Ranking experiment: BM25 vs hybrid", "workspaces/search", "compare BM25 and hybrid ranking on last week's queries",
             "eval/queries.jsonl", "eval/report.md", "\e[38;5;221m✻ Running eval…\e[0m \e[2m(2m 10s)\e[0m"),
            ("Upgrade React Native to 0.76", "code/mobile-bff", "upgrade react native to 0.76 and fix the breaking changes",
             "package.json", "ios/Podfile", "\e[38;5;141m? Run pod install now?\e[0m  \e[1m❯ Yes\e[0m / No")]
    subprocess.run(["tmux", "-L", SOCK, "kill-server"], capture_output=True)
    for i, (t, rel, p, f1, f2, st) in enumerate(tabs):
        term(sids[t], sids[t], str(HOME / rel), t, p, f1, f2, st)
    env = {**os.environ, "HOME": str(HOME), "NAVI_PORT": PORT, "NAVI_SOCKET": SOCK, "NAVI_IDLE_MIN": "0", "SHELL": "/bin/bash"}
    print(f"Navi demo on http://127.0.0.1:{PORT}/  (fake home: {HOME})", flush=True)
    try:
        subprocess.run([sys.executable, str(HERE / "navi"), "--serve"], env=env)
    finally:
        subprocess.run(["tmux", "-L", SOCK, "kill-server"], capture_output=True)


if __name__ == "__main__":
    main()
