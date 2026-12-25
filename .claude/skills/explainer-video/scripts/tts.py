#!/usr/bin/env python3
"""Runs the engine's core/audio/tts_align.py with the same options, trusting the CA in SSL_CERT_FILE (needed behind a proxy)."""
import os
import runpy
import sys

ca = os.environ.get("SSL_CERT_FILE")
if ca and os.path.isfile(ca):
    import certifi
    certifi.where = lambda: ca

cache = os.environ.get("XDG_CACHE_HOME") or os.path.expanduser("~/.cache")
root = os.environ.get("EXPLAINER_ROOT") or os.path.join(cache, "doorlessai", "explainer-video")
script = os.path.join(root, "core", "audio", "tts_align.py")
sys.path.insert(0, os.path.dirname(script))
sys.argv[0] = script
runpy.run_path(script, run_name="__main__")
