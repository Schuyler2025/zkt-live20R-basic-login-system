"""UI styling and theming for fingerprint login GUI."""

# Color Palette
PRIMARY_COLOR = "#2196F3"  # Blue
PRIMARY_DARK = "#1976D2"  # Dark blue
SUCCESS_COLOR = "#4CAF50"  # Green
ERROR_COLOR = "#f44336"  # Red
WARNING_COLOR = "#ff9800"  # Orange
BACKGROUND_COLOR = "#f5f5f5"  # Light gray
CARD_COLOR = "#ffffff"  # White
TEXT_COLOR = "#333333"  # Dark gray
TEXT_SECONDARY = "#666666"  # Medium gray
BORDER_COLOR = "#e0e0e0"  # Border gray


def get_application_stylesheet() -> str:
    """Return the global QSS stylesheet for the application."""
    return """
    QMainWindow {
        background-color: #f5f5f5;
    }
    
    QDialog {
        background-color: #ffffff;
    }
    
    QWidget {
        font-family: 'Segoe UI', Arial, sans-serif;
        font-size: 13px;
    }
    
    /* Buttons */
    QPushButton {
        background-color: #2196F3;
        color: white;
        border: none;
        border-radius: 4px;
        padding: 10px 20px;
        font-weight: bold;
        font-size: 13px;
        min-width: 100px;
        min-height: 35px;
    }

    QPushButton:hover {
        background-color: #1976D2;
        color: white;
    }

    QPushButton:pressed {
        background-color: #1565C0;
        color: white;
    }

    QPushButton:disabled {
        background-color: #BDBDBD;
        color: #424242;
    }

    QPushButton#secondary {
        background-color: transparent;
        color: #2196F3;
        border: 1px solid #2196F3;
        padding: 8px 16px;
    }

    QPushButton#secondary:hover {
        background-color: #E3F2FD;
        color: #1976D2;
    }
    
    QPushButton#link {
        background-color: transparent;
        color: #2196F3;
        border: none;
        padding: 0;
        font-weight: normal;
        text-decoration: underline;
    }
    
    QPushButton#link:hover {
        color: #1976D2;
        background-color: transparent;
    }
    
    QPushButton#danger {
        background-color: #f44336;
    }
    
    QPushButton#danger:hover {
        background-color: #d32f2f;
    }
    
    /* Input Fields */
    QLineEdit {
        border: 1px solid #e0e0e0;
        border-radius: 4px;
        padding: 10px 15px;
        background-color: white;
        min-width: 350px;
        font-size: 13px;
    }
    
    QLineEdit:focus {
        border: 2px solid #2196F3;
    }
    
    QLineEdit:error {
        border: 2px solid #f44336;
    }
    
    QLineEdit#register_input {
        padding: 10px 15px;
        height: 50px;
        font-size: 14px;
        min-width: 400px;
    }

    QLineEdit#login_input {
        padding: 0 15px;
        min-height: 44px;
        font-size: 13px;
    }
    
    /* Labels */
    QLabel {
        color: #333333;
    }
    
    QLabel#title {
        font-size: 24px;
        font-weight: bold;
        color: #333333;
    }
    
    QLabel#subtitle {
        font-size: 16px;
        color: #666666;
    }
    
    QLabel#error {
        color: #f44336;
        font-size: 12px;
    }
    
    QLabel#success {
        color: #4CAF50;
    }
    
    /* Sidebar */
    QFrame#sidebar {
        background-color: #263238;
        min-width: 200px;
        max-width: 200px;
    }
    
    QPushButton#sidebar_button {
        background-color: transparent;
        color: #B0BEC5;
        border: none;
        text-align: left;
        padding: 15px 20px;
        font-weight: normal;
    }
    
    QPushButton#sidebar_button:hover {
        background-color: #37474F;
        color: white;
    }
    
    QPushButton#sidebar_button:checked {
        background-color: #2196F3;
        color: white;
    }
    
    /* Tables */
    QTableWidget {
        background-color: white;
        border: 1px solid #e0e0e0;
        gridline-color: #e0e0e0;
    }
    
    QTableWidget::item {
        padding: 10px;
    }
    
    QHeaderView::section {
        background-color: #f5f5f5;
        padding: 10px;
        border: none;
        border-bottom: 2px solid #e0e0e0;
        font-weight: bold;
    }
    
    /* Progress Bar */
    QProgressBar {
        border: 1px solid #e0e0e0;
        border-radius: 4px;
        text-align: center;
    }
    
    QProgressBar::chunk {
        background-color: #2196F3;
        border-radius: 4px;
    }
    
    /* Cards */
    QFrame#card {
        background-color: white;
        border: 1px solid #e0e0e0;
        border-radius: 8px;
    }
    """


def get_password_strength_style(strength: str) -> str:
    """Return style for password strength indicator."""
    styles = {
        "weak": "color: #f44336; font-weight: bold;",
        "medium": "color: #ff9800; font-weight: bold;",
        "strong": "color: #4CAF50; font-weight: bold;",
    }
    return styles.get(strength, "")
