# Aangan 🌱

A family garden that helps you keep your New Year resolution: **call family more**.

Built for the Sarvam Year-End Hackathon 2026, Track 06: Call Family More.

## The idea

We start the year meaning to call our parents and grandparents. Then life gets busy. In Aangan, each person has a plant in your backyard. Call them, water their plant, and watch it grow from seed to bloom. No guilt, only a garden you want to look after.

## What you can do

- Add your relatives and choose a plant for each, from Rose and Tulsi to Mango and Neem
- Walk through the backyard by scrolling
- Tap a watering can after a call, once a day
- Speak a note in any of 22 Indian languages or English and see it on that person's board in the same language
- Hear the notes read aloud before your next call, in 11 languages (others are translated to Hindi first)
- Get a lantern (night) or a kite (day) when something is due to be asked
- Reread past notes by tapping the blossoms on a board

## Sarvam products used

| Product | What it does in Aangan |
| --- | --- |
| Saaras (speech to text) | Writes down your note and hears the name you say |
| Sarvam 105B | Picks the key points, an opening line and dates |
| Bulbul (text to speech) | Reads the notes aloud |
| Sarvam Translate | Turns other languages into Hindi so Bulbul can read them |

## Run it

You need Python and a Sarvam API key.

1. Create a `.env` file containing `SARVAM_API_KEY=your-key`
2. `pip install requests`
3. `python server.py`
4. Open `http://localhost:8000` in Chrome and allow the microphone

## Privacy

Your key stays on your computer. Names and notes are saved in your browser. Recordings and note text are sent to Sarvam to be processed. Calls are never recorded.

## Limits

Reminders appear only while Aangan is open. It runs on your own computer and is not hosted online yet.

## Built with

HTML, JavaScript, Three.js and Python. Built with help from Claude.
