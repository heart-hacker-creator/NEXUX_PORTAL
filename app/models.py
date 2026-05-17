from app import db
from datetime import datetime

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(20), default='student') # 'student' or 'admin'
    status = db.Column(db.String(20), default='active') # 'active' or 'suspended'
    attempts = db.relationship('ExamAttempt', backref='student', lazy=True, cascade="all, delete-orphan")

    @property
    def is_active(self):
        return True

    @property
    def is_authenticated(self):
        return True

    @property
    def is_anonymous(self):
        return False

    def get_id(self):
        return str(self.id)

class Subject(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    questions = db.relationship('Question', backref='subject', lazy=True)

class Question(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    subject_id = db.Column(db.Integer, db.ForeignKey('subject.id'), nullable=False)
    text = db.Column(db.Text, nullable=False)
    option_a = db.Column(db.String(255), nullable=False)
    option_b = db.Column(db.String(255), nullable=False)
    option_c = db.Column(db.String(255), nullable=False)
    option_d = db.Column(db.String(255), nullable=False)
    correct_option = db.Column(db.String(1), nullable=False) # 'A', 'B', 'C', or 'D'

class ExamAttempt(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    subject_id = db.Column(db.Integer, db.ForeignKey('subject.id'), nullable=False)
    date_attempted = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    
    total_questions = db.Column(db.Integer, nullable=False, default=50)
    right_questions = db.Column(db.Integer, nullable=False, default=0)
    false_questions = db.Column(db.Integer, nullable=False, default=0)
    not_attempted = db.Column(db.Integer, nullable=False, default=0)
    score = db.Column(db.Float, nullable=False, default=0.0)
    
    total_time_used = db.Column(db.Integer, nullable=False, default=0) # in seconds
    answers_json = db.Column(db.Text, nullable=True) # stores JSON of selected answers: {"q_id": "A"}
    
    subject = db.relationship('Subject')
