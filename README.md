# Aangan 🌱

**Aangan is a family garden that turns staying in touch into a habit.** Add the people you love, give each person a plant, and watch your garden grow as you make time to call them.

Built for the **Sarvam Year-End Hackathon 2026 — Track 06: Call Family More**.

> Live app: **[Aangan — Open the live app](https://aangan-pi.vercel.app/)**

---

## Table of contents

- [About the project](#about-the-project)
- [Features](#features)
- [How to use Aangan](#how-to-use-aangan)
- [How the garden works](#how-the-garden-works)
- [Technology stack](#technology-stack)
- [Sarvam AI integration](#sarvam-ai-integration)
- [Run locally](#run-locally)
- [Deployment notes](#deployment-notes)
- [Privacy and data](#privacy-and-data)
- [Project structure](#project-structure)
- [Future improvements](#future-improvements)

---

## About the project

We often begin the year promising ourselves that we will call our parents, grandparents and other loved ones more often. Then classes, work and everyday responsibilities get in the way.

Aangan makes that intention tangible. It gives every family member a plant in a shared virtual backyard. After a call, you can water their plant and see it grow. You can also save voice notes and meaningful details, so the next conversation can begin with something thoughtful.

Aangan is designed to feel like a peaceful garden rather than a task manager: **no guilt, just a garden you want to look after.**

## Features

### 🌳 A personal garden for your family
- Add and manage up to 12 family members.
- Give each person their own plant.
- Choose from plants such as Rose, Tulsi, Mango and Neem.
- Scroll through an immersive 3D backyard with a tree for each person.
- Switch between garden styles, including Flowering, Green and Bamboo.

### 💧 A simple calling habit
- Water a family member's plant after you call them.
- Each plant can be watered once per day.
- A plant grows with each watering.
- Missing a day never reverses the growth already earned.
- Milestones show what your plant grows into next.

### 🎙️ Voice notes and conversation memories
- Record a note after a conversation when the speech backend is available.
- The implemented workflow is designed to transcribe speech in 22 Indian languages, including English, using Sarvam Saaras.
- Save the transcript, key points and useful dates to that family member's board when the backend is connected.
- Revisit past conversations through the memory stones around each plant.
- View the date and time associated with saved memories.

### ✨ AI-generated conversation highlights
- Extract important points from a conversation.
- Generate a short suggested opening line for the next call.
- Identify dates mentioned in the note and surface relevant reminders.
- Keep the extracted points associated with the right family member.

### 📷 Photos, letters and documents
- Add a profile picture for each family member.
- Pin up to four photos to a person's board.
- Choose **Just pin it** to save a photo without sending it for processing.
- Choose **Read it too** to extract useful text and key points from a letter, wedding card or recipe using Sarvam Document AI.

### 🔊 Listen to saved notes
- Convert saved text into speech using Sarvam Bulbul.
- Supported voice languages are available directly; other supported input languages are translated to Hindi before being spoken.
- Listen to an individual memory or a person's briefing.

### 🪁 Date-aware garden details
- Lanterns appear at night and kites during the day around an upcoming date.
- Important dates extracted from notes can be surfaced on the person's garden board.
- The garden also celebrates longer-term growth milestones.

### 📱 Mobile-friendly experience
- Open Aangan in a mobile browser as well as on a desktop browser.
- Interact with the garden using touch and scrolling.
- The layout adapts to different screen sizes.

---

## How to use Aangan

### 1. Open the app

Visit the deployed Aangan URL in your browser. Aangan can be opened on a desktop, tablet or mobile phone.

**First-time setup**
1. When the setup screen appears, choose how many family members you want to add.
2. Enter each person's name and relationship.
3. Select **Enter the backyard**.
4. Choose a plant for each person. You can also choose a seed later.

### 2. Explore your garden

- Scroll vertically to move along the garden path.
- Each tree represents one family member.
- Select or tap a person's tree to bring their garden area into view.
- Use the garden controls to add another person or open that person's settings.

### 3. Choose a plant

When prompted to choose a seed:
1. Browse the available plant options.
2. Select the plant you want to associate with that family member.
3. The plant becomes part of their garden space.

You can change a person's seed later from their settings.

### 4. Water a plant after a call

1. Call the family member in real life.
2. Return to Aangan and navigate to their tree.
3. Tap or press the watering can.
4. Watch the watering animation and the plant's growth update.

A plant can be watered once per day. If it has already been watered that day, Aangan will let you know.

### 5. Save a voice note after a conversation

When the AI backend is configured and available:
1. Open the family member's tree.
2. Tap the board/microphone interaction.
3. Allow microphone access when your browser asks.
4. Speak naturally about the conversation.
5. Stop the recording using the on-screen interaction.
6. Aangan sends the recording for transcription and analysis.
7. The transcript, key points and relevant dates are saved to that person's board.

You can select a preferred language for a family member in their settings, or leave it on automatic detection.

### 6. Add a photo or read a document

1. Open the family member's settings.
2. Choose **Profile picture** to add or update their profile photo.
3. Use the photo/pinning interaction to select a photo for their board.
4. Choose **Just pin it** to save the photo only.
5. Choose **Read it too** to send the photo for document extraction and save the extracted information as a memory.

The document-reading option is intended for items such as letters, wedding cards and recipes.

### 7. Review memories and important points

- Tap a shiny stone near a tree to open the associated saved memory.
- Open the person's board to review current conversation points.
- Open **All memories** to browse previous notes.
- Use **Listen** on a memory to hear it read aloud when the speech backend is available.

### 8. Customize a family member's settings

Select the person's settings control to:
- Change their garden style or plant.
- Set their preferred language.
- Choose how the app refers to them (she/her, he/him or their name).
- Add or change their profile picture.
- Manage pinned photos.
- Clear notes or remove the person.

**Tip:** Use the **How plants grow** guide inside the app to understand the growth milestones, lanterns, kites and memory stones.

---

## Demo

**Live application:** https://aangan-pi.vercel.app/

A short walkthrough should demonstrate the core experience:
1. Open the app on desktop or mobile.
2. Show the family garden and explain that each plant represents a loved one.
3. Add or select a family member and show their plant.
4. Demonstrate watering after a real-life call and the growth feedback.
5. Show the memory board and photo features that are available in the tested build.

AI-powered recording, transcription, document reading and text-to-speech should only be included in a public demo after they have been tested successfully on the deployed URL.

## How the garden works

Aangan uses a simple progress system:

1. Every family member has an individual plant.
2. A successful watering increases that person's growth count.
3. The plant's appearance changes as it reaches growth milestones.
4. Saved notes create memory stones around the plant.
5. Dates extracted from notes can trigger a lantern or kite around the relevant day.
6. Growth continues beyond the initial milestones.

A missed day does not take away progress.

---
Interactive Demo Controls for Judges:
Aangan includes keyboard shortcuts that allow judges to explore the garden's visual changes without waiting for real days or hours to pass.
Keyboard Key	Function
'D'	Cycles through tree-growth previews: Day 1, 2, 3, 4, 5, 10, 20, 35, 100 and 365, then returns to live growth.
'T'	Cycles through different times of the day: 7 AM, 12 PM, 6 PM and 9 PM, then returns to live time.
How to explore
1. Open the Aangan Live App on a desktop browser.
2. Press D repeatedly to observe how trees evolve across different growth stages.
3. Press T repeatedly to experience the garden during morning, afternoon, evening and night.
4. Continue pressing the keys to return to the live garden.

## Technology stack

| Technology | Role |
| --- | --- |
| HTML | Application structure |
| CSS | Styling and responsive layout |
| JavaScript | App logic, interactions and browser-side storage |
| Three.js | Interactive 3D garden and animations |
| Python | Local backend and API request handling |
| Sarvam AI APIs | Speech, language processing, document reading and text-to-speech |
| Browser Local Storage | Saving garden and family data in the browser |
| Vercel | Web deployment |

## Sarvam AI integration

The codebase includes integrations for the following Sarvam services. **Their availability on the public Vercel deployment is not yet verified.**

| Sarvam product | How Aangan uses it |
| --- | --- |
| Saaras | Converts recorded speech into text and recognizes spoken names. |
| Sarvam 105B | Extracts key points, a suggested opening line and dates from a note. |
| Bulbul | Converts saved notes into speech. |
| Sarvam Translate | Translates supported languages to Hindi when needed for speech output. |
| Document AI / Vision | Reads text from photos of letters, wedding cards and recipes. |

---

## Run locally

### Requirements

- Python 3
- pip
- A Sarvam API key for AI-powered features
- A modern browser such as Chrome

### Setup

1. Clone the repository:

   ```bash
   git clone https://github.com/mahishaarma/Aangan.git
   cd Aangan
   ```

2. Create a `.env` file in the project root:

   ```env
   SARVAM_API_KEY=your_sarvam_api_key
   ```

3. Install the Python dependency:

   ```bash
   pip install requests
   ```

4. Start the local server:

   ```bash
   python server.py
   ```

5. Open the app:

   ```text
   http://localhost:8000
   ```

6. Allow microphone access when prompted if you want to use voice features.

**Important:** Keep `.env` private. Never commit your API key to GitHub or place it in frontend JavaScript.

---

## Deployment notes

The live frontend is deployed on Vercel:

**https://aangan-pi.vercel.app/**

The deployed app has been checked by the project owner for browser access and mobile usability. The AI-powered features on the public deployment have **not yet been tested**, so their live availability should be treated as unverified.

### Important backend note

The source included in this repository also contains a Python backend (`server.py`). In the supplied implementation, that backend only serves its page and accepts API requests from `localhost` / `127.0.0.1`. The frontend also checks whether it is running locally before enabling microphone recording, voice-name recognition, document reading and speech playback.

Therefore, the supplied source does **not establish that the AI features work on the Vercel deployment**. Deploying the static frontend to Vercel does not by itself make those backend-powered features available online. To enable them online, the backend needs to be deployed to a suitable server or serverless environment, the frontend API requests need to target that backend, and the API key must be configured as a server-side environment variable.

Before presenting AI features as live capabilities, test each one on the public URL. Do not expose `SARVAM_API_KEY` in client-side code.

---

## Privacy and data

Based on the supplied implementation:

- Family information, notes, plant progress and photos are stored in the browser's Local Storage.
- Profile pictures and photos saved using **Just pin it** are not sent to Sarvam for AI processing.
- Recordings, note text and photos submitted through **Read it too** are sent to Sarvam APIs for processing.
- Aangan does not record phone calls.
- The local Python server reads the Sarvam API key from `.env` or the server environment; the key should remain server-side.

Because data is stored in browser Local Storage, it is browser- and device-specific. Clearing browser data or switching devices may make locally stored information unavailable. Do not use shared or public devices for private family notes.

---

## Project structure

```text
Aangan/
├── index.html     # Frontend, styles, 3D garden and browser interactions
├── server.py      # Local Python API server and Sarvam integrations
├── README.md      # Project documentation
└── .gitignore     # Git ignore rules
```

## Future improvements

- Connect the deployed frontend to a secure hosted backend so AI features work online.
- Add secure user accounts and optional synchronization across devices.
- Improve data backup and recovery.
- Add configurable reminders and notification support.
- Continue improving accessibility and mobile usability.

---

## Built with care 🌱

Aangan was created for the **Sarvam Year-End Hackathon 2026 — Track 06: Call Family More**.

**The idea is simple: every call is a little water, and every memory helps the garden grow.**
