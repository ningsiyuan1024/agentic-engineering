"""Exercise the real staticjinja Site and Reloader without starting an OS watcher."""
import json
import logging
from pathlib import Path
import subprocess
import sys
import tempfile

BASE = "9a3a648de67c90e0c720c597b91e70fd7b00a04b"
MERGED = "35350d093cf16edb128320371f3fc3a4b9f7ac60"
HERE = Path(__file__).resolve().parent


def trial(mode, bad_first, single=False):
    from staticjinja import Site, Reloader
    from jinja2 import TemplateError

    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        src, dest = root / "in", root / "out"
        src.mkdir()
        dest.mkdir()
        partial = src / "_shared.html"
        partial.write_text("new")
        bad, good = ("a.html", "z.html") if bad_first else ("z.html", "a.html")
        (src / bad).write_text("{% for x in %}")
        (src / good).write_text("{% include '_shared.html' %}")
        out = dest / good
        out.write_text("old")
        site = Site.make_site(searchpath=src, outpath=dest)
        reloader = Reloader(site)
        changed = src / bad if single else partial
        sequence = list(map(str, site.get_dependents(changed.name)))
        assert sequence == ([bad] if single else ["a.html", "z.html"]), sequence
        try:
            reloader.event_handler("modified", changed)
        except TemplateError:
            if mode != "outer":
                return False, out.read_text()
        return True, out.read_text()


def run(mode):
    logging.disable(logging.CRITICAL)
    return {
        "single_returns": trial(mode, True, True)[0],
        "broken_first": trial(mode, True),
        "broken_last": trial(mode, False)
    }


def experiment(repo):
    results = {}
    for mode, sha in (("base", BASE), ("outer", BASE), ("merged", MERGED)):
        with tempfile.TemporaryDirectory() as tmp:
            # Extract only the pinned Python package, without touching the checkout.
            import tarfile
            import io
            raw = subprocess.check_output(["git", "-C", repo, "archive", sha, "src/staticjinja"])
            with tarfile.open(fileobj=io.BytesIO(raw)) as tree:
                tree.extractall(tmp, filter="data")
            results[mode] = json.loads(subprocess.check_output(
                [sys.executable, "-P", __file__, "--worker", mode, str(Path(tmp)/"src")]))
    return results


if __name__ == "__main__":
    if sys.argv[1] == "--worker":
        sys.path.insert(0, sys.argv[3])
        print(json.dumps(run(sys.argv[2])))
    else:
        report = experiment(sys.argv[1])
        print(json.dumps(report, indent=2))
        if report != json.loads((HERE/"expected.json").read_text()):
            sys.exit("Unexpected behavior. Inspect the observed matrix above.")
