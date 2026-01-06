// Interview Coach Application - Client-side JavaScript

let selectedType = null;
let sessionId = null;
let pendingNextQuestion = null; // Store next question data for manual navigation

// Go to Home - Reset and show interview type selection
function goHome() {
    if (sessionId && !confirm('Are you sure you want to leave? Your progress will be lost.')) {
        return;
    }

    sessionId = null;
    selectedType = null;
    pendingNextQuestion = null;

    // Hide all sections except setup
    document.getElementById('interview-session').classList.add('hidden');
    document.getElementById('results-section').classList.add('hidden');
    document.getElementById('interview-setup').classList.remove('hidden');

    // Reset type buttons
    document.querySelectorAll('.type-btn').forEach(btn => {
        btn.classList.remove('selected');
    });

    document.getElementById('start-btn').disabled = true;

    // Reset other UI elements
    document.getElementById('transcription-box').classList.add('hidden');
    document.getElementById('evaluation-box').classList.add('hidden');
    document.getElementById('improved-answer-box').classList.add('hidden');
    document.getElementById('navigation-controls').classList.add('hidden');
    document.getElementById('text-response').value = '';

    // Stop any playing audio
    const audio = document.getElementById('question-audio');
    audio.pause();
    audio.currentTime = 0;
    document.getElementById('sound-waves').classList.remove('active');
}

// Proceed to next question (manual navigation)
function proceedToNextQuestion() {
    if (pendingNextQuestion) {
        if (pendingNextQuestion.isLast) {
            showResults(pendingNextQuestion.data);
        } else {
            updateQuestion(pendingNextQuestion);
        }
        document.getElementById('navigation-controls').classList.add('hidden');
        document.getElementById('improved-answer-box').classList.add('hidden');

        // Reset next question button text just in case
        document.getElementById('next-question-btn').innerHTML = `
            Next Question
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <line x1="5" y1="12" x2="19" y2="12" />
                <polyline points="12 5 19 12 12 19" />
            </svg>
        `;

        pendingNextQuestion = null;
    }
}

// Submit text response
async function submitTextResponse() {
    const textResponse = document.getElementById('text-response').value.trim();

    if (!textResponse) {
        alert('Please type your answer before submitting.');
        return;
    }

    if (!sessionId) {
        alert('No active session. Please start an interview first.');
        return;
    }

    try {
        const formData = new FormData();
        formData.append('text', textResponse);
        formData.append('session_id', sessionId);

        const response = await fetch('/api/submit-text-response', {
            method: 'POST',
            body: formData
        });

        const data = await response.json();

        if (response.ok) {
            // Clear textarea
            document.getElementById('text-response').value = '';

            // Display transcription (the text they typed)
            document.getElementById('transcription-text').textContent = data.transcription;
            document.getElementById('transcription-box').classList.remove('hidden');

            // Display evaluation
            displayEvaluation(data.evaluation);

            // Display improved answer if available
            if (data.improved_answer) {
                displayImprovedAnswer(data.improved_answer, data.improvement_tips);
            }

            if (data.completed) {
                // Play completion audio
                playAudio(data.audio_url);

                // Show navigation to results
                document.getElementById('navigation-controls').classList.remove('hidden');
                document.getElementById('next-question-btn').innerHTML = `
                    Finish Interview
                    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                        <polyline points="20 6 9 17 4 12" />
                    </svg>
                `;

                pendingNextQuestion = { isLast: true, data: data };
            } else {
                // Play feedback and prepare next question
                playAudio(data.audio_url);

                // Store next question data for manual navigation
                pendingNextQuestion = data;

                // Show navigation controls
                document.getElementById('navigation-controls').classList.remove('hidden');
            }
        } else {
            alert('Error submitting response: ' + data.error);
        }
    } catch (error) {
        console.error('Error:', error);
        alert('Failed to submit response. Please try again.');
    }
}


// Select interview type
function selectType(type) {
    selectedType = type;

    // Update UI
    document.querySelectorAll('.type-btn').forEach(btn => {
        btn.classList.remove('selected');
    });
    document.querySelector(`[data-type="${type}"]`).classList.add('selected');

    // Enable start button
    document.getElementById('start-btn').disabled = false;
}

// Start interview session
async function startInterview() {
    if (!selectedType) {
        alert('Please select an interview type first');
        return;
    }

    try {
        const response = await fetch('/api/start-interview', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ type: selectedType })
        });

        const data = await response.json();

        if (response.ok) {
            sessionId = data.session_id;

            // Hide setup, show session
            document.getElementById('interview-setup').classList.add('hidden');
            document.getElementById('interview-session').classList.remove('hidden');

            // Update question display
            updateQuestion(data);

            // Play question audio
            playAudio(data.audio_url);
        } else {
            alert('Error starting interview: ' + data.error);
        }
    } catch (error) {
        console.error('Error:', error);
        alert('Failed to start interview. Please check your internet connection.');
    }
}

// Update question display
function updateQuestion(data) {
    document.getElementById('question-text').textContent = data.question;
    document.getElementById('question-counter').textContent =
        `Question ${data.question_number} of ${data.total_questions}`;

    // Update progress bar
    const progress = (data.question_number / data.total_questions) * 100;
    document.getElementById('progress').style.width = `${progress}%`;

    // Reset evaluation, transcription, and improved answer
    document.getElementById('transcription-box').classList.add('hidden');
    document.getElementById('evaluation-box').classList.add('hidden');
    document.getElementById('improved-answer-box').classList.add('hidden');
}


// Display improved answer suggestion
function displayImprovedAnswer(improvedAnswer, improvementTips) {
    document.getElementById('improved-answer-text').textContent = improvedAnswer;

    // Display improvement tips
    const tipsList = document.getElementById('improvement-tips-list');
    tipsList.innerHTML = '';
    improvementTips.forEach(tip => {
        const li = document.createElement('li');
        li.textContent = tip;
        tipsList.appendChild(li);
    });

    // Show improved answer box
    document.getElementById('improved-answer-box').classList.remove('hidden');
}

// Play audio
function playAudio(audioUrl) {
    const audio = document.getElementById('question-audio');
    audio.src = audioUrl;
    audio.play();

    // Show sound waves animation
    const soundWaves = document.getElementById('sound-waves');
    soundWaves.classList.add('active');

    audio.onended = () => {
        soundWaves.classList.remove('active');
    };
}

// Display evaluation feedback
function displayEvaluation(evaluation) {
    // Set score
    document.getElementById('score-value').textContent = evaluation.score;

    // Set score circle color based on score
    const scoreCircle = document.getElementById('score-circle');
    if (evaluation.score >= 8) {
        scoreCircle.style.background = 'linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)';
    } else if (evaluation.score >= 6) {
        scoreCircle.style.background = 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)';
    } else {
        scoreCircle.style.background = 'linear-gradient(135deg, #f093fb 0%, #f5576c 100%)';
    }

    // Display strengths
    const strengthsList = document.getElementById('strengths-list');
    strengthsList.innerHTML = '';
    evaluation.strengths.forEach(strength => {
        const li = document.createElement('li');
        li.textContent = strength;
        strengthsList.appendChild(li);
    });

    // Display improvements
    const improvementsList = document.getElementById('improvements-list');
    improvementsList.innerHTML = '';
    evaluation.improvements.forEach(improvement => {
        const li = document.createElement('li');
        li.textContent = improvement;
        improvementsList.appendChild(li);
    });

    // Display suggestions
    document.getElementById('suggestions-text').textContent = evaluation.suggestions;

    // Show evaluation box
    document.getElementById('evaluation-box').classList.remove('hidden');
}

// Show final results
function showResults(data) {
    // Hide interview session
    document.getElementById('interview-session').classList.add('hidden');

    // Show results section
    document.getElementById('results-section').classList.remove('hidden');

    // Set overall score
    document.getElementById('overall-score').textContent = data.overall_score.toFixed(1);

    // Display all responses
    const summaryDiv = document.getElementById('results-summary');
    summaryDiv.innerHTML = '<h3 style="margin-bottom: 1rem;">Your Responses</h3>';

    data.all_responses.forEach((response, index) => {
        const resultItem = document.createElement('div');
        resultItem.className = 'result-item';
        resultItem.innerHTML = `
            <div class="result-question">Q${index + 1}: ${response.question}</div>
            <div class="result-score">Score: ${response.evaluation.score}/10</div>
        `;
        summaryDiv.appendChild(resultItem);
    });

    // Play completion audio
    playAudio(data.audio_url);
}

// Reset and start new interview
function resetInterview() {
    sessionId = null;
    selectedType = null;

    // Reset UI
    document.getElementById('results-section').classList.add('hidden');
    document.getElementById('interview-setup').classList.remove('hidden');

    document.querySelectorAll('.type-btn').forEach(btn => {
        btn.classList.remove('selected');
    });

    document.getElementById('start-btn').disabled = true;
}

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    console.log('Interview Coach loaded successfully!');
});
