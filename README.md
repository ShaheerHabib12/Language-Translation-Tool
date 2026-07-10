# Wayfare — Language Translation Tool

## Description
Wayfare is a browser-based language translation tool built for **Task 1 of the CodeAlpha Artificial Intelligence Internship**. A user types or pastes text, picks a source and target language, and gets an instant translation back — with options to swap languages, copy the result, and hear either the original or translated text read aloud. It runs entirely as a single static HTML file, with no backend, build step, or API key required.

## Features
- Clean text-input interface with live character count
- Source and target language selection (20 languages)
- One-click language swap (also re-uses the last translation as new input)
- Real translation via the free **MyMemory Translation API**
- Copy-to-clipboard button for the translated text
- Text-to-speech playback for both the source and translated text (Web Speech API)
- Error handling for empty input, identical languages, and network/API failures
- Fully responsive layout (desktop and mobile)

## Technologies Used
- **HTML5 / CSS3** — structure and styling (no framework, single file)
- **Vanilla JavaScript** — all interactivity and API calls
- **[MyMemory Translation API](https://mymemory.translated.net/)** — free, key-less translation API used to process the text
- **Web Speech API** (`SpeechSynthesis`) — built into the browser, used for text-to-speech
- **Clipboard API** — used for the copy button

## Installation
1. Clone the repository
   ```bash
   git clone https://github.com/ShaheerHabib12/CodeAlpha-Language-Translation-Tool.git
   ```
2. Navigate to the project directory
   ```bash
   cd CodeAlpha-Language-Translation-Tool
   ```
No dependencies or build step are required — it runs as a single static HTML file.

## How to Run
1. Open `index.html` in any modern browser (Chrome, Edge, Firefox).
2. Type or paste text into the **Departure** panel.
3. Select a source and target language.
4. Click **Translate** and view the result in the **Arrival** panel.
5. Optionally, use the swap, copy, or listen (text-to-speech) buttons on either panel.

## Author
**Shaheer Habib**
GitHub: [https://github.com/ShaheerHabib12/CodeAlpha-Language-Translation-Tool](https://github.com/ShaheerHabib12/CodeAlpha-Language-Translation-Tool)
