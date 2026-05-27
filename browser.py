"""
Custom Web Browser - Built with PyQt6 and QtWebEngine
"""

import sys
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout,
    QHBoxLayout, QLineEdit, QPushButton, QTabWidget,
    QMenuBar, QMenu, QStatusBar, QToolBar, QLabel,
    QMessageBox, QDialog, QFontDialog, QInputDialog
)
from PyQt6.QtWebEngineWidgets import QWebEngineView
from PyQt6.QtWebEngineCore import QWebEngineProfile, QWebEnginePage, QWebEngineSettings
from PyQt6.QtCore import QUrl, QTimer, Qt, pyqtSignal, QObject
from PyQt6.QtGui import QAction, QIcon, QKeySequence


# ============================================================================
# Custom WebView
# ============================================================================

class WebView(QWebEngineView):
    """Custom WebView with zoom and navigation support."""

    linkClicked = pyqtSignal(QUrl)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.zoom_factor = 1.0
        self._setup_view()

    def _setup_view(self):
        settings = self.settings()
        settings.setAttribute(QWebEngineSettings.WebAttribute.JavascriptEnabled, True)
        settings.setAttribute(QWebEngineSettings.WebAttribute.PluginsEnabled, False)
        settings.setAttribute(QWebEngineSettings.WebAttribute.LocalStorageEnabled, True)
        self.setZoomFactor(self.zoom_factor)

    def set_zoom(self, factor: float):
        self.zoom_factor = max(0.25, min(2.0, factor))
        self.setZoomFactor(self.zoom_factor)

    def zoom_in(self):
        self.set_zoom(self.zoom_factor + 0.1)

    def zoom_out(self):
        self.set_zoom(self.zoom_factor - 0.1)

    def reset_zoom(self):
        self.set_zoom(1.0)


# ============================================================================
# Browser Tab (contains WebView + title management)
# ============================================================================

class BrowserTab(QWidget):
    """Container for a browser tab with its own WebView."""

    title_changed = pyqtSignal(str)
    url_changed = pyqtSignal(str)
    load_started = pyqtSignal()
    load_finished = pyqtSignal(bool)
    icon_changed = pyqtSignal(object)

    def __init__(self, homepage: str, parent=None):
        super().__init__(parent)
        self.homepage = homepage
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        self.web_view = WebView()
        layout.addWidget(self.web_view)

        self.web_view.titleChanged.connect(self._on_title_changed)
        self.web_view.urlChanged.connect(self._on_url_changed)
        self.web_view.loadStarted.connect(self._on_load_started)
        self.web_view.loadFinished.connect(self._on_load_finished)
        self.web_view.iconChanged.connect(self._on_icon_changed)

    def _on_title_changed(self, title: str):
        self.title_changed.emit(title if title else "New Tab")

    def _on_url_changed(self, url: QUrl):
        self.url_changed.emit(url.toString())

    def _on_load_started(self):
        self.load_started.emit()

    def _on_load_finished(self, ok: bool):
        self.load_finished.emit(ok)

    def _on_icon_changed(self, icon):
        self.icon_changed.emit(icon)

    def load(self, url: str):
        qurl = QUrl.fromUserInput(url)
        self.web_view.setUrl(qurl)

    def navigate_back(self):
        if self.web_view.history().canGoBack():
            self.web_view.back()

    def navigate_forward(self):
        if self.web_view.history().canGoForward():
            self.web_view.forward()

    def refresh(self):
        self.web_view.reload()

    def stop(self):
        self.web_view.stop()

    def set_zoom(self, factor: float):
        self.web_view.set_zoom(factor)

    def get_zoom(self) -> float:
        return self.web_view.zoom_factor


# ============================================================================
# Main Browser Window
# ============================================================================

class BrowserWindow(QMainWindow):
    """Main browser window with tabbed interface."""

    def __init__(self):
        super().__init__()
        self.homepage = "https://www.google.com"
        self._setup_ui()
        self._create_menu()
        self._create_toolbar()
        self._create_statusbar()
        self._connect_signals()
        self._new_tab()

    def _setup_ui(self):
        self.setWindowTitle("Custom Browser")
        self.setGeometry(100, 100, 1200, 800)
        self.setStyleSheet(self._dark_stylesheet())

        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.main_layout = QVBoxLayout(self.central_widget)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.main_layout.setSpacing(0)

        self.tab_widget = QTabWidget()
        self.tab_widget.setDocumentMode(True)
        self.tab_widget.setTabsClosable(True)
        self.tab_widget.setMovable(True)
        self.tab_widget.setStyleSheet("""
            QTabWidget::pane { border: none; background: #1E1E1E; }
            QTabBar::tab {
                background: #252526;
                color: #808080;
                padding: 8px 12px;
                margin: 0 2px;
                border-radius: 4px;
            }
            QTabBar::tab:selected { background: #1E1E1E; color: #CCCCCC; }
            QTabBar::tab:hover:!selected { background: #3C3C3C; color: #CCCCCC; }
            QTabBar::close-button { image: none; }
            QTabBar::close-button:hover { background: #E51400; border-radius: 2px; }
        """)
        self.main_layout.addWidget(self.tab_widget)

        self.tab_widget.tabCloseRequested.connect(self._close_tab)
        self.tab_widget.currentChanged.connect(self._on_tab_changed)

    def _dark_stylesheet(self) -> str:
        return """
            QMainWindow { background: #1E1E1E; }
            QToolBar { background: #252526; border: none; padding: 4px; }
            QStatusBar { background: #252526; color: #808080; }
            QLineEdit {
                background: #3C3C3C;
                color: #CCCCCC;
                border: 1px solid #3C3C3C;
                border-radius: 4px;
                padding: 4px 8px;
                font-family: Consolas, monospace;
            }
            QLineEdit:focus { border: 1px solid #0078D4; }
            QPushButton {
                background: transparent;
                color: #CCCCCC;
                border: none;
                border-radius: 4px;
                padding: 6px;
                min-width: 32px;
                min-height: 32px;
            }
            QPushButton:hover { background: #3C3C3C; }
            QPushButton:pressed { background: #4C4C4C; }
            QPushButton:disabled { color: #505050; }
            QLabel { color: #CCCCCC; }
            QMenuBar { background: #252526; color: #CCCCCC; }
            QMenuBar::item:selected { background: #3C3C3C; }
            QMenu { background: #252526; color: #CCCCCC; border: 1px solid #3C3C3C; }
            QMenu::item:selected { background: #3C3C3C; }
            QMenu::separator { background: #3C3C3C; height: 1px; }
        """

    def _create_menu(self):
        menubar = self.menuBar()

        file_menu = menubar.addMenu("File")
        new_tab_action = QAction("New Tab", self)
        new_tab_action.setShortcut(QKeySequence("Ctrl+T"))
        new_tab_action.triggered.connect(self._new_tab)
        file_menu.addAction(new_tab_action)

        new_window_action = QAction("New Window", self)
        new_window_action.triggered.connect(self._new_window)
        file_menu.addAction(new_window_action)

        file_menu.addSeparator()
        close_tab_action = QAction("Close Tab", self)
        close_tab_action.setShortcut(QKeySequence("Ctrl+W"))
        close_tab_action.triggered.connect(self._close_current_tab)
        file_menu.addAction(close_tab_action)

        exit_action = QAction("Exit", self)
        exit_action.setShortcut(QKeySequence("Ctrl+Q"))
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)

        edit_menu = menubar.addMenu("Edit")
        copy_action = QAction("Copy", self)
        copy_action.setShortcut(QKeySequence("Ctrl+C"))
        copy_action.triggered.connect(self._copy)
        edit_menu.addAction(copy_action)

        paste_action = QAction("Paste", self)
        paste_action.setShortcut(QKeySequence("Ctrl+V"))
        paste_action.triggered.connect(self._paste)
        edit_menu.addAction(paste_action)

        select_all_action = QAction("Select All", self)
        select_all_action.setShortcut(QKeySequence("Ctrl+A"))
        select_all_action.triggered.connect(self._select_all)
        edit_menu.addAction(select_all_action)

        view_menu = menubar.addMenu("View")
        zoom_in_action = QAction("Zoom In", self)
        zoom_in_action.setShortcut(QKeySequence("Ctrl+="))
        zoom_in_action.triggered.connect(self._zoom_in)
        view_menu.addAction(zoom_in_action)

        zoom_out_action = QAction("Zoom Out", self)
        zoom_out_action.setShortcut(QKeySequence("Ctrl+-"))
        zoom_out_action.triggered.connect(self._zoom_out)
        view_menu.addAction(zoom_out_action)

        reset_zoom_action = QAction("Reset Zoom", self)
        reset_zoom_action.setShortcut(QKeySequence("Ctrl+0"))
        reset_zoom_action.triggered.connect(self._reset_zoom)
        view_menu.addAction(reset_zoom_action)

        view_menu.addSeparator()
        fullscreen_action = QAction("Toggle Fullscreen", self)
        fullscreen_action.setShortcut(QKeySequence("F11"))
        fullscreen_action.triggered.connect(self._toggle_fullscreen)
        view_menu.addAction(fullscreen_action)

        help_menu = menubar.addMenu("Help")
        about_action = QAction("About", self)
        about_action.triggered.connect(self._show_about)
        help_menu.addAction(about_action)

        shortcuts_action = QAction("Keyboard Shortcuts", self)
        shortcuts_action.triggered.connect(self._show_shortcuts)
        help_menu.addAction(shortcuts_action)

    def _create_toolbar(self):
        toolbar = QToolBar("Navigation")
        toolbar.setMovable(False)
        self.addToolBar(toolbar)

        self.btn_back = QPushButton("◀")
        self.btn_back.setToolTip("Back")
        self.btn_back.clicked.connect(self._navigate_back)
        toolbar.addWidget(self.btn_back)

        self.btn_forward = QPushButton("▶")
        self.btn_forward.setToolTip("Forward")
        self.btn_forward.clicked.connect(self._navigate_forward)
        toolbar.addWidget(self.btn_forward)

        self.btn_refresh = QPushButton("⟳")
        self.btn_refresh.setToolTip("Refresh")
        self.btn_refresh.clicked.connect(self._navigate_refresh)
        toolbar.addWidget(self.btn_refresh)

        self.btn_home = QPushButton("⌂")
        self.btn_home.setToolTip("Home")
        self.btn_home.clicked.connect(self._go_home)
        toolbar.addWidget(self.btn_home)

        toolbar.addSeparator()

        self.url_bar = QLineEdit()
        self.url_bar.setPlaceholderText("Enter URL or search...")
        self.url_bar.setMinimumWidth(500)
        self.url_bar.returnPressed.connect(self._url_bar_return)
        toolbar.addWidget(self.url_bar)

        self.btn_go = QPushButton("→")
        self.btn_go.setToolTip("Go")
        self.btn_go.clicked.connect(self._url_bar_return)
        toolbar.addWidget(self.btn_go)

        toolbar.addSeparator()

        self.btn_new_tab = QPushButton("+")
        self.btn_new_tab.setToolTip("New Tab")
        self.btn_new_tab.clicked.connect(self._new_tab)
        toolbar.addWidget(self.btn_new_tab)

    def _create_statusbar(self):
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_label = QLabel("New Tab")
        self.status_bar.addWidget(self.status_label, 1)
        self.zoom_label = QLabel("100%")
        self.status_bar.addPermanentWidget(self.zoom_label)

    def _connect_signals(self):
        pass

    def _new_tab(self):
        tab = BrowserTab(self.homepage)
        tab_index = self.tab_widget.addTab(tab, "New Tab")
        self.tab_widget.setCurrentIndex(tab_index)

        tab.title_changed.connect(lambda t: self._update_tab_title(tab_index, t))
        tab.url_changed.connect(lambda u: self._update_url_bar(u))
        tab.load_started.connect(self._on_load_started)
        tab.load_finished.connect(lambda ok: self._on_load_finished(ok, tab_index))
        tab.load_finished.connect(lambda ok: self._update_navigation_buttons())
        tab.icon_changed.connect(lambda icon: self._update_tab_icon(tab_index, icon))

    def _close_tab(self, index: int):
        if self.tab_widget.count() == 1:
            self._new_tab()
            self.tab_widget.removeTab(0)
        else:
            self.tab_widget.removeTab(index)
        QTimer.singleShot(0, self._update_navigation_buttons)

    def _close_current_tab(self):
        self._close_tab(self.tab_widget.currentIndex())

    def _new_window(self):
        window = BrowserWindow()
        window.show()

    def _on_tab_changed(self, index: int):
        if index >= 0:
            tab = self.tab_widget.widget(index)
            if tab:
                self.url_bar.setText("")
                self._update_navigation_buttons()
                self._update_zoom_display()

    def _update_tab_title(self, index: int, title: str):
        truncated = title[:150] + "..." if len(title) > 150 else title
        self.tab_widget.setTabText(index, truncated)
        self.status_label.setText(title)

    def _update_tab_icon(self, index: int, icon):
        if not icon.isNull():
            self.tab_widget.setTabIcon(index, icon)

    def _update_url_bar(self, url: str):
        if self.tab_widget.currentWidget():
            current_tab = self.tab_widget.currentWidget()
            if current_tab and current_tab.web_view.url().toString() == url:
                self.url_bar.setText(url)

    def _update_navigation_buttons(self):
        if self.tab_widget.currentWidget():
            tab = self.tab_widget.currentWidget()
            history = tab.web_view.page().history()
            self.btn_back.setEnabled(history.canGoBack())
            self.btn_forward.setEnabled(history.canGoForward())

    def _update_zoom_display(self):
        if self.tab_widget.currentWidget():
            zoom = int(self.tab_widget.currentWidget().get_zoom() * 100)
            self.zoom_label.setText(f"{zoom}%")

    def _url_bar_return(self):
        text = self.url_bar.text().strip()
        if not text:
            return
        if not ("://" in text or text.startswith("about:")):
            if "." in text and not " " in text:
                text = "https://" + text
            else:
                text = f"https://www.google.com/search?q={text}"
        self._load_url_in_current_tab(text)

    def _load_url_in_current_tab(self, url: str):
        if self.tab_widget.currentWidget():
            self.tab_widget.currentWidget().load(url)
            self.url_bar.setText(url)

    def _navigate_back(self):
        if self.tab_widget.currentWidget():
            self.tab_widget.currentWidget().navigate_back()

    def _navigate_forward(self):
        if self.tab_widget.currentWidget():
            self.tab_widget.currentWidget().navigate_forward()

    def _navigate_refresh(self):
        if self.tab_widget.currentWidget():
            self.tab_widget.currentWidget().refresh()

    def _go_home(self):
        self._load_url_in_current_tab(self.homepage)

    def _on_load_started(self):
        self.btn_refresh.setText("✕")
        self.btn_refresh.setToolTip("Stop")
        self.btn_refresh.clicked.disconnect()
        self.btn_refresh.clicked.connect(self._stop_loading)
        self.status_label.setText("Loading...")

    def _on_load_finished(self, ok: bool, tab_index: int):
        if self.tab_widget.currentIndex() == tab_index:
            self.btn_refresh.setText("⟳")
            self.btn_refresh.setToolTip("Refresh")
            self.btn_refresh.clicked.disconnect()
            self.btn_refresh.clicked.connect(self._navigate_refresh)
            if not ok:
                self.status_label.setText("Failed to load page")
            self._update_navigation_buttons()

    def _stop_loading(self):
        if self.tab_widget.currentWidget():
            self.tab_widget.currentWidget().stop()
            self.btn_refresh.setText("⟳")
            self.btn_refresh.setToolTip("Refresh")
            self.btn_refresh.clicked.disconnect()
            self.btn_refresh.clicked.connect(self._navigate_refresh)

    def _zoom_in(self):
        if self.tab_widget.currentWidget():
            self.tab_widget.currentWidget().zoom_in()
            self._update_zoom_display()

    def _zoom_out(self):
        if self.tab_widget.currentWidget():
            self.tab_widget.currentWidget().zoom_out()
            self._update_zoom_display()

    def _reset_zoom(self):
        if self.tab_widget.currentWidget():
            self.tab_widget.currentWidget().reset_zoom()
            self._update_zoom_display()

    def _copy(self):
        if self.url_bar.hasFocus():
            self.url_bar.copy()
        elif self.tab_widget.currentWidget():
            self.tab_widget.currentWidget().web_view.triggerPageAction(QWebEnginePage.Action.CopySelectedText)

    def _paste(self):
        if self.url_bar.hasFocus():
            self.url_bar.paste()
        elif self.tab_widget.currentWidget():
            self.tab_widget.currentWidget().web_view.triggerPageAction(QWebEnginePage.Action.Paste)

    def _select_all(self):
        if self.url_bar.hasFocus():
            self.url_bar.selectAll()
        elif self.tab_widget.currentWidget():
            self.tab_widget.currentWidget().web_view.triggerPageAction(QWebEnginePage.Action.SelectAll)

    def _toggle_fullscreen(self):
        if self.isFullScreen():
            self.showNormal()
        else:
            self.showFullScreen()

    def _show_about(self):
        QMessageBox.about(self, "About Custom Browser",
            "<b>Custom Browser</b><br><br>"
            "A lightweight web browser built with PyQt6 and QtWebEngine.<br><br>"
            "Version 1.0")

    def _show_shortcuts(self):
        shortcuts = """
        <b>Keyboard Shortcuts</b><br><br>
        Ctrl+T - New Tab<br>
        Ctrl+W - Close Tab<br>
        Ctrl+L - Focus URL Bar<br>
        Ctrl+Tab - Next Tab<br>
        Ctrl+Shift+Tab - Previous Tab<br>
        Ctrl++ - Zoom In<br>
        Ctrl+- - Zoom Out<br>
        Ctrl+0 - Reset Zoom<br>
        Alt+Left - Back<br>
        Alt+Right - Forward<br>
        F5 - Refresh<br>
        F11 - Toggle Fullscreen
        """
        QMessageBox.information(self, "Keyboard Shortcuts", shortcuts)


# ============================================================================
# Application Entry Point
# ============================================================================

def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Custom Browser")
    app.setOrganizationName("CustomBrowser")

    window = BrowserWindow()
    window.show()

    QTimer.singleShot(0, lambda: window._load_url_in_current_tab(window.homepage))

    sys.exit(app.exec())


if __name__ == "__main__":
    main()