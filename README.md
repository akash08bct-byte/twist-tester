# Twist Tester — Desktop UI Starter Project

An offline desktop application for setting up and reviewing manual and automatic twist tests.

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
│       ├── calculations.js  # Unit conversion and basic statistics
│       └── calculations.test.js # Optional Node.js maths tests
├── templates/
│   └── index.html           # Login, home and test screens
├── .gitignore
├── app.py                   # Python application entry point
├── path.py                  # Central project paths
├── requirements.txt
└── README.md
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
Review the test parameters in the Home sidebar and choose **Confirm Parameters**. Confirmation locks the fields. Choose **Edit** to change them and confirm again.
**New** clears the inputs and restores the default dropdown choices while keeping readings.
Select a reading and choose **Reset** to clear only its measurements. The test number and machine remain. Select Manual Mode or Automatic Mode,
then choose **START** to open the test with the confirmed settings locked.

### Manual and Automatic modes

Manual mode keeps the five sample rows and appends each value in the selected
unit. Press Enter or choose Add reading. Undo last only affects the current run.
Automatic mode displays the five fixed samples and their statistics.

After **Stop**, choose **Start** to continue with the same mode and settings,
or **Home** to change settings and select a mode again. Manual readings remain
available on Home and in Manual Mode until logout or application exit.

## 4. How the code works

`app.py`: starts QApplication, defines MainWindow, loads templates/index.html in QWebEngineView, and registers the Python bridge. The window does not control equipment.

`classes/bridge.py`: contains the Bridge QObject registered using QWebChannel. Its demo login method is called from app.js and its machine connection status is always false in this UI-only prototype. No actual hardware commands are implemented.

`path.py`: resolves absolute file paths relative to the project directory, so the
application can open its HTML file regardless of the current working directory.

`templates/index.html`: defines all screens. The hidden attribute controls which screen is
visible. Both test modes disable parameter editing.

The stylesheet controls the layout. The app.js script handles login and navigation.
Manual entries are displayed without conversion or rounding.

## 5. Optional tests


Node.js is needed ONLY for the optional maths test:

```powershell
node static/js/calculations.test.js
```
