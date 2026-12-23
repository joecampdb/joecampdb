"""Publish a validated atlas build to the profile's atlas-assets branch."""

import argparse
import calendar
from datetime import date, datetime, timezone
from io import BytesIO
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from PIL import Image


REMOTE = "https://github.com/joecampdb/joecampdb.git"
REF = "refs/heads/atlas-assets"
DESKTOP = "contribution-atlas.png"
MOBILE = "contribution-atlas-mobile.png"
CALENDAR = "calendar.json"


def validate(files):
    snapshot = json.loads(files[CALENDAR])
    end = date.fromisoformat(snapshot["asOf"])
    if end.isoformat() != snapshot["asOf"] or end > datetime.now(timezone.utc).date():
        raise ValueError("Invalid asOf date in calendar.json")
    rows = snapshot["counts"]
    if not isinstance(rows, list) or len(rows) != 12:
        raise ValueError("Expected twelve monthly count arrays")
    for month, row in enumerate(rows, 1):
        days = calendar.monthrange(end.year, month)[1] if month < end.month else 0
        if month == end.month:
            days = end.day
        if not isinstance(row, list) or len(row) != days or any(type(n) is not int or n < 0 for n in row):
            raise ValueError(f"Invalid counts for month {month}")

    for name, expected_size in [(DESKTOP, (1200, 650)), (MOBILE, (520, 870))]:
        with Image.open(BytesIO(files[name])) as image:
            if image.format != "PNG" or image.size != expected_size:
                raise ValueError(f"Unexpected format or dimensions in {name}")
            image.verify()
        with Image.open(BytesIO(files[name])) as image:
            pixels = image.convert("RGB")
        if pixels.getpixel((0, 0)) != (13, 17, 23):
            raise ValueError(f"{name} must use GitHub's dark canvas")
        # Logical centers of the two annotated calendar orientations.
        for month, row in enumerate(rows):
            for day in range(31):
                if name == MOBILE:
                    x, y = 52 + (month + .5) * 444 / 12, 123 + (day + .5) * 620 / 31
                else:
                    x, y = 100 + (day + .5) * 1054 / 31, 122 + (month + .5) * 384 / 12
                red, green, blue = pixels.getpixel((int(x), int(y)))
                if day >= len(row):
                    # Antialiasing blends the dark canvas and graphite hatch.
                    if not (blue <= 85 and 0 < blue - green <= 14 and 0 < green - red <= 12):
                        raise ValueError(f"{name} contains activity outside the declared dates")
                    continue
                count = row[day]
                if (count > 0 and green <= blue) or (count == 0 and blue <= green):
                    raise ValueError(f"{name} disagrees with {end.year}-{month + 1:02}-{day + 1:02}")
    return end


def publish(build, remote=REMOTE):
    files = {name: (build / name).read_bytes() for name in (DESKTOP, MOBILE, CALENDAR)}
    end = validate(files)
    with TemporaryDirectory(prefix="contribution-atlas-") as temp:
        def git(*args, check=True):
            return subprocess.run(["git", *args], cwd=temp, check=check, capture_output=True,
                                  text=True, encoding="utf-8", errors="replace")

        git("init", "--quiet", "--initial-branch=atlas-assets")
        git("remote", "add", "origin", remote)
        search = git("ls-remote", "--exit-code", "--heads", "origin", REF, check=False)
        if search.returncode not in (0, 2):
            search.check_returncode()
        parent = []
        if search.returncode == 0:
            git("fetch", "--quiet", "--depth=1", "origin", REF)
            previous = git("rev-parse", "FETCH_HEAD").stdout.strip()
            parent = ["-p", previous]
            if git("ls-tree", "--name-only", previous, "--", CALENDAR).stdout.strip():
                stored = json.loads(git("show", f"{previous}:{CALENDAR}").stdout)
                if date.fromisoformat(stored["asOf"]) > end:
                    return "Skipped an older atlas."
            # Seed only the index, preserving other paths without checking them out.
            git("read-tree", previous)

        for name, data in files.items():
            (Path(temp) / name).write_bytes(data)
            blob = git("hash-object", "-w", "--no-filters", "--", name).stdout.strip()
            git("update-index", "--add", "--cacheinfo", f"100644,{blob},{name}")
        tree = git("write-tree").stdout.strip()
        if parent and tree == git("rev-parse", "FETCH_HEAD^{tree}").stdout.strip():
            return "Already current."
        commit = git("-c", "user.name=Contribution atlas", "-c", "user.email=atlas@localhost.invalid",
                     "commit-tree", tree, *parent, "-m", f"Refresh contribution atlas through {end}").stdout.strip()
        # A competing writer causes a normal non-fast-forward rejection; its work is preserved.
        git("push", "origin", f"{commit}:{REF}")
        return f"Published {end} at {commit}."


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("build", type=Path, help="Directory produced by activity_atlas.py")
    try:
        print(publish(parser.parse_args().build))
    except subprocess.CalledProcessError as exc:
        raise SystemExit(exc.stderr.strip() or f"Git failed with exit code {exc.returncode}.") from exc
