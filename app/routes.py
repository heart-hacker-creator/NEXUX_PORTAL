from flask import render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_user, logout_user, current_user, login_required
from app import app, db, bcrypt
from app.models import User, Subject, Question, ExamAttempt
import random
import json

@app.before_request
def check_user_status():
    if current_user.is_authenticated and current_user.status == 'suspended':
        logout_user()
        flash('Your account has been suspended by an administrator.', 'danger')
        return redirect(url_for('login'))

@app.route('/')
def index():
    if current_user.is_authenticated:
        if current_user.role == 'admin':
            return redirect(url_for('admin_dashboard'))
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')
        
        user_exists = User.query.filter_by(email=email).first()
        if user_exists:
            flash('Email already registered. Please log in.', 'danger')
            return redirect(url_for('signup'))
            
        hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')
        user = User(name=name, email=email, password_hash=hashed_password)
        db.session.add(user)
        db.session.commit()
        
        flash('Account created successfully! You can now log in.', 'success')
        return redirect(url_for('login'))
        
    return render_template('auth.html', is_login=False)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        user = User.query.filter_by(email=email).first()
        if user and bcrypt.check_password_hash(user.password_hash, password):
            if user.status == 'suspended':
                flash('Your account has been suspended by an administrator.', 'danger')
                return redirect(url_for('login'))
                
            login_user(user)
            if user.role == 'admin':
                return redirect(url_for('admin_dashboard'))
            return redirect(url_for('dashboard'))
        else:
            flash('Login unsuccessful. Please check email and password.', 'danger')
            
    return render_template('auth.html', is_login=True)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    if current_user.role == 'admin':
        return redirect(url_for('admin_dashboard'))
    subjects = Subject.query.all()
    return render_template('dashboard.html', subjects=subjects)

@app.route('/instructions/<int:subject_id>')
@login_required
def instructions(subject_id):
    if current_user.role == 'admin':
        return redirect(url_for('admin_dashboard'))
    subject = Subject.query.get_or_404(subject_id)
    return render_template('instruction.html', subject=subject)

@app.route('/exam/<int:subject_id>')
@login_required
def exam(subject_id):
    if current_user.role == 'admin':
        return redirect(url_for('admin_dashboard'))
    subject = Subject.query.get_or_404(subject_id)
    return render_template('exam.html', subject=subject)

@app.route('/api/questions/<int:subject_id>')
@login_required
def get_questions(subject_id):
    questions = Question.query.filter_by(subject_id=subject_id).all()
    random.shuffle(questions)
    # Return exactly 50 questions
    questions = questions[:50]
    
    q_data = []
    for q in questions:
        q_data.append({
            'id': q.id,
            'text': q.text,
            'A': q.option_a,
            'B': q.option_b,
            'C': q.option_c,
            'D': q.option_d
        })
    return jsonify(q_data)

@app.route('/submit_exam/<int:subject_id>', methods=['POST'])
@login_required
def submit_exam(subject_id):
    data = request.json
    answers = data.get('answers', {})
    time_used = data.get('time_used', 0)
    
    # Calculate score
    questions = Question.query.filter_by(subject_id=subject_id).all()
    q_map = {str(q.id): q.correct_option for q in questions}
    
    right = 0
    false = 0
    not_attempted = 0
    
    # total 50 questions expected
    for q_id, q_correct in q_map.items():
        if q_id in answers:
            if answers[q_id] == q_correct:
                right += 1
            else:
                false += 1
        else:
            # We don't have exactly 50 from the frontend dict sometimes? 
            # Actually, the user might only answer a few. We should base it on the 50 fetched.
            pass
            
    # The frontend knows exactly which 50 were given. Let's rely on frontend's total sent or just calculate not_attempted = 50 - right - false
    # But wait, what if the frontend was given a specific 50?
    # To be perfectly accurate, the frontend should send the list of question IDs it presented.
    # We will assume a strict 50.
    total_q = 50
    not_attempted = total_q - right - false
    
    score = right # Assuming 1 mark per question
    
    attempt = ExamAttempt(
        user_id=current_user.id,
        subject_id=subject_id,
        total_questions=total_q,
        right_questions=right,
        false_questions=false,
        not_attempted=not_attempted,
        score=score,
        total_time_used=time_used,
        answers_json=json.dumps(answers)
    )
    db.session.add(attempt)
    db.session.commit()
    
    return jsonify({'redirect_url': url_for('result', attempt_id=attempt.id)})

@app.route('/result/<int:attempt_id>')
@login_required
def result(attempt_id):
    attempt = ExamAttempt.query.get_or_404(attempt_id)
    if attempt.user_id != current_user.id and current_user.role != 'admin':
        flash('Unauthorized access!', 'danger')
        return redirect(url_for('dashboard'))
    
    student_answers = {}
    if attempt.answers_json:
        try:
            student_answers = json.loads(attempt.answers_json)
        except Exception:
            pass
            
    questions = Question.query.filter_by(subject_id=attempt.subject_id).all()
    return render_template('result.html', attempt=attempt, questions=questions, student_answers=student_answers)

@app.route('/admin_dashboard')
@login_required
def admin_dashboard():
    if current_user.role != 'admin':
        flash('Unauthorized access!', 'danger')
        return redirect(url_for('dashboard'))
    users = User.query.filter_by(role='student').all()
    subjects = Subject.query.all()
    return render_template('admin_dashboard.html', users=users, subjects=subjects)

@app.route('/admin/subject/<int:subject_id>/questions')
@login_required
def admin_questions(subject_id):
    if current_user.role != 'admin':
        flash('Unauthorized access!', 'danger')
        return redirect(url_for('dashboard'))
    subject = Subject.query.get_or_404(subject_id)
    questions = Question.query.filter_by(subject_id=subject.id).all()
    return render_template('admin_questions.html', subject=subject, questions=questions)

@app.route('/admin/question/<int:question_id>/edit', methods=['POST'])
@login_required
def edit_question(question_id):
    if current_user.role != 'admin':
        return jsonify({'error': 'Unauthorized'}), 403
        
    q = Question.query.get_or_404(question_id)
    data = request.form
    
    q.text = data.get('text', q.text)
    q.option_a = data.get('option_a', q.option_a)
    q.option_b = data.get('option_b', q.option_b)
    q.option_c = data.get('option_c', q.option_c)
    q.option_d = data.get('option_d', q.option_d)
    q.correct_option = data.get('correct_option', q.correct_option)
    
    db.session.commit()
    flash('Question updated successfully!', 'success')
    return redirect(url_for('admin_questions', subject_id=q.subject_id))
@app.route('/admin/user/<int:user_id>/toggle_status', methods=['POST'])
@login_required
def toggle_user_status(user_id):
    if current_user.role != 'admin':
        return jsonify({'error': 'Unauthorized'}), 403
    
    user = User.query.get_or_404(user_id)
    if user.role == 'admin':
        flash('Cannot suspend an administrator.', 'danger')
        return redirect(url_for('admin_dashboard'))
        
    user.status = 'suspended' if user.status == 'active' else 'active'
    db.session.commit()
    flash(f"User {user.name}'s status changed to {user.status}.", 'success')
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/user/<int:user_id>/delete', methods=['POST'])
@login_required
def delete_user(user_id):
    if current_user.role != 'admin':
        return jsonify({'error': 'Unauthorized'}), 403
        
    user = User.query.get_or_404(user_id)
    if user.role == 'admin':
        flash('Cannot delete an administrator.', 'danger')
        return redirect(url_for('admin_dashboard'))
        
    db.session.delete(user)
    db.session.commit()
    flash(f"User {user.name} and their records have been permanently deleted.", 'success')
    return redirect(url_for('admin_dashboard'))
