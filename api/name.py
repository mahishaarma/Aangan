"""Vercel Serverless Function: POST /api/name (Saaras voice name transliteration)."""
from http.server import BaseHTTPRequestHandler

try:
    from ._sarvam import handle_api_post
except ImportError:
    import os
    import sys

    sys.path.insert(0, os.path.dirname(__file__))
    from _sarvam import handle_api_post


class handler(BaseHTTPRequestHandler):
    def do_POST(self):
        handle_api_post(self, "/api/name")
