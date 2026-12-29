"""Shared Sarvam AI integration and HTTP handler helpers for Aangan.

Works both on Vercel Python Serverless Functions (api/*.py) and locally via server.py.
Keeps SARVAM_API_KEY strictly on the server.
"""
import json
import os
import re
from datetime import date
from pathlib import Path
from urllib.parse import unquote

import requests

ROOT = Path(__file__).resolve().parent.parent
JOB_ID_RE = re.compile(r"^[A-Za-z0-9._-]{1,128}$")
MAX_BODY_BYTES = 4_500_000


def load_key():
    """Read SARVAM_API_KEY from environment first, then fall back to local .env."""
    env_key = os.environ.get("SARVAM_API_KEY", "").strip().strip('"').strip("'")
    if env_key:
        return env_key
    env = ROOT / ".env"
    if env.exists():
        for line in env.read_text(encoding="utf-8-sig").splitlines():
            name, _, value = line.partition("=")
            if name.strip() == "SARVAM_API_KEY":
                return value.strip().strip('"').strip("'")
    return ""


LANGUAGES = {
    "as-IN": "Assamese", "bn-IN": "Bengali", "brx-IN": "Bodo", "doi-IN": "Dogri", "en-IN": "English",
    "gu-IN": "Gujarati", "hi-IN": "Hindi", "kn-IN": "Kannada", "kok-IN": "Konkani", "ks-IN": "Kashmiri",
    "mai-IN": "Maithili", "ml-IN": "Malayalam", "mni-IN": "Manipuri", "mr-IN": "Marathi", "ne-IN": "Nepali",
    "od-IN": "Odia", "pa-IN": "Punjabi", "sa-IN": "Sanskrit", "sat-IN": "Santali", "sd-IN": "Sindhi",
    "ta-IN": "Tamil", "te-IN": "Telugu", "ur-IN": "Urdu",
}

VOICES = {"bn-IN", "en-IN", "gu-IN", "hi-IN", "kn-IN", "ml-IN", "mr-IN", "od-IN", "pa-IN", "ta-IN", "te-IN"}

SCRIPTS = (
    ("\u0900-\u097f", "hi-IN"), ("\u0980-\u09ff", "bn-IN"), ("\u0a00-\u0a7f", "pa-IN"),
    ("\u0a80-\u0aff", "gu-IN"), ("\u0b00-\u0b7f", "od-IN"), ("\u0b80-\u0bff", "ta-IN"),
    ("\u0c00-\u0c7f", "te-IN"), ("\u0c80-\u0cff", "kn-IN"), ("\u0d00-\u0d7f", "ml-IN"),
    ("\u0600-\u06ff", "ur-IN"), ("\u1c50-\u1c7f", "sat-IN"), ("\uabc0-\uabff", "mni-IN"),
)

DOC_AI_BASE = "https://api.sarvam.ai/doc-ai/v1/job"


def _audio_ext(mime):
    m = (mime or "").lower()
    if "mp4" in m or "m4a" in m or "aac" in m:
        return "mp4"
    if "ogg" in m:
        return "ogg"
    if "wav" in m:
        return "wav"
    if "mpeg" in m or "mp3" in m:
        return "mp3"
    return "webm"


def speech_to_text(key, audio, mime, mode="transcribe", language=None):
    """Saaras writes down the words in the language they were spoken."""
    clean_mime = (mime or "audio/webm").split(";")[0].strip() or "audio/webm"
    ext = _audio_ext(clean_mime)
    r = requests.post(
        "https://api.sarvam.ai/speech-to-text",
        headers={"api-subscription-key": key},
        files={"file": (f"note.{ext}", audio, clean_mime)},
        data={
            "model": "saaras:v4",
            "mode": mode,
            "language_code": language if language in LANGUAGES else "unknown",
        },
        timeout=45,
    )
    r.raise_for_status()
    result = r.json()
    return result["transcript"].strip(), result.get("language_code")


def language_of(text):
    """A rough guess from the script, for text read from a photo."""
    counts = [(len(re.findall(f"[{span}]", text)), code) for span, code in SCRIPTS]
    best, code = max(counts)
    return code if best > 10 else "en-IN"


def start_document_job(key, image, mime, language=None):
    """Start a Sarvam Document AI parse job and return its job_id quickly."""
    clean_mime = (mime or "image/jpeg").split(";")[0].strip() or "image/jpeg"
    headers = {"api-subscription-key": key}
    form = {"output_format": "md", "content_type": "mixed"}
    if language in LANGUAGES:
        form["language"] = language
    filename = "letter.png" if "png" in clean_mime else "letter.jpg"
    r = requests.post(
        f"{DOC_AI_BASE}/parse",
        headers=headers,
        data=form,
        files={"file": (filename, image, clean_mime)},
        timeout=30,
    )
    r.raise_for_status()
    return r.json()["job_id"]


def check_document_job(key, job_id):
    """Check a Sarvam Document AI job once. Returns (status, text_or_none)."""
    if not isinstance(job_id, str) or not JOB_ID_RE.fullmatch(job_id):
        raise ValueError("Invalid Document AI job ID.")
    headers = {"api-subscription-key": key}
    r = requests.get(f"{DOC_AI_BASE}/{job_id}/status", headers=headers, timeout=20)
    r.raise_for_status()
    data = r.json()
    status = data.get("status", "")
    if status in ("failed", "rejected"):
        print("Document AI job ended as:", data)
        raise ValueError(f"Document AI job {status}")
    if status not in ("completed", "partially_completed"):
        return "processing", None
    r = requests.get(f"{DOC_AI_BASE}/{job_id}/results", headers=headers, timeout=30)
    r.raise_for_status()
    blocks = [
        block
        for document in r.json()["documents"]
        for page in document.get("pages") or []
        for block in sorted(page.get("blocks") or [], key=lambda b: b.get("reading_order") or 0)
    ]
    text = "\n".join(re.sub(r"<[^>]+>", " ", b.get("text") or "").strip() for b in blocks)
    return "completed", text.strip()[:3000]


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


def key_points(key, text, today, language, who=""):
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
            headers={"api-subscription-key": key},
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
            timeout=40,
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


def translate(key, text, source, target):
    """Sarvam Translate helps where Bulbul has no voice for a language yet."""
    r = requests.post(
        "https://api.sarvam.ai/translate",
        headers={"api-subscription-key": key},
        json={
            "input": text[:2000],
            "source_language_code": source,
            "target_language_code": target,
            "model": "sarvam-translate:v1",
        },
        timeout=30,
    )
    r.raise_for_status()
    return r.json()["translated_text"]


def text_to_speech(key, text, language):
    """Bulbul reads the notes aloud. Returns the audio and the language spoken."""
    if language not in VOICES:
        if language in LANGUAGES:
            text = translate(key, text, language, "hi-IN")
            language = "hi-IN"
        else:
            language = "en-IN"
    r = requests.post(
        "https://api.sarvam.ai/text-to-speech",
        headers={"api-subscription-key": key},
        json={
            "text": text[:1500],
            "target_language_code": language,
            "model": "bulbul:v3",
            "speaker": "priya",
        },
        timeout=35,
    )
    r.raise_for_status()
    return r.json()["audios"][0], language


def send_reply(req, status, body, kind="application/json"):
    data = body if isinstance(body, bytes) else json.dumps(body).encode("utf-8")
    req.send_response(status)
    req.send_header("Content-Type", kind)
    req.send_header("Content-Length", str(len(data)))
    req.send_header("Cache-Control", "no-store")
    req.end_headers()
    req.wfile.write(data)


def _letter_response(key, req, text, chosen):
    detected = language_of(text)
    language = detected if detected != "en-IN" or chosen not in LANGUAGES else "en-IN"
    if not text:
        return send_reply(req, 400, {"error": "I couldn't find any words."})
    today = valid_date(req.headers.get("X-Date")) or date.today().isoformat()
    who = about(
        unquote(req.headers.get("X-Name", "")),
        unquote(req.headers.get("X-Relation", "")),
        req.headers.get("X-Gender"),
    ) + "The note is text read from a photo of a letter, card or recipe connected to them. "
    opener, points = key_points(key, text, today, language, who)
    return send_reply(req, 200, {"transcript": text, "language": language, "opener": opener, "points": points})


def handle_api_post(req, route):
    """Handle one of Aangan's POST API routes on either Vercel or localhost."""
    if not req.headers.get("X-Aangan"):
        return send_reply(req, 403, {"error": "Missing request header."})

    key = load_key()
    if not key:
        return send_reply(
            req,
            500,
            {"error": "SARVAM_API_KEY is not configured on the server."},
        )

    try:
        size = int(req.headers.get("Content-Length", 0))
    except ValueError:
        return send_reply(req, 400, {"error": "Invalid Content-Length header."})
    if not 0 < size < MAX_BODY_BYTES:
        return send_reply(req, 400, {"error": "The upload is empty or too big (max 4.5 MB)."})

    body = req.rfile.read(size)
    mime = req.headers.get("Content-Type", "audio/webm").split(";")[0].strip()

    try:
        if route == "/api/speak":
            wanted = json.loads(body)
            audio, spoken = text_to_speech(key, wanted["text"], wanted.get("language"))
            return send_reply(req, 200, {"audio": audio, "spoken": spoken})

        if route == "/api/name":
            heard, _ = speech_to_text(key, body, mime, "translit")
            return send_reply(req, 200, {"heard": heard})

        chosen = req.headers.get("X-Lang")

        if route == "/api/letter":
            if mime == "application/json":
                payload = json.loads(body)
                job_id = payload.get("job_id", "")
                status, text = check_document_job(key, job_id)
                if status == "processing":
                    return send_reply(req, 202, {"status": "processing", "job_id": job_id})
                return _letter_response(key, req, text, chosen)
            job_id = start_document_job(key, body, mime, chosen)
            return send_reply(req, 200, {"status": "processing", "job_id": job_id})

        if route == "/api/recap":
            text, detected = speech_to_text(key, body, mime, language=chosen)
            language = chosen if chosen in LANGUAGES else detected or "en-IN"
            if not text:
                return send_reply(req, 400, {"error": "I couldn't find any words."})
            today = valid_date(req.headers.get("X-Date")) or date.today().isoformat()
            who = about(
                unquote(req.headers.get("X-Name", "")),
                unquote(req.headers.get("X-Relation", "")),
                req.headers.get("X-Gender"),
            )
            opener, points = key_points(key, text, today, language, who)
            return send_reply(req, 200, {"transcript": text, "language": language, "opener": opener, "points": points})

        return send_reply(req, 404, {"error": "Not found"})
    except requests.HTTPError as error:
        status_code = error.response.status_code if error.response is not None else 502
        print("Sarvam HTTP error:", status_code, error.response.text if error.response is not None else error)
        return send_reply(req, 502, {"error": f"Sarvam returned status {status_code}."})
    except (requests.RequestException, KeyError, ValueError, IndexError) as error:
        print("Sarvam request failed:", error)
        return send_reply(req, 502, {"error": "Could not reach Sarvam. Please try again."})
