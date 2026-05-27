# Custom Web Browser Specification

## 1. Project Overview

**Project Name:** CustomBrowser
**Type:** Desktop Application (Web Browser)
**Core Feature:** A lightweight web browser built with Python and PyQt6, using QtWebEngine (Chromium) for rendering.
**Target Users:** Users who want a simple, customizable browser for web viewing.

## 2. UI/UX Specification

### Layout Structure

**Window Model:**
- Single main window with tabbed interface
- Standard window frame with native controls (minimize, maximize, close)
- Modal dialogs for: Settings, About

**Major Layout Areas:**
```
┌─────────────────────────────────────────────────────────┐
│ [Menu Bar: File | Edit | View | Help]                   │
├─────────────────────────────────────────────────────────┤
│ [Toolbar: Back | Forward | Refresh | Home | URL Bar]     │
├─────────────────────────────────────────────────────────┤
│                                                         │
│                    Web Content Area                     │
│                  (QWebEngineView tabs)                  │
│                                                         │
├─────────────────────────────────────────────────────────┤
│ [Status Bar: Page title | Loading indicator | Zoom]     │
└─────────────────────────────────────────────────────────┘
```

### Visual Design

**Color Palette:**
- Primary Background: `#1E1E1E` (dark charcoal)
- Secondary Background: `#252526` (toolbar/address bar)
- Accent Color: `#0078D4` (Microsoft blue - links/buttons)
- Text Primary: `#CCCCCC` (light gray)
- Text Secondary: `#808080` (muted gray)
- Border Color: `#3C3C3C`
- Hover Highlight: `#3C3C3C`
- Error/Alert: `#E51400`

**Typography:**
- Font Family: `Segoe UI, Arial, sans-serif`
- URL Bar: `Consolas, monospace` - 13px
- Menu/Toolbar: `Segoe UI` - 10px
- Status Bar: `Segoe UI` - 9px

**Spacing System:**
- Toolbar height: 40px
- Menu bar height: 25px
- Status bar height: 24px
- Icon button size: 32x32px
- URL bar height: 30px
- Padding: 4px (small), 8px (medium), 12px (large)

**Visual Effects:**
- Button hover: subtle background highlight `#3C3C3C`
- URL bar focus: 1px accent border
- Tab hover: slight background change
- Loading progress bar at top of content area

### Components

**Menu Bar:**
- File: New Tab, New Window, Close Tab, Exit
- Edit: Copy, Paste, Select All
- View: Zoom In, Zoom Out, Reset Zoom, Toggle Fullscreen
- Help: About, Keyboard Shortcuts

**Toolbar Buttons:**
| Button | Icon | Action | States |
|--------|------|--------|--------|
| Back | ← | Navigate back | disabled if no history |
| Forward | → | Navigate forward | disabled if no forward history |
| Refresh | ⟳ | Reload current page | shows Stop while loading |
| Home | ⌂ | Navigate to homepage | always enabled |
| URL Bar | - | URL input + search | focus, filled, error |
| Go Button | → | Submit URL/search | always enabled |

**Tab Bar:**
- New tab button: `+`
- Each tab: Favicon + Title (truncated to 150px)
- Close button on tab hover: `×`
- Tab states: active (highlighted), inactive, hover

**Status Bar:**
- Left: Page title or "New Tab"
- Center: Loading progress (animated)
- Right: Zoom percentage dropdown

## 3. Functional Specification

### Core Features

**Tab Management:**
- Create new tabs (Ctrl+T, clicking + button)
- Close tabs (Ctrl+W, clicking ×)
- Switch between tabs (Ctrl+Tab, Ctrl+1-9)
- Each tab maintains independent navigation history

**Navigation:**
- URL bar accepts URLs and search queries
- Auto-prepend `https://` if no protocol specified
- Use default search engine for non-URL input (DuckDuckGo)
- Browser maintains navigation history per tab

**Homepage:**
- Configurable homepage (default: `https://duckduckgo.com`)
- Home button navigates to homepage

**Web Engine:**
- QtWebEngine (Chromium) for HTML/CSS/JS rendering
- Support for modern web standards
- JavaScript enabled by default
- Default user agent string

**Zoom:**
- Zoom range: 25% to 200%
- Zoom step: 10%
- Per-tab zoom level (persisted)

**Bookmarks (stretch goal):**
- Add/remove bookmarks via menu
- Bookmark toolbar (optional)

### User Interactions and Flows

**Startup Flow:**
1. Application launches with one empty tab
2. Homepage loads in the active tab

**Navigation Flow:**
1. User types URL or search query in URL bar
2. User presses Enter or clicks Go
3. Loading indicator appears in status bar
4. Page renders when loaded
5. URL bar updates to show actual URL

**New Tab Flow:**
1. User clicks + or presses Ctrl+T
2. New empty tab appears
3. URL bar clears, homepage loads

### Data Flow & Processing

**Key Classes:**
```
BrowserApp
├── MainWindow
│   ├── MenuBar
│   ├── Toolbar
│   │   ├── NavigationBar (Back, Forward, Refresh, Home)
│   │   └── URLBar (QLineEdit + Go button)
│   ├── TabWidget (QTabWidget)
│   │   └── WebView (QWebEngineView) [per tab]
│   └── StatusBar
└── BrowserSettings (QSettings)

WebView extends QWebEngineView
├── Custom pageless navigation
├── URL request handling
└── Zoom management
```

**Settings Storage:**
- QSettings for persisting: homepage URL, last session tabs, zoom levels

### Edge Cases

- **Invalid URL:** Show error page or redirect to search
- **Network Error:** Show "Unable to connect" page
- **Empty URL submit:** Do nothing
- **Last tab close:** Create new empty tab (don't close app)
- **Very long page titles:** Truncate with ellipsis
- **Javascript errors:** Log to console, don't crash

## 4. Acceptance Criteria

### Functional Checkpoints

- [ ] Application launches without errors
- [ ] Homepage loads on startup
- [ ] Can navigate to any URL
- [ ] Back/Forward navigation works
- [ ] Page refresh works
- [ ] Can create multiple tabs
- [ ] Can close tabs (at least 1 remains)
- [ ] Tab switching works
- [ ] Zoom controls work
- [ ] Menu items function correctly
- [ ] URL bar handles both URLs and search queries
- [ ] Keyboard shortcuts work (Ctrl+T, Ctrl+W, Ctrl+L)

### Visual Checkpoints

- [ ] Dark theme applied correctly
- [ ] All icons/buttons visible
- [ ] Tab bar displays correctly with multiple tabs
- [ ] Status bar shows loading state
- [ ] Hover states work on buttons
- [ ] Window minimize/maximize/close work