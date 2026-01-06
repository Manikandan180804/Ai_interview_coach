# 🎤 Interview Coach - Quick Start Guide

## ✅ Setup Complete!

Your Interview Coach application is ready to use. Here's what has been set up:

### 📦 Installed Components
- ✅ Virtual environment created (`venv/`)
- ✅ All dependencies installed (Flask, OpenAI, gTTS, etc.)
- ✅ Environment configuration file (`.env`)
- ✅ Convenience scripts (`setup.bat`, `run.bat`)

---

## 🚀 How to Run

### Step 1: Add Your OpenAI API Key

1. Open the `.env` file in the project directory
2. Replace the empty `OPENAI_API_KEY=` with your actual key:
   ```
   OPENAI_API_KEY=sk-your-actual-api-key-here
   ```
3. Get your API key from: https://platform.openai.com/api-keys
4. Save the file

### Step 2: Launch the Application

**Option A: Using the convenience script**
```bash
.\run.bat
```

**Option B: Manual launch**
```bash
.\venv\Scripts\python.exe app.py
```

### Step 3: Open in Browser

Navigate to: **http://localhost:5000**

---

## 🎯 Using the Interview Coach

1. **Select Interview Type**: Choose General, Technical, or Behavioral
2. **Start Interview**: Click the "Start Interview" button
3. **Listen**: The AI will speak the question aloud
4. **Answer**: Click the microphone button and speak your response
5. **Get Feedback**: Receive instant evaluation with scores and suggestions
6. **Continue**: Answer all questions to complete the interview
7. **Review**: See your overall performance and detailed breakdown

---

## 🔑 Important Notes

### API Key Required
- The application requires an **OpenAI API key** for Whisper speech-to-text
- Without a valid API key, audio transcription will not work
- Get your key at: https://platform.openai.com/api-keys

### Microphone Permissions
- Your browser will ask for microphone access
- Click "Allow" to enable voice recording
- Make sure your system microphone is working

### Browser Compatibility
- Works best in **Chrome**, **Edge**, or **Firefox**
- Requires HTTPS for microphone access (or localhost for development)

---

## 📁 Project Files

```
interview-coach/
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── .env                   # Your API configuration
├── setup.bat             # One-time setup script
├── run.bat               # Launch script
├── README.md             # Full documentation
├── templates/
│   └── index.html        # Web interface
└── static/
    ├── style.css         # Styling
    └── script.js         # JavaScript logic
```

---

## 🛠️ Troubleshooting

**"OpenAI API key not set" error?**
- Make sure you've added your API key to the `.env` file
- Restart the application after adding the key

**Microphone not working?**
- Check browser permissions
- Ensure microphone is connected and enabled
- Try refreshing the page

**Dependencies not found?**
- Make sure you're using the virtual environment
- Run: `.\venv\Scripts\pip.exe install -r requirements.txt`

---

## 🎉 You're All Set!

Run `.\run.bat` and start practicing your interviews! 🚀
