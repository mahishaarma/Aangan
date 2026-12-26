"""Runs Aangan on your laptop and talks to Sarvam, keeping your API key private."""
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import requests

HERE = Path(__file__).parent
PORT = 8000


def load_key():
    env = HERE / ".env"
    if env.exists():
        for line in env.read_text(encoding="utf-8-sig").splitlines():
            name, _, value = line.partition("=")
            if name.strip() == "SARVAM_API_KEY":
                return value.strip().strip('"').strip("'")
    return os.environ.get("SARVAM_API_KEY", "")


KEY = load_key()


def speech_to_text(audio, mime):
    """Saaras turns the recording into English text."""
    ext = "mp4" if "mp4" in mime else "ogg" if "ogg" in mime else "webm"
    r = requests.post(
        "https://api.sarvam.ai/speech-to-text",
        headers={"api-subscription-key": KEY},
        files={"file": (f"note.{ext}", audio, mime)},
        data={"model": "saaras:v4", "mode": "translate"},
        timeout=60,
    )
    r.raise_for_status()
    return r.json()["transcript"]


def key_points(text):
    """Sarvam 105B picks out what to remember for the next call."""
    try:
        r = requests.post(
            "https://api.sarvam.ai/v1/chat/completions",
            headers={"api-subscription-key": KEY},
            json={
                "model": "sarvam-105b",
                "reasoning_effort": None,
                "temperature": 0.2,
                "max_tokens": 200,
                "messages": [
                    {"role": "system", "content": "From this note about a family member, list at most 3 things to ask or remember on the next call. One per line, under 8 words each. No numbering. Use only facts in the note."},
                    {"role": "user", "content": text},
                ],
            },
            timeout=60,
        )
        r.raise_for_status()
        lines = r.json()["choices"][0]["message"]["content"].splitlines()
        points = [line.strip(" -*•\t") for line in lines if line.strip(" -*•\t")]
        if points:
            return points[:3]
    except (requests.RequestException, KeyError, TypeError, AttributeError) as error:
        print("Key points failed, saving the words instead:", error)
    return [text]


class Handler(BaseHTTPRequestHandler):
    def reply(self, status, body, kind="application/json"):
        data = body if isinstance(body, bytes) else json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def local(self):
        return self.headers.get("Host", "").split(":")[0] in ("localhost", "127.0.0.1")

    def do_GET(self):
        # Only the page is served, so .env can never be downloaded.
        if self.local() and self.path.split("?")[0] in ("/", "/index.html"):
            self.reply(200, (HERE / "index.html").read_bytes(), "text/html; charset=utf-8")
        else:
            self.reply(404, {"error": "Not found"})

    def do_POST(self):
        if not (self.local() and self.path == "/api/recap" and self.headers.get("X-Aangan")):
            return self.reply(404, {"error": "Not found"})
        if not KEY:
            return self.reply(500, {"error": "Add your key to the .env file, then restart."})
        size = int(self.headers.get("Content-Length", 0))
        if not 0 < size < 5_000_000:
            return self.reply(400, {"error": "The recording is empty or too big."})
        mime = self.headers.get("Content-Type", "audio/webm").split(";")[0]
        try:
            text = speech_to_text(self.rfile.read(size), mime).strip()
            if not text:
                return self.reply(400, {"error": "I didn't hear any words."})
            self.reply(200, {"transcript": text, "points": key_points(text)})
        except requests.HTTPError as error:
            print(error.response.text)
            self.reply(502, {"error": f"Sarvam said {error.response.status_code}. See the terminal."})
        except (requests.RequestException, KeyError) as error:
            print(error)
            self.reply(502, {"error": "Could not reach Sarvam."})


if __name__ == "__main__":
    print(f"Aangan is running: open http://localhost:{PORT}")
    ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
