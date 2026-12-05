#!/usr/bin/env python3
"""Write the entry image to the make.fun output directory.

The entry image is the newspaper front page summing up the world news
of Saturday 5 December 2026 (see render.py, which draws it with PIL).
This program first tries to draw it fresh with render.py; when that is
not possible in the sandbox (no PIL, no fonts), it falls back to copying
the pre-rendered entry.png shipped in this repository. Either way the
bytes written are deterministic: the renderer uses no network, no
randomness and no timestamps, so two runs in the same environment write
the same file.

Output: $MAKEFUN_OUTPUT_DIR/entry.png, or ./output/entry.png when the
variable is unset. Standard library only at the top level; the optional
render step imports only the repository's own render.py.

Usage: python3 main.py
"""
import hashlib
import os
import sys

MAX_BYTES = 1_048_576  # 1 MiB, the competition's file-size cap
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def fail(message):
    print("error: " + message, file=sys.stderr)
    sys.exit(1)


def output_destination():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "./output")
    try:
        os.makedirs(out_dir, exist_ok=True)
    except OSError as exc:
        fail("cannot create output directory %s: %s" % (out_dir, exc))
    return os.path.join(out_dir, "entry.png")


def read_bytes(path):
    with open(path, "rb") as handle:
        return handle.read()


def validate(image, where):
    if not image.startswith(PNG_SIGNATURE):
        fail("%s is not a PNG file (bad signature)" % where)
    if len(image) > MAX_BYTES:
        fail("%s is %d bytes, over the 1 MiB cap" % (where, len(image)))


def render_fresh(destination):
    """Draw the front page with the repository's own render.py.

    Returns True when a fresh image was written. Any failure (no PIL,
    no fonts, any rendering error) returns False so the caller falls
    back to the stored image instead of shipping nothing.
    """
    here = os.path.dirname(os.path.abspath(__file__))
    if here not in sys.path:
        sys.path.insert(0, here)
    try:
        import render  # noqa: PLC0415 - lazy import keeps this file stdlib-only
        image = render.render()
        image.save(destination, format="PNG")
    except Exception:  # noqa: BLE001 - any render failure means "fall back"
        return False
    return True


def copy_stored(destination):
    """Copy the pre-rendered entry.png shipped in this repository.

    Returns the (size, sha256) of the file written, so both output
    paths log the same digest.
    """
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    try:
        image = read_bytes(source)
    except OSError as exc:
        fail("cannot read %s: %s" % (source, exc))
    validate(image, source)
    try:
        with open(destination, "wb") as handle:
            handle.write(image)
    except OSError as exc:
        fail("cannot write %s: %s" % (destination, exc))
    return len(image), hashlib.sha256(image).hexdigest()


def main():
    destination = output_destination()
    if render_fresh(destination):
        image = read_bytes(destination)
        try:
            validate(image, destination)
        except SystemExit:
            # A fresh render that fails validation is never shipped:
            # fall back to the stored image instead.
            size, digest = copy_stored(destination)
            print("render failed validation; copied stored entry.png "
                  "(%d bytes, sha256 %s) to %s" % (size, digest, destination))
            return
        digest = hashlib.sha256(image).hexdigest()
        print("rendered entry.png (%d bytes, sha256 %s) to %s"
              % (len(image), digest, destination))
        return
    size, digest = copy_stored(destination)
    print("copied stored entry.png (%d bytes, sha256 %s) to %s"
          % (size, digest, destination))


if __name__ == "__main__":
    main()
