# ClipFive Architecture & Design

## Architecture

ClipFive is a single-process Streamlit application. Uploaded bytes are written to a temporary session directory, `ffprobe` reads duration, and `ffmpeg` creates sequential five-minute MP4 outputs. Stream copy is attempted first to preserve quality and speed; a libx264/AAC fallback handles files that cannot be cut safely with stream copy. Generated parts are held in the active Streamlit session for download, and Python's `zipfile` creates the archive in memory.

Runtime dependencies are Python, Streamlit and the system packages FFmpeg/FFprobe. The project is intentionally stateless and does not require a database, login or external API.

## Design

### Movement

Dark-mode command-center utility: compact, high-contrast, calm and operational.

### Core principles

1. One obvious primary action.
2. Progress is visible and honest.
3. Dense results remain scannable.
4. Technical detail appears only when it helps recovery.

### Color philosophy

Midnight navy creates a focused editing workspace; electric periwinkle highlights the next action and completed state; cool grey-blue copy keeps long sessions comfortable.

### Layout paradigm

A left rail for instructions and a broad working canvas for upload, processing and results. The result list is vertical rather than a dashboard grid, so filenames and download actions remain legible.

### Signature elements

- A small uppercase "FAST · PRIVATE · 5-MINUTE CUTS" eyebrow.
- Pill-shaped duration badge.
- Numbered result rows with a distinct part index.

### Interaction philosophy

The interface keeps the workflow linear: choose a file, press Split Video, watch the progress, then download. Errors are placed beside the action that caused them and use plain Burmese language.

### Animation

Use Streamlit's native progress and status changes only. Avoid decorative motion so long-running processing feels dependable.

### Typography system

Streamlit's system sans stack provides broad Burmese and Latin coverage. Large, tight display text establishes hierarchy; compact metadata uses cool muted text.

### Brand essence

A private-feeling, no-fuss cutter for turning long videos into ready-to-share five-minute clips. Personality: focused, practical, reassuring.

### Brand voice

Direct and helpful. Example lines: "Video ကို အပိုင်းခွဲပါ။" and "အပိုင်းများ အဆင်သင့်ဖြစ်ပါပြီ။"

### Wordmark & logo

The mark is a minimal scissors glyph paired with the ClipFive wordmark; the scissors communicates cutting while the five-minute promise stays explicit in the supporting copy.

### Signature brand color

Electric periwinkle `#8FA8FF`.
