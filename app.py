"""
Interview Coach Application
Uses Llama for AI interviewing, Whisper for speech-to-text, and TTS for voice responses
"""

import os
import json
import base64
import requests
from flask import Flask, render_template, request, jsonify, send_file
from werkzeug.utils import secure_filename
from gtts import gTTS
import tempfile
import logging
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
app.config['UPLOAD_FOLDER'] = tempfile.gettempdir()

# Configure Hugging Face API
HUGGINGFACE_API_KEY = os.getenv('HUGGINGFACE_API_KEY')
HF_API_URL_WHISPER = "https://api-inference.huggingface.co/models/openai/whisper-large-v3"
HF_API_URL_LLAMA = "https://api-inference.huggingface.co/models/meta-llama/Meta-Llama-3-8B-Instruct"

def query_hf_api(url, data=None, json_data=None, content_type=None):
    headers = {"Authorization": f"Bearer {HUGGINGFACE_API_KEY}"}
    if content_type:
        headers["Content-Type"] = content_type
    
    if json_data:
        response = requests.post(url, headers=headers, json=json_data)
    else:
        response = requests.post(url, headers=headers, data=data)
    return response.json()

# Interview questions database
INTERVIEW_QUESTIONS = {
    'technical': [
        "Tell me about your experience with Python programming.",
        "How do you approach debugging complex issues?",
        "Explain a challenging project you've worked on.",
        "What's your experience with version control systems?",
        "How do you stay updated with new technologies?"
    ],
    'behavioral': [
        "Describe a time when you had to work under pressure.",
        "Tell me about a conflict you had with a team member and how you resolved it.",
        "What motivates you in your work?",
        "Describe a situation where you had to learn something new quickly.",
        "How do you prioritize tasks when managing multiple deadlines?"
    ],
    'general': [
        "Tell me about yourself.",
        "Why are you interested in this position?",
        "What are your greatest strengths?",
        "What are your areas for improvement?",
        "Where do you see yourself in five years?"
    ]
}

# Store interview sessions
interview_sessions = {}


class InterviewCoach:
    """Main Interview Coach class handling all interview logic"""
    
    def __init__(self):
        self.current_question_index = 0
        self.interview_type = 'general'
        self.responses = []
    
    def start_interview(self, interview_type='general'):
        """Start a new interview session"""
        self.interview_type = interview_type
        self.current_question_index = 0
        self.responses = []
        return self.get_next_question()
    
    def get_next_question(self):
        """Get the next interview question"""
        questions = INTERVIEW_QUESTIONS.get(self.interview_type, INTERVIEW_QUESTIONS['general'])
        
        if self.current_question_index >= len(questions):
            return None
        
        question = questions[self.current_question_index]
        self.current_question_index += 1
        return question
    
    def evaluate_response(self, question, response):
        """Evaluate the user's response using Hugging Face (Llama 3)"""
        try:
            # Construct the prompt for Llama 3
            prompt = f"""<|begin_of_text|><|start_header_id|>system<|end_header_id|>

You are an expert interview coach. Evaluate the interview response and provide output in JSON format.
Your output must be a valid JSON object with the following keys: "score", "strengths", "improvements", "suggestions".
Do not include any markdown formatting (like ```json) or extra text. Just the raw JSON object.<|eot_id|><|start_header_id|>user<|end_header_id|>

Question: {question}

Candidate's Response: {response}

Evaluate this response and provide:
1. A score from 1-10
2. Key strengths
3. Areas for improvement
4. Specific suggestions

Format as JSON.<|eot_id|><|start_header_id|>assistant<|end_header_id|>"""

            logger.info("Sending evaluation request to Hugging Face...")
            
            payload = {
                "inputs": prompt,
                "parameters": {
                    "max_new_tokens": 500,
                    "temperature": 0.7,
                    "return_full_text": False
                }
            }
            
            hf_response = query_hf_api(HF_API_URL_LLAMA, json_data=payload)
            
            # Handle potential API errors
            if isinstance(hf_response, dict) and 'error' in hf_response:
                logger.error(f"Hugging Face API Error: {hf_response['error']}")
                raise Exception(f"API Error: {hf_response['error']}")
            
            # Helper to extract JSON from text if needed
            generated_text = hf_response[0]['generated_text'] if isinstance(hf_response, list) else hf_response.get('generated_text', '')
            generated_text = generated_text.strip()
            
            # Try to find JSON start/end if there's extra text
            try:
                # Basic cleanup if markdown blocks are present
                if "```json" in generated_text:
                    generated_text = generated_text.split("```json")[1].split("```")[0]
                elif "```" in generated_text:
                    generated_text = generated_text.split("```")[1].split("```")[0]
                    
                evaluation = json.loads(generated_text)
            except json.JSONDecodeError:
                logger.warning(f"Failed to parse JSON from: {generated_text}")
                # Fallback structure
                evaluation = {
                    "score": 5,
                    "strengths": ["Response received"],
                    "improvements": ["Could not parse detailed evaluation"],
                    "suggestions": generated_text[:200]
                }
            
            return evaluation
            
        except Exception as e:
            logger.error(f"Error evaluating response: {e}")
            return {
                "score": 5,
                "strengths": ["Response received"],
                "improvements": ["Unable to evaluate at this time"],
                "suggestions": "Keep practicing!"
            }
    
    def get_feedback_speech(self, evaluation):
        """Generate encouraging feedback based on evaluation"""
        score = evaluation.get('score', 5)
        
        if score >= 8:
            feedback = f"Excellent response! You scored {score} out of 10. "
        elif score >= 6:
            feedback = f"Good effort! You scored {score} out of 10. "
        else:
            feedback = f"Thanks for your response. You scored {score} out of 10. "
        
        feedback += "Let's move on to the next question."
        return feedback
    
    def generate_improved_answer(self, question, original_response):
        """Generate an improved version of the user's answer"""
        try:
            prompt = f"""<|begin_of_text|><|start_header_id|>system<|end_header_id|>

You are an expert interview coach. Given a candidate's response to an interview question, create an improved version that is more professional, compelling, and impactful for recruiters.

IMPORTANT: Return  ONLY a JSON object with these exact keys:
- "improved_answer": The enhanced version of the response
- "improvement_tips": A list of 3-4 specific improvements you made

Do not include markdown formatting. Just the raw JSON.<|eot_id|><|start_header_id|>user<|end_header_id|>

Question: {question}

Original Answer: {original_response}

Create an improved version that:
1. Uses professional language
2. Highlights key achievements and skills
3. Has better structure (STAR method if applicable)
4. Sounds more confident and clear
5. Maintains authenticity - don't change facts, just presentation

Return as JSON.<|eot_id|><|start_header_id|>assistant<|end_header_id|>"""

            logger.info("Generating improved answer...")
            
            payload = {
                "inputs": prompt,
                "parameters": {
                    "max_new_tokens": 600,
                    "temperature": 0.7,
                    "return_full_text": False
                }
            }
            
            hf_response = query_hf_api(HF_API_URL_LLAMA, json_data=payload)
            
            if isinstance(hf_response, dict) and 'error' in hf_response:
                logger.error(f"Hugging Face API Error: {hf_response['error']}")
                raise Exception(f"API Error: {hf_response['error']}")
            
            generated_text = hf_response[0]['generated_text'] if isinstance(hf_response, list) else hf_response.get('generated_text', '')
            generated_text = generated_text.strip()
            
            try:
                if "```json" in generated_text:
                    generated_text = generated_text.split("```json")[1].split("```")[0]
                elif "```" in generated_text:
                    generated_text = generated_text.split("```")[1].split("```")[0]
                    
                result = json.loads(generated_text)
                return result
            except json.JSONDecodeError:
                logger.warning(f"Failed to parse improved answer JSON: {generated_text[:200]}")
                return {
                    "improved_answer": f"Consider adding more specific examples and using the STAR method (Situation, Task, Action, Result) when answering: {original_response}",
                    "improvement_tips": [
                        "Add specific examples",
                        "Use the STAR method",
                        "Be more concise and structured"
                    ]
                }
                
        except Exception as e:
            logger.error(f"Error generating improved answer: {e}")
            return {
                "improved_answer": f"Enhanced version: {original_response}",
                "improvement_tips": [
                    "Keep practicing!",
                    "Focus on specific examples"
                ]
            }


def transcribe_audio(audio_file_path):
    """Transcribe audio using Hugging Face Whisper"""
    try:
        logger.info(f"Attempting to transcribe audio file: {audio_file_path}")
        
        # Check if file exists and log its size
        if not os.path.exists(audio_file_path):
            logger.error(f"Audio file does not exist: {audio_file_path}")
            return None
            
        file_size = os.path.getsize(audio_file_path)
        logger.info(f"Audio file size: {file_size} bytes")
        
        if file_size == 0:
            logger.error("Audio file is empty (0 bytes)")
            return None
        
        logger.info("Requesting transcription from Hugging Face Whisper...")
        
        with open(audio_file_path, "rb") as f:
            data = f.read()
            
        # Whisper API expects standard binary upload
        hf_response = query_hf_api(HF_API_URL_WHISPER, data=data)
        
        if 'text' in hf_response:
            transcript_text = hf_response['text'].strip()
            logger.info(f"Transcription successful: {transcript_text[:50] if len(transcript_text) > 50 else transcript_text}...")
            return transcript_text
        elif 'error' in hf_response:
            logger.error(f"Hugging Face API Error: {hf_response['error']}")
            return None
        else:
            logger.error(f"Unexpected response from HF: {hf_response}")
            return None
            
    except Exception as e:
        logger.error(f"Error transcribing audio: {type(e).__name__}: {str(e)}")
        import traceback
        logger.error(f"Full traceback: {traceback.format_exc()}")
        return None


def generate_speech(text, filename='response.mp3'):
    """Generate speech from text using gTTS"""
    try:
        tts = gTTS(text=text, lang='en', slow=False)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        tts.save(filepath)
        return filepath
    except Exception as e:
        logger.error(f"Error generating speech: {e}")
        return None


@app.route('/')
def index():
    """Serve the main application page"""
    return render_template('index.html')


@app.route('/api/start-interview', methods=['POST'])
def start_interview():
    """Start a new interview session"""
    data = request.json
    interview_type = data.get('type', 'general')
    
    session_id = datetime.now().strftime('%Y%m%d%H%M%S')
    coach = InterviewCoach()
    first_question = coach.start_interview(interview_type)
    
    interview_sessions[session_id] = coach
    
    # Generate speech for the first question
    audio_path = generate_speech(first_question, f'question_{session_id}.mp3')
    
    return jsonify({
        'session_id': session_id,
        'question': first_question,
        'audio_url': f'/api/audio/{session_id}/question',
        'question_number': 1,
        'total_questions': len(INTERVIEW_QUESTIONS[interview_type])
    })


@app.route('/api/submit-response', methods=['POST'])
def submit_response():
    """Handle audio response submission"""
    session_id = request.form.get('session_id')
    
    if session_id not in interview_sessions:
        return jsonify({'error': 'Invalid session'}), 400
    
    coach = interview_sessions[session_id]
    
    # Check if audio file was uploaded
    if 'audio' not in request.files:
        return jsonify({'error': 'No audio file provided'}), 400
    
    audio_file = request.files['audio']
    
    if audio_file.filename == '':
        return jsonify({'error': 'Empty filename'}), 400
    
    # Save audio file temporarily
    filename = secure_filename(f'response_{session_id}.webm')
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    audio_file.save(filepath)
    
    # Transcribe audio
    transcription = transcribe_audio(filepath)
    
    if not transcription:
        return jsonify({'error': 'Failed to transcribe audio'}), 500
    
    # Get current question (previous question that was asked)
    current_question = INTERVIEW_QUESTIONS[coach.interview_type][coach.current_question_index - 1]
    
    # Evaluate response
    evaluation = coach.evaluate_response(current_question, transcription)
    
    # Store response
    coach.responses.append({
        'question': current_question,
        'response': transcription,
        'evaluation': evaluation
    })
    
    # Get next question
    next_question = coach.get_next_question()
    
    if next_question:
        # Generate feedback and next question speech
        feedback = coach.get_feedback_speech(evaluation)
        full_speech = f"{feedback} {next_question}"
        audio_path = generate_speech(full_speech, f'feedback_{session_id}.mp3')
        
        return jsonify({
            'transcription': transcription,
            'evaluation': evaluation,
            'next_question': next_question,
            'audio_url': f'/api/audio/{session_id}/feedback',
            'question_number': coach.current_question_index + 1,
            'total_questions': len(INTERVIEW_QUESTIONS[coach.interview_type]),
            'completed': False
        })
    else:
        # Interview completed
        overall_score = sum(r['evaluation']['score'] for r in coach.responses) / len(coach.responses)
        
        completion_message = f"Congratulations! You've completed the interview. Your overall score is {overall_score:.1f} out of 10."
        audio_path = generate_speech(completion_message, f'completion_{session_id}.mp3')
        
        return jsonify({
            'transcription': transcription,
            'evaluation': evaluation,
            'completed': True,
            'overall_score': overall_score,
            'all_responses': coach.responses,
            'audio_url': f'/api/audio/{session_id}/completion',
            'completion_message': completion_message
        })


@app.route('/api/submit-text-response', methods=['POST'])
def submit_text_response():
    """Handle text response submission (without audio)"""
    session_id = request.form.get('session_id')
    text_response = request.form.get('text')
    
    if session_id not in interview_sessions:
        return jsonify({'error': 'Invalid session'}), 400
    
    if not text_response or not text_response.strip():
        return jsonify({'error': 'No text response provided'}), 400
    
    coach = interview_sessions[session_id]
    transcription = text_response.strip()
    
    # Get current question (previous question that was asked)
    current_question = INTERVIEW_QUESTIONS[coach.interview_type][coach.current_question_index - 1]
    
    # Evaluate response
    evaluation = coach.evaluate_response(current_question, transcription)
    
    # Generate improved answer suggestion
    improved_data = coach.generate_improved_answer(current_question, transcription)
    
    # Store response
    coach.responses.append({
        'question': current_question,
        'response': transcription,
        'evaluation': evaluation
    })
    
    # Get next question
    next_question = coach.get_next_question()
    
    if next_question:
        # Generate feedback and next question speech
        feedback = coach.get_feedback_speech(evaluation)
        full_speech = f"{feedback} {next_question}"
        audio_path = generate_speech(full_speech, f'feedback_{session_id}.mp3')
        
        return jsonify({
            'transcription': transcription,
            'evaluation': evaluation,
            'improved_answer': improved_data.get('improved_answer'),
            'improvement_tips': improved_data.get('improvement_tips', []),
            'next_question': next_question,
            'audio_url': f'/api/audio/{session_id}/feedback',
            'question_number': coach.current_question_index + 1,
            'total_questions': len(INTERVIEW_QUESTIONS[coach.interview_type]),
            'completed': False
        })
    else:
        # Interview completed
        overall_score = sum(r['evaluation']['score'] for r in coach.responses) / len(coach.responses)
        
        completion_message = f"Congratulations! You've completed the interview. Your overall score is {overall_score:.1f} out of 10."
        audio_path = generate_speech(completion_message, f'completion_{session_id}.mp3')
        
        return jsonify({
            'transcription': transcription,
            'evaluation': evaluation,
            'improved_answer': improved_data.get('improved_answer'),
            'improvement_tips': improved_data.get('improvement_tips', []),
            'completed': True,
            'overall_score': overall_score,
            'all_responses': coach.responses,
            'audio_url': f'/api/audio/{session_id}/completion',
            'completion_message': completion_message
        })


@app.route('/api/audio/<session_id>/<audio_type>')
def get_audio(session_id, audio_type):
    """Serve generated audio files"""
    filename = f'{audio_type}_{session_id}.mp3'
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    
    if os.path.exists(filepath):
        return send_file(filepath, mimetype='audio/mpeg')
    else:
        return jsonify({'error': 'Audio file not found'}), 404


@app.route('/api/session/<session_id>/results')
def get_session_results(session_id):
    """Get detailed results for a session"""
    if session_id not in interview_sessions:
        return jsonify({'error': 'Session not found'}), 404
    
    coach = interview_sessions[session_id]
    overall_score = sum(r['evaluation']['score'] for r in coach.responses) / len(coach.responses) if coach.responses else 0
    
    return jsonify({
        'session_id': session_id,
        'interview_type': coach.interview_type,
        'overall_score': overall_score,
        'responses': coach.responses,
        'total_questions': len(coach.responses)
    })


if __name__ == '__main__':
    print("=" * 50)
    print("Interview Coach Application Starting...")
    print("=" * 50)
    print("Make sure to set your HUGGINGFACE_API_KEY environment variable")
    print(f"Access the application at: http://localhost:{os.getenv('PORT', 5000)}")
    print("=" * 50)
    
    # Get port from environment variable (for Render) or default to 5000
    port = int(os.getenv('PORT', 5000))
    # Set debug=False for production, True for development
    debug = os.getenv('FLASK_ENV') == 'development'
    
    app.run(host='0.0.0.0', port=port, debug=debug)
