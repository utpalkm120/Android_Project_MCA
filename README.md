# Mobile-Translation-Application

A mobile translation app built with Kivy, `googletrans`, speech recognition, and text-to-speech. This is a conversion of the original PyQt desktop application.

## Setup

Use the project virtual environment in this repo. The app's microphone feature depends on `PyAudio`, and that package is installed in the local `.venv`.

```powershell
cd "D:\New folder (2)\KivyProject\Mobile-Translation-Application"
.\.venv\Scripts\Activate.ps1
python mobile_version\main.py
```

If you install dependencies again, use:

```powershell
python -m pip install -r requirements.txt
```

## VS Code

Open the `Mobile-Translation-Application` folder itself in VS Code and select the interpreter:

`.\.venv\Scripts\python.exe`

The workspace now includes `.vscode/settings.json` and `.vscode/launch.json` so Run/Debug uses the repo virtual environment instead of a system Python like 3.13.
