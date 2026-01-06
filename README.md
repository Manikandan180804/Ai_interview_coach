# 🎤 AI Interview Coach

An intelligent interview practice application powered by **Llama LLM**, **OpenAI Whisper** (Speech-to-Text), and **Text-to-Speech** technology.

## 🌟 Features

- **Voice Interaction**: Speak your answers naturally using your microphone
- **AI-Powered Coaching**: Get intelligent feedback on your responses
- **Multiple Interview Types**: Practice general, technical, or behavioral interviews
- **Real-time Transcription**: See your spoken answers transcribed instantly
- **Detailed Feedback**: Receive scores, strengths, improvements, and suggestions
- **Beautiful UI**: Modern, responsive interface with smooth animations
- **Session Tracking**: Review your performance across all questions

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- OpenAI API key (for Whisper transcription)
- Microphone access

### Installation

1. **Navigate to the project folder**
   ```bash
   cd interview-coach
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   ```

3. **Activate the virtual environment**
   - Windows:
     ```bash
     venv\Scripts\activate
     ```
   - macOS/Linux:
     ```bash
     source venv/bin/activate
     ```

4. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

5. **Set up environment variables**
   - Copy `.env.example` to `.env`
   - Add your OpenAI API key:
     ```
     OPENAI_API_KEY=sk-your-actual-key-here
     ```

6. **Run the application**
   ```bash
   python app.py
   ```

7. **Open your browser**
   Navigate to: `http://localhost:5000`

## 🎯 How to Use

1. **Select Interview Type**: Choose between General, Technical, or Behavioral interviews
2. **Start Interview**: Click "Start Interview" to begin
3. **Listen to Question**: The AI coach will speak the question
4. **Record Your Answer**: Click the microphone button and speak your response
5. **Get Feedback**: Receive instant evaluation with scores and suggestions
6. **Continue**: Answer all questions to complete the interview
7. **Review Results**: See your overall performance and detailed breakdown

## 🛠️ Technology Stack

- **Backend**: Flask (Python web framework)
- **Speech-to-Text**: OpenAI Whisper API
- **Text-to-Speech**: Google Text-to-Speech (gTTS)
- **AI Evaluation**: Currently simulated (ready for Llama integration)
- **Frontend**: HTML5, CSS3, Vanilla JavaScript
- **Audio**: Web Audio API, MediaRecorder API

## 🔧 Configuration

### Using Local Llama (Optional)

To use a local Llama model via Ollama:

1. Install Ollama from https://ollama.ai
2. Pull a Llama model:
   ```bash
   ollama pull llama2
   ```
3. Update `app.py` to use Ollama endpoint for evaluation

### Customizing Questions

Edit the `INTERVIEW_QUESTIONS` dictionary in `app.py` to add or modify questions:

```python
INTERVIEW_QUESTIONS = {
    'technical': [
        "Your custom technical question here...",
        # Add more questions
    ],
    # Other categories...
}
```

## 📁 Project Structure

```
interview-coach/
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── .env.example          # Environment variables template
├── README.md             # This file
├── templates/
│   └── index.html        # Main HTML interface
└── static/
    ├── style.css         # Styles and animations
    └── script.js         # Client-side JavaScript
```

## 🎨 Features Breakdown

### Speech Recognition
- Uses OpenAI's Whisper API for accurate transcription
- Supports multiple audio formats
- Real-time processing

### AI Evaluation
- Analyzes responses for clarity and content
- Provides numerical scores (1-10)
- Identifies strengths and improvement areas
- Offers actionable suggestions

### Text-to-Speech
- Natural-sounding voice synthesis
- Automatic playback of questions and feedback
- Smooth audio transitions

### User Experience
- Glassmorphism design with dark mode
- Smooth animations and transitions
- Progress tracking
- Responsive layout for all devices

## 🔒 Privacy & Security

- Audio recordings are processed temporarily and not stored permanently
- Session data is kept in memory only
- API keys should be kept secure and never committed to version control

## 🐛 Troubleshooting

**Microphone not working?**
- Ensure browser has microphone permissions
- Check system microphone settings
- Try using HTTPS (required by some browsers)

**API errors?**
- Verify OpenAI API key is correct
- Check internet connection
- Ensure API key has sufficient credits

**Audio playback issues?**
- Check browser audio permissions
- Verify gTTS is installed correctly
- Try a different browser

## 📝 License

This project is open source and available for educational purposes.

## 🤝 Contributing

Contributions are welcome! Feel free to submit issues or pull requests.

## 📧 Support

For questions or issues, please open a GitHub issue.

---

**Happy Interviewing! 🎤✨**
