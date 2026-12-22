# Twist Tester — Desktop UI Starter Project

A simple offline desktop application for the Twist Tester project. It follows the
requested login → home START/STOP → Manual/Automatic selection → dashboard flow.
The visual design uses navy, white, pale grey, green and red. No external assets are needed.

## 1. Project structure

```
twist-tester/
├── classes/
│   └── bridge.py            # Python/JavaScript QWebChannel bridge
├── static/
│   ├── css/
│   │   └── style.css        # Application styling
│   └── js/
│       ├── app.js           # Login, navigation, buttons and mode selection
│       └── calculations.js  # Unit conversion and basic statistics
├── templates/
│   └── index.html           # Login, home, mode dialog and test screens
├── .gitignore
├── app.py                   # Python application entry point
├── path.py                  # Central project paths
├── requirements.txt
├── README.md
└── tests/
    ├── calculations.test.js # Optional Node.js maths tests
    └── ui_test.py           # Optional Chromium/Playwright UI smoke test
```

## 2. Setup on Windows 11 (Python 3.10)

Extract the ZIP, open the extracted `twist-tester` folder in VS Code, and open
Terminal → New Terminal. The current folder must contain app.py.

Run the following PowerShell commands:

```powershell
py -3.10 --version
py -3.10 -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python app.py
```

If activation is blocked by your PowerShell policy, do not change system security
settings. You can use the virtual environment's Python directly:

```powershell
.\venv\Scripts\python.exe -m pip install -r requirements.txt
.\venv\Scripts\python.exe app.py
```

Alternatively, in Command Prompt (cmd.exe) activate with `venv\Scripts\activate.bat`.
No Node.js, server, internet connection after package installation, PLC or database is required.

Demo credentials:
- Username: **admin**
- Password: **admin123**

This is demo authentication. The desktop app checks credentials in classes/bridge.py via QWebChannel; the browser-only preview uses a JavaScript fallback. It is NOT production authentication.

## 3. Application screens and flow

### Login
Username, password, show/hide password, Login. Wrong credentials show an error.

### Home
START opens the mode selection dialog containing Manual and Automatic buttons.
STOP changes the UI status to Stopped. Logout returns to the login page.

### Manual and Automatic modes

Manual mode keeps the five sample rows and appends the exact entered value in the selected unit. Press Enter or choose
Add reading to record it. Undo last removes the latest recorded row.
Home shows the recorded rows until logout or application exit. Changes to
parameters apply to subsequent readings. Automatic mode shows fixed samples.

## 4. How the code works

`app.py`: starts QApplication, defines MainWindow, loads templates/index.html in QWebEngineView, and registers the Python bridge. The window does not control equipment.

`classes/bridge.py`: contains the Bridge QObject registered using QWebChannel. Its demo login method is called from app.js and its machine connection status is always false in this UI-only prototype. No actual hardware commands are implemented.

`path.py`: resolves absolute file paths relative to the project directory, so the
application can open its HTML file regardless of the current working directory.

`templates/index.html`: defines all screens. The hidden attribute controls which screen is
visible. Automatic mode disables parameter editing.

The stylesheet controls the layout. The app.js script handles login and navigation.
Manual entries are displayed without conversion or rounding.

## 5. Optional tests


Node.js is needed ONLY for the optional maths test:

```powershell
node tests/calculations.test.js
```

The browser UI can also be opened directly with templates/index.html when testing.
The optional end-to-end script requires Python Playwright and Chromium:

```powershell
python -m pip install playwright
python -m playwright install chromium
python tests/ui_test.py
```

The UI test checks login, manual entry, undo, fixed automatic readings and logout.
