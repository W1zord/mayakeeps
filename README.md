<div align="center">

<img src="docs/media/social-preview.png" alt="MayaKeeps — AI Journal, Realtime Voice, Desktop Widget, and Illustrated Scrapbook powered by CiteMem" width="100%" />

# MayaKeeps

**A local-first AI journaling companion, cross-platform floating desktop widget, voice partner, and illustrated keepsake scrapbook — powered by [CiteMem](https://github.com/madaxx01/citemem).**

[![License](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.11%2B-3776ab.svg)](pyproject.toml)
[![Memory Engine](https://img.shields.io/badge/memory-CiteMem%200.2-4fd6be.svg)](https://pypi.org/project/citemem/)
[![Platforms](https://img.shields.io/badge/platforms-macOS%20%7C%20Windows%20%7C%20Linux-7aa2f7.svg)](#step-by-step-setup)

[Demo](#live-demo) · [Step-by-Step Setup](#step-by-step-setup) · [Feature Tour](#feature-tour) · [Desktop Widget](#1-cross-platform-floating-desktop-widget) · [CiteMem](#4-citemem-memory-inspector--direct-file-upload) · [Configuration](#configuration) · [Security & Tests](#security-privacy--tests)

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

**MayaKeeps** is the flagship reference application for **[CiteMem](https://github.com/madaxx01/citemem)** — every memory Maya keeps about you is backed by an **exact verbatim quote**, tracked across **immutable revisions**, and **automatically invalidates derived profiles** the instant you correct or forget something. All fonts and full-color emojis are bundled locally for true offline-first privacy.

---

## Step-by-Step Setup

### Prerequisites
- **Python 3.11+** (required for Web UI, CLI, CiteMem, and Keepsake backend)
- **Node.js 18+** (required for the Electron Desktop Widget and optional Keepsake frontend rebuilds)

### Step 1 — Clone & Install the Python Package

**macOS / Linux:**
```bash
git clone https://github.com/W1zord/mayakeeps.git
cd mayakeeps

uv venv && uv pip install -e .
# or with standard venv:
# python3 -m venv .venv && .venv/bin/pip install -e .
```

**Windows (PowerShell):**
```powershell
git clone https://github.com/W1zord/mayakeeps.git
cd mayakeeps

uv venv; uv pip install -e .
# or with standard venv:
# py -3 -m venv .venv; .venv\Scripts\pip.exe install -e .
```

### Step 2 — Run the Web App (or CLI)

**macOS / Linux:**
```bash
.venv/bin/mayakeeps-web
# Or terminal CLI mode:
.venv/bin/mayakeeps
```

**Windows (PowerShell):**
```powershell
.venv\Scripts\mayakeeps-web.exe
# Or terminal CLI mode:
.venv\Scripts\mayakeeps.exe
```

Open **http://127.0.0.1:8765** in your browser. Keepsake Scrapbook is automatically mounted at **http://127.0.0.1:8765/scrapbook/**.

### Step 3 — Connect an AI Provider (First-Run Setup)

Open **Models** in the top bar (or use the onboarding card on first launch):
1. **ChatGPT Subscription ($0 API cost):** Click **Continue with ChatGPT** — auto-configures Chat + CiteMem extraction immediately.
2. **OpenAI API Key:** Paste an `OPENAI_API_KEY` (`sk-...`) to unlock OpenAI models, Realtime Voice ("Dots"), Hybrid Embeddings, and Scrapbook Stickers.
3. **Google Gemini:** Click **Sign in with Google** (supports Google OAuth 2.0 or existing `gcloud auth application-default login` ADC) or paste a `GEMINI_API_KEY`.
4. **xAI Grok:** Click **Sign in with xAI** (OAuth 2.0) or paste an `XAI_API_KEY`.
5. **GitHub Copilot Subscription ($0 API cost):** Click **Sign in with GitHub Copilot** (GitHub Device-Code OAuth) or set `GITHUB_COPILOT_TOKEN` / `GH_TOKEN` to use models included in your Copilot plan.
6. **Local LLMs (Ollama / LM Studio):** Install `pip install -e ".[local-llm]"` and click **Verify & List Models** on the Local card.

Click **Verify & List Models** on any provider to test live connectivity, measure latency, and load available models into the **Chat** and **Extraction** dropdowns — or click a **Best Value** preset to pair a flagship chat model with a fast, low-cost extraction model automatically.

### Step 4 — Install & Launch the Floating Desktop Widget

**macOS / Linux:**
```bash
cd desktop && npm install && cd ..
.venv/bin/mayakeeps-widget
```

**Windows (PowerShell):**
```powershell
cd desktop; npm install; cd ..
.venv\Scripts\mayakeeps-widget.exe
```

The desktop widget automatically attaches to an already-running `mayakeeps-web` server (or starts one in the background and cleans it up on quit). You can also preview the widget UI directly in any browser at **http://127.0.0.1:8765/widget**.

### Step 5 — Build Native Desktop Installers (Optional)

Package the desktop widget as a standalone installer (`.dmg`/`.zip` on macOS, `.exe` on Windows, `.AppImage`/`.deb` on Linux):

```bash
cd desktop
npm install
npm run dist        # builds for your current OS (or dist:mac / dist:win / dist:linux)
```

Installers are written to `desktop/dist/`. GitHub Actions CI ([.github/workflows/ci.yml](.github/workflows/ci.yml)) also automatically builds and uploads native installer artifacts (`mayakeeps-widget-macos`, `mayakeeps-widget-windows`, `mayakeeps-widget-linux`) on every passing push to `main`.

---

## Feature Tour

### 1. Cross-Platform Floating Desktop Widget

<table>
  <tr>
    <td width="46%" valign="top">
      <img src="docs/media/widget-preview.png" alt="MayaKeeps Floating Desktop Widget with expressive orb, quick chips, and decluttered chat drawer" />
    </td>
    <td width="54%" valign="top">
      <p><strong>Always-on-top companion for macOS, Windows, and Linux:</strong></p>
      <ul>
        <li><strong>Expressive Floating Maya Orb:</strong> Frameless, transparent, click-through orb with blinking/cursor-tracking eyes, status rings (<code>idle</code>, <code>thinking</code>, <code>speaking</code>, <code>listening</code>), and speech bubbles for replies, due reminders, and morning/evening check-ins.</li>
        <li><strong>Decluttered Header &amp; Quick Chips:</strong> 5 primary controls (<code>✓</code> Tasks &amp; Streaks, <code>⚡</code> Models/Persona/Cost, <code>🎙️</code> Voice, <code>⋯</code> More, <code>—</code> Collapse) plus one-click chips (<code>+ Todo</code>, <code>📋 Clip</code>, <code>Digest</code>, OS Commands, <code>Illustrate</code>).</li>
        <li><strong>Clipboard &amp; Drag-and-Drop:</strong> Click <code>📋</code> (or <code>/clip</code>) to capture clipboard text from any app, or drop PDFs/DOCX/images directly onto the orb or drawer.</li>
        <li><strong>Tray / Menu Bar &amp; Hotkey:</strong> Summon from anywhere with <strong><code>Cmd+Shift+M</code></strong> (macOS) or <strong><code>Ctrl+Shift+M</code></strong> (Windows/Linux); includes <strong>Launch at Login</strong> and <strong>Reset Widget Position</strong>.</li>
      </ul>
    </td>
  </tr>
</table>

**Widget Slash Commands:** `/todo <text>` · `/remind <title> | <when>` · `/clip [prompt]` · `/os [macos|windows|linux]` · `/digest` · `/illustrate` · `/search <query>` · `/help`

---

### 2. Multi-Provider Verification, Account Sign-In & Estimated Costs

<p align="center">
  <img src="docs/media/models-drawer.png" alt="Models, Auth &amp; Voice Drawer showing ChatGPT Plan, OpenAI API Key, Active Providers &amp; Models, and Best Value presets" width="100%" />
</p>

- **Live Connection Verification (`POST /models/verify`):** Test **ChatGPT Plan**, **GitHub Copilot**, **OpenAI API**, **Google Gemini**, **xAI Grok**, and **Local** servers with latency readout and live clickable model chips.
- **Account Sign-In + API Keys:** Supports ChatGPT OAuth, GitHub Copilot Device-Code OAuth, Google OAuth 2.0 / `gcloud` ADC, and xAI OAuth 2.0 alongside `OPENAI_API_KEY`, `GEMINI_API_KEY`, and `XAI_API_KEY`.
- **Automatic Rate-Limit Fallback:** If your extraction model hits HTTP `429` / quota limits during CiteMem sync, MayaKeeps automatically retries and falls back to another connected provider so memory extraction never stalls.
- **Estimated Costs & Weekly Budget Guardrails:** Tracks per-model USD cost (marking subscription plans & local models `$0.00`), shows live session cost in the header pill, and alerts when weekly spend approaches or reaches your configured cap.
- **Best Value Presets:** One-click presets pair a flagship chat model with a fast, low-cost extraction & Keepsake model.

---

### 3. Decluttered Web App, OS-Aware `⌘K` Command Palette & Themes

<table>
  <tr>
    <td width="50%">
      <img src="docs/media/palette-preview.png" alt="OS-aware Cmd+K / Ctrl+K Command Palette in MayaKeeps" />
      <br /><sub><strong>Command Palette (<code>⌘K</code> macOS / <code>Ctrl+K</code> Windows &amp; Linux)</strong> — instant jump to tools, OS commands &amp; full search</sub>
    </td>
    <td width="50%">
      <img src="docs/media/hero-chat.png" alt="MayaKeeps Chat in Antigravity theme" />
      <br /><sub><strong>Chat &amp; Streaming</strong> (Antigravity theme + styled code blocks with Copy)</sub>
    </td>
  </tr>
  <tr>
    <td width="50%">
      <img src="docs/media/theme-paper.png" alt="MayaKeeps Paper light theme" />
      <br /><sub><strong>Four Built-In Themes</strong> — Antigravity, Warm, Midnight &amp; Paper</sub>
    </td>
    <td width="50%">
      <img src="docs/media/scrapbook.png" alt="Keepsake Illustrated Scrapbook" />
      <br /><sub><strong>Keepsake Scrapbook</strong> — daily illustrated spreads, die-cut stickers &amp; PNG export</sub>
    </td>
  </tr>
</table>

- **Decluttered Header:** Keeps **Persona Switcher**, **Search (`⌘K`/`Ctrl+K`)**, **Memory**, **Tasks**, **Scrapbook**, **Models**, and a live **Model + Cost pill** visible, grouping **Weekly Digest**, **OS Commands**, **Usage & Backup**, **Theme**, and **End Session** under **Tools ▾**.
- **Two Voice Modes:** **OpenAI Realtime Voice ("Dots")** over WebRTC with read-only tools + **$0 Free Push-to-Talk Voice (`🗣️`)** via Web Speech API that works with any provider.
- **OS-Aware Command Suggestions:** Automatically detects macOS (`zsh`), Windows (`PowerShell`), or Linux (`bash`), tailors Maya's system prompt to your OS, and provides categorized OS commands with **Copy** and **Ask Maya** actions.
- **Daily Companion Workflows:** Live Persona Switcher (`maya`, `coach`, `thinking-partner`, `journal-minimal`), Habit Streaks (`🔥 Nd`), 7-Day **Weekly Reflection Digest & Mood Timeline**, unified **Journal / CiteMem / Scrapbook Search**, and **One-Click Local ZIP Backup** (Markdown journals + CiteMem JSON + tasks + Keepsake metadata).

---

### 4. CiteMem Memory Inspector & Direct File Upload

<p align="center">
  <img src="docs/media/memory-drawer.png" alt="CiteMem Memory Inspector with Upload Files Directly to Memory dropzone, Subject Profiles, and quote-backed memories" width="100%" />
</p>

MayaKeeps separates application state (`mayakeeps.db`) from long-term memory (`mayakeeps_memory.db`, managed by **[CiteMem](https://github.com/madaxx01/citemem)**):

```mermaid
flowchart LR
    U[Chat / Voice / Uploaded Docs] --> DB[(mayakeeps.db<br/>sessions, tasks, attachments)]
    U --> CM[CiteMem Store<br/>mayakeeps_memory.db]
    CM --> EX[Incremental Extractor<br/>verbatim quote check]
    EX --> REV[Versioned Revisions<br/>asserted / verified / refuted]
    REV --> PROF[Derived Subject Profiles<br/>auto-invalidated on change]
    REV --> RET[Lexical or OpenAI Hybrid Retrieval]
    PROF --> PROMPT[Next Turn Prompt +<br/>Memory Inspector UI]
    RET --> PROMPT
    DB --> SB[Keepsake Scrapbook<br/>/scrapbook/]
```

- **Direct File Upload to Memory (`POST /memory/upload`):** Drop or select **PDF, DOCX, TXT, MD, CSV, or JSON** files directly in the Memory tab — MayaKeeps parses them in a memory-bounded subprocess, chunks them cleanly, ingests quote-backed sources into CiteMem, and syncs automatically.
- **Verify, Inspect History & Refute:** Click **Verify** to promote asserted facts, **History** to inspect `rev 1 → rev 2 → ...`, or **Forget / Refute** to record a correction and immediately mark dependent Subject Profiles `STALE`.

#### Try the CiteMem Workflow Yourself
1. Chat a couple turns in MayaKeeps (mention your city, a project, or a favorite routine) — or drop a `.txt`/`.md`/`.pdf` note into the Memory tab.
2. Click **Memory → Process Pending Now**.
3. Expand **History**, click **Verify** to run CiteMem's verification policy, or click **Forget / Refute** to watch the **Subject Profile** flip immediately from `FRESH` to `STALE`.

---

### 5. Keepsake Illustrated Scrapbook (`/scrapbook/`)

<p align="center">
  <img src="docs/media/sticker-calendar.png" alt="Keepsake Sticker Calendar — a full month of illustrated daily journal stickers" width="100%" />
  <br /><sub><strong>Keepsake Sticker Calendar</strong> — watch a whole month of journal entries come alive as daily illustrated stickers</sub>
</p>

<p align="center">
  <img src="docs/media/sticker-drawer.png" alt="Keepsake Sticker &amp; Snapshot Drawer — reusable library of AI-illustrated die-cut gouache stickers" width="100%" />
  <br /><sub><strong>Keepsake Sticker Drawer</strong> — reusable hand-illustrated die-cut sticker collection</sub>
</p>

- **Context-Filtered Multi-Provider & Subscription Support:** Supports **Gemini Subscription (Google Account)**, **xAI / Grok Subscription (xAI Account)**, **ChatGPT Plan**, **GitHub Copilot Subscription** (text analysis), plus **OpenAI**, **Gemini**, and **xAI** API keys with live connection verification and strict role separation — text-only models for **Journal Reading & Mood Analysis**, and image-generation models only (`gpt-image-1-mini`, `gpt-image-1`, `gemini-nano-banana-*`, `grok-2-image`, `gemini-sub-image`, `grok-sub-image`, `chatgpt-image`) for **Sticker Illustration**.
- **Built-In Spend Summary:** Displays estimated per-day / per-sticker costs (`included in plan` for subscriptions) and Today / All-Time spend right inside Keepsake's **AI Providers & Models** modal.

---

### 6. Bidirectional MCP Agent Bridge (`mayakeeps-mcp` & `POST /mcp`)

Connect MayaKeeps with **Claude Desktop**, **Claude Code**, **Cursor**, **VS Code / GitHub Copilot**, **Windsurf**, **Codex**, and external MCP tool servers via the open **Model Context Protocol (MCP)**:

- **Expose MayaKeeps as an MCP Server:** Run over stdio (`python -m mayakeeps.mcp_server` / `mayakeeps-mcp`) or loopback Streamable HTTP (`http://127.0.0.1:8765/mcp`). Defaults to **Read-Only** (`mayakeeps_search_memories`, `mayakeeps_get_profile`, `mayakeeps_list_tasks`, `mayakeeps_recent_journal`, plus MCP resources), with an explicit **Allow Write Tools** toggle (`mayakeeps_add_todo`, `mayakeeps_add_habit`, `mayakeeps_add_reminder`, `mayakeeps_log_note`).
- **Optional Bearer Token Auth & Audit Log:** Enable **Require Bearer Token** in the **Models → MCP Agent Bridge** panel (or set `MAYAKEEPS_MCP_TOKEN`) to protect `POST /mcp` with a rotatable local bearer token, and monitor inbound/outbound MCP tool calls in the live **Recent MCP Audit Log**.
- **Control External MCP Servers Safely:** Add any external stdio or HTTP MCP server—or use built-in one-click presets (**Filesystem**, **GitHub**, **Web Fetch**, **Notion**, **Obsidian**)—discover its tools, and let Maya call them through MayaKeeps' approval gate (`needs_approval=True`) with sanitized child environments.

---

## Customizing Maya's Persona

Switch personas live from the top bar in the Web App or the `⚡` panel in the Desktop Widget — no restart required. You can also edit [`persona/maya.md`](persona/maya.md) directly or point `MAYAKEEPS_PERSONA_PATH` at one of the included templates in [`persona/examples/`](persona/examples/):
- [`persona/examples/coach.md`](persona/examples/coach.md) — grounded accountability & habits coach
- [`persona/examples/thinking-partner.md`](persona/examples/thinking-partner.md) — direct intellectual sparring partner
- [`persona/examples/journal-minimal.md`](persona/examples/journal-minimal.md) — quiet, short-reply evening journal

---

## Troubleshooting Desktop Widget (Electron)

If `mayakeeps-widget` reports `Electron failed to install correctly`:

1. **npm blocked postinstall scripts (`allowScripts`):** Newer npm versions may skip Electron's `postinstall` binary download. Run the installer directly:
   ```bash
   cd desktop
   node node_modules/electron/install.js
   ```
2. **Incomplete extraction under newer Node.js versions (e.g. Node 26+ on macOS):** If `install.js` finishes without creating `desktop/node_modules/electron/path.txt` or `Electron Framework.framework`, extract the cached Electron zip with `unzip`:
   ```bash
   cd desktop/node_modules/electron
   rm -rf dist path.txt && mkdir -p dist
   unzip -q "$(find ~/Library/Caches/electron -name 'electron-v*.zip' | head -n 1)" -d dist
   printf 'Electron.app/Contents/MacOS/Electron' > path.txt
   ```

---

## Configuration

All environment variables are optional (see [`.env.example`](.env.example)):

| Variable | Default | Purpose |
|---|---|---|
| `OPENAI_API_KEY` | *(optional)* | Enables OpenAI API chat, Realtime Voice ("Dots"), Scrapbook stickers, and hybrid embeddings |
| `GEMINI_API_KEY` | *(optional)* | Enables Google Gemini provider and Gemini scrapbook illustration |
| `XAI_API_KEY` | *(optional)* | Enables xAI Grok models (`grok-4`, `grok-3`, `grok-2-image`) via `https://api.x.ai/v1` |
| `MAYAKEEPS_GOOGLE_OAUTH_CLIENT_ID` | *(optional)* | Google Cloud OAuth 2.0 Desktop Client ID for **Sign in with Google** (or use `gcloud auth application-default login` ADC) |
| `MAYAKEEPS_XAI_OAUTH_CLIENT_ID` | *(optional)* | xAI-issued OAuth 2.0 Client ID for **Sign in with xAI** (optional `MAYAKEEPS_XAI_OAUTH_ISSUER`, default `https://accounts.x.ai`) |
| `MAYAKEEPS_HOME_LOCATION` | *(unset)* | Default city for `weather_today` (e.g. `"Portland, Oregon"`) |
| `MAYAKEEPS_TIMEZONE` | *(system local)* | Explicit IANA timezone (e.g. `America/Los_Angeles`) |
| `MAYAKEEPS_WEB_TOKEN` | *(unset)* | Shared bearer token required to bind non-loopback (`MAYAKEEPS_HOST=0.0.0.0`) |
| `MAYAKEEPS_SEARXNG_URL` | *(unset)* | Optional self-hosted SearXNG URL (overrides zero-config DuckDuckGo search) |
| `MAYAKEEPS_EMBEDDING_PROVIDER` | `auto` | `auto` (OpenAI if key set, else lexical), `openai`, `ollama`, or `lexical` |
| `MAYAKEEPS_DATA_DIR` | project root | Directory for `mayakeeps.db`, `mayakeeps_memory.db`, and `scrapbook_data/` |
| `MAYAKEEPS_PERSONA_PATH` | `persona/maya.md` | Path to custom persona markdown (switchable live in the UI) |
| `MAYAKEEPS_WIDGET_HOTKEY` | `CommandOrControl+Shift+M` | Global keyboard shortcut to toggle the desktop widget chat drawer |
| `MAYAKEEPS_WIDGET_URL` | `http://127.0.0.1:8765` | Base URL the desktop widget connects to (overrides `MAYAKEEPS_HOST` / `MAYAKEEPS_PORT`) |

### Optional Local LLMs (Ollama / LM Studio)

```bash
pip install -e ".[local-llm]"
```

Select **Local** in the **Models** drawer (optionally set `OLLAMA_HOST` or `MAYAKEEPS_CHAT_OPENAI_URL`).

---

## Security, Privacy & Tests

- **Local-first & offline typography:** All journals, CiteMem memories, Keepsake data, UI fonts (`Spectral`, `Instrument Sans`, `Caveat`, `Fraunces`, `Lora`, `Plus Jakarta Sans`), and full-color emojis (`Noto Color Emoji`) are bundled and served locally — zero external font requests.
- **Hardened networking & Electron shell:** Loopback-only binding unless `MAYAKEEPS_WEB_TOKEN` is set; loopback-only Keepsake CORS; baseline HTTP security headers (`nosniff`, `SAMEORIGIN`, `no-referrer`); GZip compression; Electron `sandbox: true`, `contextIsolation: true`, `will-navigate` lock, and origin-scoped microphone permissions. See [SECURITY.md](SECURITY.md).
- **Credential security:** UI-saved tokens/keys use Windows DPAPI on Windows and `0o600` per-user files on macOS/Linux, and are never exported in ZIP backups.
- **Run tests (47 tests covering CiteMem, Web API, Keepsake, Cross-Platform OS checks, Security & Memory Leaks):**
  ```bash
  pip install -e ".[dev]"
  pytest -v
  ```

## License

Apache-2.0 — see [LICENSE](LICENSE). Built to showcase **[CiteMem](https://github.com/madaxx01/citemem)**.
