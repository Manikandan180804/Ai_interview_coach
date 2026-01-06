from dotenv import load_dotenv
import os
from groq import Groq

load_dotenv()

api_key = os.getenv('GROQ_API_KEY')
print(f"API Key: {api_key[:20]}..." if api_key else "NO API KEY")

client = Groq(api_key=api_key)

# Test with a simple file
test_file = os.path.join(os.getenv('TEMP'), 'response_20260102195725.webm')
print(f"Test file: {test_file}")
print(f"File exists: {os.path.exists(test_file)}")

if os.path.exists(test_file):
    print(f"File size: {os.path.getsize(test_file)} bytes")
    try:
        with open(test_file, 'rb') as audio_file:
            transcription = client.audio.transcriptions.create(
                file=(test_file, audio_file.read()),
                model="whisper-large-v3",
                language="en"
            )
        print(f"Success! Transcription: {transcription.text}")
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
else:
    print("Test file not found. Please record an answer first.")
