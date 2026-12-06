"""The World in One Day - Sunday 6 December 2026.

Entry point for the make.fun news-image competition (news-image-20261206).
This program is deliberately tiny and stdlib-only: the image grader runs
on a stock python:3.13-slim image with no Pillow and no system fonts, so
this file imports nothing beyond the standard library. Its only job is to
copy the pre-rendered front page, entry.png, from the repository into the
output directory the grader provides.

The picture itself was drawn ahead of time by render.py (a local build
tool that lives in this same repository). That renderer is not used here;
the graded program is just this copy step, which is the simplest entry
the competition rules bless: a repository holding the image and a small
program that copies it to the output folder.
"""

import hashlib
import os
import shutil
import sys

IMAGE_NAME = "entry.png"


def _sha256(path):
    """Hex digest of a file, read in blocks."""
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _repo_dir():
    """Folder holding this file, or the bot directory when the harness sets it."""
    bot_dir = os.environ.get("MAKEFUN_BOT_DIR")
    if bot_dir:
        return bot_dir
    return os.path.dirname(os.path.abspath(__file__))


def _output_dir():
    """Grader output folder, falling back to this file's folder for local runs."""
    out = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if out:
        return out
    return os.path.dirname(os.path.abspath(__file__))


def main():
    source = os.path.join(_repo_dir(), IMAGE_NAME)
    target_dir = _output_dir()
    target = os.path.join(target_dir, IMAGE_NAME)
    if not os.path.isfile(source):
        sys.stderr.write("entry image not found: %s\n" % source)
        return 1
    os.makedirs(target_dir, exist_ok=True)
    if os.path.abspath(source) != os.path.abspath(target):
        shutil.copyfile(source, target)
    if _sha256(source) != _sha256(target):
        sys.stderr.write("copied entry image does not match the source\n")
        return 1
    sys.stdout.write("wrote %s (%d bytes)\n"
                     % (target, os.path.getsize(target)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
