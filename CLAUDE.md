# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Custom web browser built with PyQt6 and QtWebEngine (Chromium). Single-file implementation in `browser.py` (~490 lines).

## Running the Application

```bash
pip install -r requirements.txt
python browser.py
```

Or use `run.bat`.

## Architecture

**Three main classes in browser.py:**

1. **WebView** (QWebEngineView) - Handles rendering, zoom, and emits linkClicked signal
2. **BrowserTab** (QWidget) - Container holding a WebView; manages per-tab state (zoom, history); emits signals for title/url/load changes
3. **BrowserWindow** (QMainWindow) - Main window with tab management, toolbar, menu bar, status bar

**Communication pattern:** BrowserTab signals → BrowserWindow slots. The window subscribes to tab signals to update global UI (tab titles, URL bar, navigation buttons).

**Key behaviors:**
- Refresh button dynamically becomes Stop button during page load
- Navigation buttons (back/forward) update on tab change and after page load
- Zoom is per-tab via BrowserTab's WebView

## Design Reference

SPEC.md contains full UI/UX specification including color palette, typography, and acceptance criteria. Dark theme using `#1E1E1E` base with `#0078D4` accent.