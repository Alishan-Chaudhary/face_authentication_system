# FaceAuth Local — Setup Guide

## Requirements
- Python 3.9 or newer
- An Anthropic API key (get one at https://console.anthropic.com)

---

## Setup (First Time Only)

### 1. Install dependencies
Open a terminal in this folder and run:

```bash
pip install -r requirements.txt
```

### 2. Set your Anthropic API key

**Windows (Command Prompt):**
```cmd
set ANTHROPIC_API_KEY=sk-ant-your-key-here
```

**Windows (PowerShell):**
```powershell
$env:ANTHROPIC_API_KEY="sk-ant-your-key-here"
```

**Mac / Linux:**
```bash
export ANTHROPIC_API_KEY=sk-ant-your-key-here
```

> Tip: Add this to your shell profile (~/.bashrc, ~/.zshrc) so you don't have to set it every time.

---

## Running the App

```bash
python app.py
```

Then open your browser and go to:
```
http://localhost:5000
```

---

## How to Use

### Register a User
1. Click the **Register** tab
2. Enter the person's name
3. Click **Capture Photo** 3–4 times (try slightly different angles)
4. Click **Save & Enroll**

### Authenticate
1. Click the **Authenticate** tab
2. Look at the camera
3. Click **Scan & Authenticate**
4. The system checks your face against all enrolled users

### Manage Users
- Click the **Admin** tab to see all enrolled users and delete them

---

## Tips for Best Accuracy
- Use bright, even front lighting (avoid backlit scenes)
- Look directly at the camera lens when authenticating
- Register 3–4 photos from slightly different angles
- If accuracy drops, delete the user and re-register with better lighting

---

## Data Storage
- User photos and names are stored in `users.json` in the same folder
- No data is sent to external servers except to the Anthropic API for face comparison
- Delete `users.json` to reset all enrolled users