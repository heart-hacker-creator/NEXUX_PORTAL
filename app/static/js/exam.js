document.addEventListener('DOMContentLoaded', () => {
    const timerEl = document.getElementById('exam-timer');
    const examContainer = document.getElementById('exam-container');
    const examLayoutContainer = document.getElementById('exam-layout-container');
    const loadingState = document.getElementById('loading-state');
    const questionView = document.getElementById('question-view');
    const navGrid = document.getElementById('nav-grid');
    
    const qNumberEl = document.getElementById('q-number');
    const qTextEl = document.getElementById('q-text');
    const optionsContainer = document.getElementById('options-container');
    const btnNext = document.getElementById('btn-next');
    const btnPrev = document.getElementById('btn-prev');

    let totalTime = 90 * 60; // 90 minutes in seconds
    let timerInterval = null;
    
    let questions = [];
    let currentQuestionIndex = 0;
    let answers = {}; // { q_id: 'A' }

    // Start Timer
    function startTimer() {
        timerInterval = setInterval(() => {
            totalTime--;
            
            let minutes = Math.floor(totalTime / 60);
            let seconds = totalTime % 60;
            
            minutes = minutes < 10 ? '0' + minutes : minutes;
            seconds = seconds < 10 ? '0' + seconds : seconds;
            
            timerEl.textContent = `${minutes}:${seconds}`;
            
            if (totalTime <= 300) {
                timerEl.classList.add('danger');
            }

            if (totalTime <= 0) {
                clearInterval(timerInterval);
                timerEl.textContent = "00:00";
                autoSubmit();
            }
        }, 1000);
    }

    // Build sidebar grid of question numbers
    function buildSidebarGrid() {
        if (!navGrid) return;
        navGrid.innerHTML = '';
        questions.forEach((q, idx) => {
            const btn = document.createElement('button');
            btn.type = 'button';
            btn.className = 'nav-grid-btn p-3 rounded-lg border font-mono text-center font-bold text-sm transition-all duration-300';
            btn.textContent = idx + 1;
            btn.dataset.index = idx;
            
            btn.addEventListener('click', () => {
                saveCurrentAnswer();
                currentQuestionIndex = idx;
                renderQuestion();
                updateSidebar();
            });
            
            navGrid.appendChild(btn);
        });
        updateSidebar();
    }

    // Save the selected answer for the current question
    function saveCurrentAnswer() {
        const selected = document.querySelector('input[name="option"]:checked');
        if (currentQuestionIndex < questions.length) {
            const q = questions[currentQuestionIndex];
            if (selected) {
                answers[q.id] = selected.value;
            }
        }
    }

    // Update styling for sidebar buttons based on active/attempted state
    function updateSidebar() {
        const buttons = document.querySelectorAll('.nav-grid-btn');
        buttons.forEach((btn, idx) => {
            const q = questions[idx];
            const isAttempted = answers[q.id] !== undefined;
            const isActive = idx === currentQuestionIndex;
            
            // Reset base styles
            btn.className = 'nav-grid-btn p-3 rounded-lg border font-mono text-center font-bold text-sm transition-all duration-300';
            
            if (isActive) {
                btn.classList.add('border-neonBlue', 'text-neonBlue', 'bg-neonBlue/20', 'shadow-[0_0_10px_rgba(0,243,255,0.4)]');
            } else if (isAttempted) {
                btn.classList.add('border-emerald-500', 'text-emerald-400', 'bg-emerald-500/20', 'shadow-[0_0_8px_rgba(16,185,129,0.3)]');
            } else {
                btn.classList.add('border-gray-300', 'dark:border-gray-700', 'hover:border-neonPurple', 'hover:text-neonPurple', 'bg-black/10');
            }
        });
    }

    // Fetch Questions
    async function initExam() {
        if (examLayoutContainer) {
            examLayoutContainer.classList.remove('hidden');
        } else {
            examContainer.classList.remove('hidden');
        }
        
        try {
            const response = await fetch(window.QUESTIONS_API);
            questions = await response.json();
            
            if (questions.length === 0) {
                alert("No questions found for this subject!");
                return;
            }

            loadingState.classList.add('hidden');
            questionView.classList.remove('opacity-0');
            
            buildSidebarGrid();
            startTimer();
            renderQuestion();
            
        } catch (error) {
            console.error("Failed to load questions", error);
            alert("System error. Please contact administrator.");
        }
    }

    function renderQuestion() {
        if (currentQuestionIndex >= questions.length) {
            return;
        }

        const q = questions[currentQuestionIndex];
        qNumberEl.textContent = currentQuestionIndex + 1;
        qTextEl.textContent = q.text;

        // Clear previous options
        optionsContainer.innerHTML = '';
        
        const options = [
            { key: 'A', text: q.A },
            { key: 'B', text: q.B },
            { key: 'C', text: q.C },
            { key: 'D', text: q.D }
        ];

        options.forEach(opt => {
            const label = document.createElement('label');
            label.className = 'custom-radio glass-panel w-full';
            
            const isChecked = answers[q.id] === opt.key ? 'checked' : '';
            
            label.innerHTML = `
                <input type="radio" name="option" value="${opt.key}" ${isChecked}>
                <div class="radio-mark"></div>
                <div class="text-lg flex-grow">${opt.text}</div>
            `;
            
            // Instantly save choice and light up the sidebar block green
            const radioInput = label.querySelector('input[type="radio"]');
            radioInput.addEventListener('change', () => {
                if (radioInput.checked) {
                    answers[q.id] = radioInput.value;
                    updateSidebar();
                }
            });
            
            optionsContainer.appendChild(label);
        });

        if (currentQuestionIndex === questions.length - 1) {
            btnNext.innerHTML = 'SUBMIT_FINAL <i class="fas fa-check-circle ml-2"></i>';
            btnNext.classList.remove('from-neonBlue', 'to-neonPurple');
            btnNext.classList.add('from-green-500', 'to-emerald-400');
        } else {
            btnNext.innerHTML = 'SAVE_AND_CONTINUE <i class="fas fa-chevron-right ml-2"></i>';
            btnNext.classList.remove('from-green-500', 'to-emerald-400');
            btnNext.classList.add('from-neonBlue', 'to-neonPurple');
        }

        if (currentQuestionIndex === 0) {
            btnPrev.classList.add('hidden');
        } else {
            btnPrev.classList.remove('hidden');
        }
        
        updateSidebar();
    }

    btnNext.addEventListener('click', () => {
        saveCurrentAnswer();

        if (currentQuestionIndex === questions.length - 1) {
            submitExam();
        } else {
            currentQuestionIndex++;
            renderQuestion();
            updateSidebar();
        }
    });

    btnPrev.addEventListener('click', () => {
        saveCurrentAnswer();

        if (currentQuestionIndex > 0) {
            currentQuestionIndex--;
            renderQuestion();
            updateSidebar();
        }
    });

    function autoSubmit() {
        alert("Time is up! Your answers will be automatically submitted.");
        submitExam();
    }

    async function submitExam() {
        clearInterval(timerInterval);
        
        const timeUsed = (90 * 60) - totalTime;
        
        btnNext.disabled = true;
        btnNext.innerHTML = '<i class="fas fa-spinner fa-spin mr-2"></i> TRANSMITTING...';

        try {
            const response = await fetch(window.SUBMIT_URL, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    answers: answers,
                    time_used: timeUsed
                })
            });
            
            const data = await response.json();
            if (data.redirect_url) {
                window.location.href = data.redirect_url;
            }
        } catch (error) {
            console.error("Submit error", error);
            alert("Submission failed. Please try again.");
            btnNext.disabled = false;
            btnNext.innerHTML = 'RETRY_SUBMISSION';
        }
    }

    // Initialize
    initExam();
});
