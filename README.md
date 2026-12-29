<div align="center">

<img src="docs/media/social-preview.png" alt="MayaKeeps — AI Journal, Realtime Voice, and Illustrated Scrapbook powered by CiteMem" width="100%" />

# MayaKeeps

**A local-first AI journaling companion, OpenAI Realtime voice partner, and illustrated keepsake scrapbook — powered by [CiteMem](https://github.com/madaxx01/citemem).**

[![License](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.11%2B-3776ab.svg)](pyproject.toml)
[![Memory Engine](https://img.shields.io/badge/memory-CiteMem%200.2-4fd6be.svg)](https://pypi.org/project/citemem/)

[Demo](#live-demo) · [Quickstart](#quickstart-3-steps) · [Desktop Widget](#desktop-widget) · [CiteMem Showcase](#powered-by-citemem) · [Screenshots](#screenshots) · [Configuration](#configuration)

</div>

---

## Live Demo

<p align="center">
  <img src="docs/media/mayakeeps-demo.gif" alt="MayaKeeps live walkthrough: Chat, CiteMem Memory Inspector, Verify &amp; Refute invalidation, Themes, and Keepsake Scrapbook" width="100%" />
</p>

> 🎬 **Watch the 16-second Launch Trailer (with audio):** [`mayakeeps-promo.mp4`](https://github.com/madaxx01/mayakeeps/releases/download/v0.1.0/mayakeeps-promo.mp4) · **Full UI Walkthrough MP4:** [`mayakeeps-demo.mp4`](https://github.com/madaxx01/mayakeeps/releases/download/v0.1.0/mayakeeps-demo.mp4)

---

## Why MayaKeeps?

Most AI companions either forget everything between sessions or stuff opaque, unverified summaries into a vector database you can't inspect or trust.

**MayaKeeps** is the flagship reference application for **[CiteMem](https://github.com/madaxx01/citemem)** — every memory Maya keeps about you is backed by an **exact verbatim quote**, tracked across **immutable revisions**, and **automatically invalidates derived profiles** the instant you correct or forget something.

### Key Features

- **Zero-Friction OpenAI Setup:** No Ollama, no Docker, no local voice dependencies required. Launch `mayakeeps-web` and click **Continue with ChatGPT** (auto-configures Chat + CiteMem extraction) or paste an **`OPENAI_API_KEY`** (unlocks Chat, Extraction, OpenAI Realtime Voice, Hybrid Embeddings, and Scrapbook Stickers in one step).
- **Inspectable, Quote-Backed Memory ([CiteMem](https://github.com/madaxx01/citemem)):**
  - Every fact cites its exact verbatim substring (`“We just moved to Portland last month”`) and source message ID.
  - **Verify** promotes asserted memories to `verified` through CiteMem's explicit verification policy.
  - **History** displays the complete revision timeline (`rev 1 → rev 2 → ...`).
  - **Forget / Refute** records a user correction source and immediately marks dependent Subject Profiles `STALE`.
  - Runs **zero-config lexical retrieval** out of the box and upgrades automatically to **OpenAI hybrid retrieval** (`text-embedding-3-small`) when `OPENAI_API_KEY` is configured.
- **OpenAI Realtime Voice ("Dots"):** Natural, interruptible WebRTC voice conversations right in the browser with read-only tool access and automatic CiteMem transcript ingestion.
- **Cross-Platform Desktop Widget (`mayakeeps-widget`):** Floating always-on-top expressive Maya orb with animated eyes, speech bubbles for replies & due reminders, compact streaming chat + Realtime Voice drawer, menu bar / system tray controls, and a global hotkey (`Cmd+Shift+M` / `Ctrl+Shift+M`) on macOS, Windows, and Linux.
- **Keepsake Illustrated Scrapbook (`/scrapbook/`):** Turns your daily journal entries into illustrated flipbook spreads with die-cut stickers, polaroids, and exportable PNGs.
- **Four Built-In Themes:** Switch instantly between **Antigravity**, **Warm**, **Midnight**, and **Paper**.
- **Everyday Companion Tools:** Approval-gated workspace file & command tools, zero-config web search (DuckDuckGo by default, optional SearXNG), weather (NWS / Open-Meteo), morning news RSS feeds, todos, habits with streaks, reminders, live **Persona Switcher**, **7-Day Weekly Reflection Digest & Mood Timeline**, unified **Journal / Memory / Scrapbook Search**, **Estimated Cost & Weekly Budget Guardrails**, **Best Value Model Presets**, and **One-Click Local ZIP Backup**.
- **Multi-Provider AI Integration:** Supports **OpenAI** (ChatGPT subscription or `OPENAI_API_KEY`), **Google Gemini** (`GEMINI_API_KEY`), **xAI Grok** (`XAI_API_KEY`), and **local Ollama / OpenAI-compatible servers** — with one-click live connection verification and available model discovery in both the web app and desktop widget.

---

## Quickstart (3 Steps)

Requires **Python 3.11+**.

```bash
git clone https://github.com/madaxx01/mayakeeps.git
cd mayakeeps

# 1. Create a virtual environment and install
uv venv && uv pip install -e .
# or: python -m venv .venv && pip install -e .

# 2. Start MayaKeeps Web UI
mayakeeps-web
```

3. Open **http://127.0.0.1:8765** in your browser:
   - Click **Continue with ChatGPT** to connect your ChatGPT subscription (models auto-configure immediately), **or**
   - Paste an **`OPENAI_API_KEY`** (or export it in your shell) to unlock Chat, OpenAI Realtime Voice, Hybrid Embeddings, and Scrapbook Stickers in one step.

Prefer the terminal? Run `mayakeeps` for the CLI companion.

---

## Desktop Widget

MayaKeeps includes a cross-platform desktop companion (`desktop/`, powered by Electron + a dedicated `/widget` view) for **macOS, Windows, and Linux**:

- **Expressive Floating Maya Orb:** Always-on-top, frameless transparent orb with blinking/cursor-tracking eyes, status rings (`idle`, `thinking`, `speaking`, `listening`), unread badge, and click-through transparency so it never blocks desktop windows behind it.
- **Speech Bubbles & Ambient Check-Ins:** Shows Maya's latest reply snippet, due reminder alerts (`/reminders`), optional morning/evening check-in nudges, and today's Keepsake hero sticker thumbnail right in the widget.
- **Quick-Capture Slash Commands, Clipboard & Drag-and-Drop:** Use `/todo`, `/remind`, `/clip`, `/digest`, `/illustrate`, and `/search` right from the widget composer; click **`📋`** to capture your clipboard, drag-and-drop images/PDFs/files onto the orb or drawer, check off todos & habit streaks in the **`✓`** Tasks tab, and toggle **Free Push-to-Talk Voice (`🗣️`)** or **OpenAI Realtime Voice (`🎙️`)**.
- **Compact Chat & Model Switcher:** Full streaming `/chat` synced with your main MayaKeeps session, inline tool approval cards, live **`⚡`** model verifier/switcher with estimated session & weekly cost, theme switcher (all 4 themes), and quick links to the full web UI and Keepsake Scrapbook.
- **Menu Bar / System Tray & Global Hotkey:** Toggle chat from any app with **`Cmd+Shift+M`** (macOS) or **`Ctrl+Shift+M`** (Windows/Linux), or use the tray menu to toggle Voice, show/hide the orb, enable **Launch at Login**, open the Web UI/Scrapbook, or reset window position.
- **Auto-Backend Management:** Automatically connects to an already-running `mayakeeps-web` instance, or starts one in the background and cleans it up on quit.

### Install & Launch

Requires **Node.js** in addition to the Python virtual environment above:

```bash
# 1. Install the Electron desktop shell dependencies (one-time)
cd desktop && npm install && cd ..

# 2. Launch the floating desktop widget
mayakeeps-widget
# or directly from the venv:
.venv/bin/mayakeeps-widget
```

You can also preview or debug the widget UI directly in any browser at **`http://127.0.0.1:8765/widget`**.

### Build Native Desktop Installers

To package the desktop widget as a standalone installer (`.dmg` on macOS, `.exe` on Windows, `.AppImage`/`.deb` on Linux):

```bash
cd desktop
npm install
npm run dist        # builds for your current OS (or dist:mac / dist:win / dist:linux)
```

Built installers are written to `desktop/dist/`.

### Widget Controls

| Action | How |
|---|---|
| Toggle quick chat drawer | Click the Maya orb or press **`Cmd+Shift+M`** / **`Ctrl+Shift+M`** |
| Collapse back to orb | Press **`Esc`** or click **`—`** in the drawer header |
| Move widget anywhere | Drag the floating orb or drawer header (position is saved across restarts) |
| Start / stop Realtime Voice | Click **`🎙️`** in the drawer or **Toggle Realtime Voice** in the tray/menu bar |
| Reset position / hide / quit | Click the **MayaKeeps icon** in the macOS menu bar or Windows/Linux system tray |

### Troubleshooting Electron Installation

If `mayakeeps-widget` reports `Electron failed to install correctly`:

1. **npm blocked postinstall scripts (`allowScripts`):** Newer npm versions may skip Electron's `postinstall` binary download. Approve it or run the installer directly:
   ```bash
   cd desktop
   node node_modules/electron/install.js
   ```
2. **Incomplete extraction under newer Node.js versions (e.g. Node 26+ on macOS):** If `install.js` finishes without creating `desktop/node_modules/electron/path.txt` or `Electron Framework.framework`, extract the cached Electron zip with the system `unzip` tool:
   ```bash
   cd desktop/node_modules/electron
   rm -rf dist path.txt && mkdir -p dist
   unzip -q "$(find ~/Library/Caches/electron -name 'electron-v*.zip' | head -n 1)" -d dist
   printf 'Electron.app/Contents/MacOS/Electron' > path.txt
   ```

---

## Screenshots

<table>
  <tr>
    <td width="50%">
      <img src="docs/media/hero-chat.png" alt="MayaKeeps Chat in Antigravity theme" />
      <br /><sub><strong>Chat &amp; Streaming</strong> (Antigravity theme)</sub>
    </td>
    <td width="50%">
      <img src="docs/media/citemem-inspector.png" alt="CiteMem Memory Inspector" />
      <br /><sub><strong>CiteMem Memory Inspector</strong> — verbatim quotes, profiles &amp; revisions</sub>
    </td>
  </tr>
  <tr>
    <td width="50%">
      <img src="docs/media/theme-paper.png" alt="MayaKeeps Paper light theme" />
      <br /><sub><strong>Paper Theme</strong> (plus Warm, Midnight &amp; Antigravity)</sub>
    </td>
    <td width="50%">
      <img src="docs/media/scrapbook.png" alt="Keepsake Illustrated Scrapbook" />
      <br /><sub><strong>Keepsake Scrapbook</strong> — daily illustrated spreads &amp; stickers</sub>
    </td>
  </tr>
</table>

<p align="center">
  <img src="docs/media/sticker-calendar.png" alt="Keepsake Sticker Calendar — a full month of illustrated daily journal stickers" width="100%" />
  <br /><sub><strong>Keepsake Sticker Calendar</strong> — watch a whole month of journal entries come alive as daily illustrated stickers</sub>
</p>

<p align="center">
  <img src="docs/media/sticker-drawer.png" alt="Keepsake Sticker &amp; Snapshot Drawer — reusable library of AI-illustrated die-cut gouache stickers" width="100%" />
  <br /><sub><strong>Keepsake Sticker Drawer</strong> — every journal entry builds your reusable hand-illustrated die-cut sticker collection</sub>
</p>

---

## Powered by CiteMem

MayaKeeps cleanly separates application state (`mayakeeps.db`) from long-term memory (`mayakeeps_memory.db`, managed entirely by **[CiteMem](https://github.com/madaxx01/citemem)**):

```mermaid
flowchart LR
    U[Chat / Voice Turn] --> DB[(mayakeeps.db<br/>sessions, tasks, attachments)]
    U --> CM[CiteMem Store<br/>mayakeeps_memory.db]
    CM --> EX[Incremental Extractor<br/>verbatim quote check]
    EX --> REV[Versioned Revisions<br/>asserted / verified / refuted]
    REV --> PROF[Derived Subject Profiles<br/>auto-invalidated on change]
    REV --> RET[Lexical or OpenAI Hybrid Retrieval]
    PROF --> PROMPT[Next Turn Prompt +<br/>Memory Inspector UI]
    RET --> PROMPT
    DB --> SB[Keepsake Scrapbook<br/>/scrapbook/]
```

### Try the CiteMem Workflow Yourself
1. Chat a couple turns in MayaKeeps (mention your city, a project, or a favorite routine).
2. Click **Memory → Process Pending Now**.
3. Expand **History**, click **Verify** to run CiteMem's verification policy, or click **Forget / Refute** to watch the **Subject Profile** flip immediately from `FRESH` to `STALE`.

---

## Customizing Maya's Persona

Edit [`persona/maya.md`](persona/maya.md) directly, or point `MAYAKEEPS_PERSONA_PATH` at one of the included templates in [`persona/examples/`](persona/examples/):
- [`persona/examples/coach.md`](persona/examples/coach.md) — grounded accountability & habits coach
- [`persona/examples/thinking-partner.md`](persona/examples/thinking-partner.md) — direct intellectual sparring partner
- [`persona/examples/journal-minimal.md`](persona/examples/journal-minimal.md) — quiet, short-reply evening journal

---

## Configuration

All environment variables are optional (see [`.env.example`](.env.example)):

| Variable | Default | Purpose |
|---|---|---|
| `OPENAI_API_KEY` | *(optional)* | Enables OpenAI API chat, Realtime Voice ("Dots"), Scrapbook stickers, and hybrid embeddings |
| `GEMINI_API_KEY` | *(optional)* | Enables Google Gemini provider and Gemini scrapbook illustration |
| `XAI_API_KEY` | *(optional)* | Enables xAI Grok models (`grok-4`, `grok-3`, etc.) via `https://api.x.ai/v1` |
| `MAYAKEEPS_GOOGLE_OAUTH_CLIENT_ID` | *(optional)* | Google Cloud OAuth 2.0 Desktop Client ID for **Sign in with Google** (or use `gcloud auth application-default login` ADC) |
| `MAYAKEEPS_XAI_OAUTH_CLIENT_ID` | *(optional)* | xAI-issued OAuth 2.0 Client ID for **Sign in with xAI** (optional `MAYAKEEPS_XAI_OAUTH_ISSUER`, default `https://accounts.x.ai`) |
| `MAYAKEEPS_HOME_LOCATION` | *(unset)* | Default city for `weather_today` (e.g. `"Portland, Oregon"`) |
| `MAYAKEEPS_TIMEZONE` | *(system local)* | Explicit IANA timezone (e.g. `America/Los_Angeles`) |
| `MAYAKEEPS_WEB_TOKEN` | *(unset)* | Shared bearer token required to bind non-loopback (`MAYAKEEPS_HOST=0.0.0.0`) |
| `MAYAKEEPS_SEARXNG_URL` | *(unset)* | Optional self-hosted SearXNG URL (overrides zero-config DuckDuckGo search) |
| `MAYAKEEPS_EMBEDDING_PROVIDER` | `auto` | `auto` (OpenAI if key set, else lexical), `openai`, `ollama`, or `lexical` |
| `MAYAKEEPS_DATA_DIR` | project root | Directory for `mayakeeps.db`, `mayakeeps_memory.db`, and `scrapbook_data/` |
| `MAYAKEEPS_PERSONA_PATH` | `persona/maya.md` | Path to custom persona markdown |
| `MAYAKEEPS_WIDGET_HOTKEY` | `CommandOrControl+Shift+M` | Global keyboard shortcut to toggle the desktop widget chat drawer |
| `MAYAKEEPS_WIDGET_URL` | `http://127.0.0.1:8765` | Base URL the desktop widget connects to (overrides `MAYAKEEPS_HOST` / `MAYAKEEPS_PORT`) |

### Optional Local LLMs (Ollama / LM Studio)

```bash
pip install -e ".[local-llm]"
```

Select **Local** in the **Models** drawer (optionally set `OLLAMA_HOST` or `MAYAKEEPS_CHAT_OPENAI_URL`).

---

## Security, Privacy & Tests

- **Local-first storage:** All journals, memories, and scrapbook data live locally on your machine.
- **Credential security:** UI-saved tokens/keys use Windows DPAPI on Windows and `0o600` per-user files on macOS/Linux.
- **Fail-closed networking & tool approvals:** Loopback-only unless `MAYAKEEPS_WEB_TOKEN` is set; file writes and shell commands always require explicit UI approval. See [SECURITY.md](SECURITY.md).
- **Run tests:**
  ```bash
  pip install -e ".[dev]"
  pytest -v
  ```

## License

Apache-2.0 — see [LICENSE](LICENSE). Built to showcase **[CiteMem](https://github.com/madaxx01/citemem)**.
