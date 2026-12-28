# Aangan 🌱

A family garden that helps you keep your New Year resolution: **call family more**.

Built for the Sarvam Year-End Hackathon 2026, Track 06: Call Family More.

## The idea

We start the year meaning to call our parents and grandparents. Then life gets busy. In Aangan, each person has a plant in your backyard. Call them, water their plant, and watch it grow a little with every watering, from seed to bloom and on without limit. No guilt, only a garden you want to look after.

## What you can do

- Add your relatives and choose a plant for each, from Rose and Tulsi to Mango and Neem
- Walk through the backyard by scrolling
- Tap a watering can after a call, once a day
- Speak a note in any of 22 Indian languages or English and see it on that person's board in the same language
- Hear the notes read aloud before your next call, in 11 languages (others are translated to Hindi first)
- Give each board a profile picture and pin up to four photos
- Choose "Read it too" for a letter, wedding card or recipe and get its key points on the board
- Get a lantern (night) or a kite (day) the day before and the day of a date
- See a milestone on each board, so you know what your plant grows into next
- Tap the shiny stones by a plant to revisit past conversations, with their date and time

## Sarvam products used

| Product | What it does in Aangan |
| --- | --- |
| Saaras (speech to text) | Writes down your note and hears the name you say |
| Sarvam 105B | Picks the key points, an opening line and dates |
| Bulbul (text to speech) | Reads the notes aloud |
| Sarvam Translate | Turns other languages into Hindi so Bulbul can read them |
| Document AI (Sarvam Vision) | Reads a photo of a letter, wedding card or recipe, so its key points and dates go on the board |

## Run it

You need Python and a Sarvam API key.

1. Create a `.env` file containing `SARVAM_API_KEY=your-key`
2. `pip install requests`
3. `python server.py`
4. Open `http://localhost:8000` in Chrome and allow the microphone

## Privacy

Your key stays on your computer. Names, notes and pictures are saved in your browser. Profile pictures and "Just pin it" photos are never sent anywhere. Recordings, note text and photos you choose are sent to Sarvam to be processed. Calls are never recorded.

## Limits

Reminders appear only while Aangan is open. It runs on your own computer and is not hosted online yet.

## Built with

HTML, JavaScript, Three.js and Python. Built with help from Claude.
