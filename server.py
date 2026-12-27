"""Runs Aangan on your laptop and talks to Sarvam, keeping your API key private."""
import json
import os
from datetime import date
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


LANGUAGES = {
    "as-IN": "Assamese", "bn-IN": "Bengali", "brx-IN": "Bodo", "doi-IN": "Dogri", "en-IN": "English",
    "gu-IN": "Gujarati", "hi-IN": "Hindi", "kn-IN": "Kannada", "kok-IN": "Konkani", "ks-IN": "Kashmiri",
    "mai-IN": "Maithili", "ml-IN": "Malayalam", "mni-IN": "Manipuri", "mr-IN": "Marathi", "ne-IN": "Nepali",
    "od-IN": "Odia", "pa-IN": "Punjabi", "sa-IN": "Sanskrit", "sat-IN": "Santali", "sd-IN": "Sindhi",
    "ta-IN": "Tamil", "te-IN": "Telugu", "ur-IN": "Urdu",
}


def speech_to_text(audio, mime, mode="transcribe", language=None):
    """Saaras writes down the words in the language they were spoken."""
    ext = "mp4" if "mp4" in mime else "ogg" if "ogg" in mime else "webm"
    r = requests.post(
        "https://api.sarvam.ai/speech-to-text",
        headers={"api-subscription-key": KEY},
        files={"file": (f"note.{ext}", audio, mime)},
        data={"model": "saaras:v4", "mode": mode, "language_code": language if language in LANGUAGES else "unknown"},
        timeout=60,
    )
    r.raise_for_status()
    result = r.json()
    return result["transcript"].strip(), result.get("language_code")


def valid_date(value):
    try:
        return date.fromisoformat(value).isoformat()
    except (TypeError, ValueError):
        return None


def key_points(text, today, language):
    """Sarvam 105B picks what to remember, and when to ask about it."""
    day = date.fromisoformat(today)
    prompt = (
        f"Today is {day:%A}, {today}. The note below is about a family member. "
        "Reply with JSON only: "
        '{"opener": "...", "points": [{"text": "...", "ask_on": "YYYY-MM-DD or null"}]}. '
        "opener is one short warm sentence to begin the next call. "
        "Give at most 3 points, each under 10 words. "
        f"The note is in {LANGUAGES.get(language, 'its own language')}. "
        "Write opener and text in the SAME language and script as the note. Never translate. "
        "ask_on is the date of an event mentioned in the note, otherwise null. "
        "Use only facts in the note."
    )
    try:
        r = requests.post(
            "https://api.sarvam.ai/v1/chat/completions",
            headers={"api-subscription-key": KEY},
            json={
                "model": "sarvam-105b",
                "reasoning_effort": None,
                "temperature": 0.2,
                "max_tokens": 700,
                "messages": [
                    {"role": "system", "content": prompt},
                    {"role": "user", "content": text},
                ],
            },
            timeout=60,
        )
        r.raise_for_status()
        reply = r.json()["choices"][0]["message"]["content"]
        found = json.loads(reply[reply.index("{") : reply.rindex("}") + 1])
        points = [
            {"text": str(p["text"]), "due": valid_date(p.get("ask_on"))}
            for p in found["points"]
            if p.get("text")
        ]
        if points:
            return str(found.get("opener") or ""), points[:3]
    except (requests.RequestException, KeyError, TypeError, ValueError, AttributeError) as error:
        print("Key points failed, saving the words instead:", error)
    return "", [{"text": text, "due": None}]


VOICES = {"bn-IN", "en-IN", "gu-IN", "hi-IN", "kn-IN", "ml-IN", "mr-IN", "od-IN", "pa-IN", "ta-IN", "te-IN"}


def translate(text, source, target):
    """Sarvam Translate helps where Bulbul has no voice for a language yet."""
    r = requests.post(
        "https://api.sarvam.ai/translate",
        headers={"api-subscription-key": KEY},
        json={
            "input": text[:2000],
            "source_language_code": source,
            "target_language_code": target,
            "model": "sarvam-translate:v1",
        },
        timeout=60,
    )
    r.raise_for_status()
    return r.json()["translated_text"]


def text_to_speech(text, language):
    """Bulbul reads the notes aloud. Returns the audio and the language spoken."""
    if language not in VOICES:
        if language in LANGUAGES:
            text = translate(text, language, "hi-IN")
            language = "hi-IN"
        else:
            language = "en-IN"
    r = requests.post(
        "https://api.sarvam.ai/text-to-speech",
        headers={"api-subscription-key": KEY},
        json={
            "text": text[:1500],
            "target_language_code": language,
            "model": "bulbul:v3",
            "speaker": "priya",
        },
        timeout=60,
    )
    r.raise_for_status()
    return r.json()["audios"][0], language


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
        routes = ("/api/recap", "/api/name", "/api/speak")
        if not (self.local() and self.path in routes and self.headers.get("X-Aangan")):
            return self.reply(404, {"error": "Not found"})
        if not KEY:
            return self.reply(500, {"error": "Add your key to the .env file, then restart."})
        size = int(self.headers.get("Content-Length", 0))
        if not 0 < size < 5_000_000:
            return self.reply(400, {"error": "The recording is empty or too big."})
        body = self.rfile.read(size)
        mime = self.headers.get("Content-Type", "audio/webm").split(";")[0]
        try:
            if self.path == "/api/speak":
                wanted = json.loads(body)
                audio, spoken = text_to_speech(wanted["text"], wanted.get("language"))
                return self.reply(200, {"audio": audio, "spoken": spoken})
            if self.path == "/api/name":
                heard, _ = speech_to_text(body, mime, "translit")
                return self.reply(200, {"heard": heard})
            chosen = self.headers.get("X-Lang")
            text, detected = speech_to_text(body, mime, language=chosen)
            language = chosen if chosen in LANGUAGES else detected or "en-IN"
            if not text:
                return self.reply(400, {"error": "I didn't hear any words."})
            today = valid_date(self.headers.get("X-Date")) or date.today().isoformat()
            opener, points = key_points(text, today, language)
            self.reply(200, {"transcript": text, "language": language, "opener": opener, "points": points})
        except requests.HTTPError as error:
            print(error.response.text)
            self.reply(502, {"error": f"Sarvam said {error.response.status_code}. See the terminal."})
        except (requests.RequestException, KeyError, ValueError, IndexError) as error:
            print(error)
            self.reply(502, {"error": "Could not reach Sarvam."})


if __name__ == "__main__":
    print(f"Aangan is running: open http://localhost:{PORT}")
    ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
