"""Runs Aangan on your laptop and talks to Sarvam, keeping your API key private."""
import json
import os
import re
import time
from datetime import date
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote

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


SCRIPTS = (
    ("\u0900-\u097f", "hi-IN"), ("\u0980-\u09ff", "bn-IN"), ("\u0a00-\u0a7f", "pa-IN"),
    ("\u0a80-\u0aff", "gu-IN"), ("\u0b00-\u0b7f", "od-IN"), ("\u0b80-\u0bff", "ta-IN"),
    ("\u0c00-\u0c7f", "te-IN"), ("\u0c80-\u0cff", "kn-IN"), ("\u0d00-\u0d7f", "ml-IN"),
    ("\u0600-\u06ff", "ur-IN"), ("\u1c50-\u1c7f", "sat-IN"), ("\uabc0-\uabff", "mni-IN"),
)


def language_of(text):
    """A rough guess from the script, for text read from a photo."""
    counts = [(len(re.findall(f"[{span}]", text)), code) for span, code in SCRIPTS]
    best, code = max(counts)
    return code if best > 10 else "en-IN"


def read_document(image, mime, language=None):
    """Sarvam Document AI reads the words in a photo of a letter, card or recipe."""
    base = "https://api.sarvam.ai/doc-ai/v1/job"
    headers = {"api-subscription-key": KEY}
    form = {"output_format": "md", "content_type": "mixed"}
    if language in LANGUAGES:
        form["language"] = language
    r = requests.post(f"{base}/parse", headers=headers, data=form,
                      files={"file": ("letter.png" if "png" in mime else "letter.jpg", image, mime)}, timeout=60)
    r.raise_for_status()
    job = r.json()["job_id"]
    for _ in range(60):
        time.sleep(2)
        r = requests.get(f"{base}/{job}/status", headers=headers, timeout=30)
        r.raise_for_status()
        status = r.json()["status"]
        if status in ("completed", "partially_completed", "failed", "rejected"):
            break
    if status not in ("completed", "partially_completed"):
        print("Document AI job ended as:", r.json())
        raise ValueError(f"Document AI job {status}")
    r = requests.get(f"{base}/{job}/results", headers=headers, timeout=60)
    r.raise_for_status()
    blocks = [
        block
        for document in r.json()["documents"]
        for page in document.get("pages") or []
        for block in sorted(page.get("blocks") or [], key=lambda b: b.get("reading_order") or 0)
    ]
    text = "\n".join(re.sub(r"<[^>]+>", " ", b.get("text") or "").strip() for b in blocks)
    return text.strip()[:3000]


def valid_date(value):
    try:
        return date.fromisoformat(value).isoformat()
    except (TypeError, ValueError):
        return None


def about(name, relation, gender):
    """Tells the model who the note is about, so it never guesses his or her."""
    who = f"The note is about {name[:30] or 'a relative'}, the user's {relation[:20] or 'family member'}. "
    if gender in ("f", "m"):
        word, pronoun = ("a woman", "she/her") if gender == "f" else ("a man", "he/him")
        return who + f"They are {word}: use {pronoun} and matching verb forms in every language. "
    return who + "Their gender is unknown: use their name and never a gendered pronoun. "


def key_points(text, today, language, who=""):
    """Sarvam 105B picks what to remember, and when to ask about it."""
    day = date.fromisoformat(today)
    prompt = (
        f"Today is {day:%A}, {today}. The note below is about a family member. "
        f"{who}"
        "Reply with JSON only: "
        '{"opener": "...", "points": [{"text": "...", "ask_on": "YYYY-MM-DD or null"}]}. '
        "opener is one short warm sentence to begin the next call. "
        "List every separate thing worth remembering or asking about, up to 6 points, "
        "most important first, each under 10 words. Leave out small talk and repeats. "
        f"The note is in {LANGUAGES.get(language, 'its own language')}. "
        "Write opener and text in the SAME language and script as the note. Never translate. "
        "ask_on is the date of an event mentioned in the note, as YYYY-MM-DD, otherwise null. "
        "Work it out from today: a day number such as 'the 29th' means the next 29th. "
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
                "max_tokens": 1500,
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
            return str(found.get("opener") or ""), points[:6]
    except (requests.RequestException, KeyError, TypeError, ValueError, AttributeError) as error:
        print("Key points failed, saving the words instead:", error)
    return "", [{"text": " ".join(text.split())[:90], "due": None}]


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
        routes = ("/api/recap", "/api/name", "/api/speak", "/api/letter")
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
            letter = self.path == "/api/letter"
            if letter:
                text = read_document(body, mime, chosen)
                detected = language_of(text)
                language = detected if detected != "en-IN" or chosen not in LANGUAGES else "en-IN"
            else:
                text, detected = speech_to_text(body, mime, language=chosen)
                language = chosen if chosen in LANGUAGES else detected or "en-IN"
            if not text:
                return self.reply(400, {"error": "I couldn't find any words."})
            today = valid_date(self.headers.get("X-Date")) or date.today().isoformat()
            who = about(
                unquote(self.headers.get("X-Name", "")),
                unquote(self.headers.get("X-Relation", "")),
                self.headers.get("X-Gender"),
            )
            if letter:
                who += "The note is text read from a photo of a letter, card or recipe connected to them. "
            opener, points = key_points(text, today, language, who)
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
