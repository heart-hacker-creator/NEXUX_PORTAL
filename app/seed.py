from app import db, bcrypt
from app.models import User, Subject, Question
import random

def seed_db():
    # Check if admin already exists
    admin = User.query.filter_by(email='admin@portal.com').first()
    if not admin:
        hashed_password = bcrypt.generate_password_hash('AdminPassword123').decode('utf-8')
        admin = User(name='System Admin', email='admin@portal.com', password_hash=hashed_password, role='admin')
        db.session.add(admin)

    # Check and seed subjects
    subjects = ['Physics', 'Chemistry', 'Math', 'Biology', 'Computer Science']
    for subject_name in subjects:
        subj = Subject.query.filter_by(name=subject_name).first()
        if not subj:
            subj = Subject(name=subject_name)
            db.session.add(subj)
            db.session.commit() # Commit to get subject ID
            
            # Seed 50 dummy questions for each new subject
            print(f"Seeding 50 questions for {subject_name}...")
            for i in range(1, 51):
                correct = random.choice(['A', 'B', 'C', 'D'])
                q = Question(
                    subject_id=subj.id,
                    text=f"This is a randomly generated mock question #{i} for the subject {subject_name}. What is the correct answer?",
                    option_a=f"Option A for Question {i}",
                    option_b=f"Option B for Question {i}",
                    option_c=f"Option C for Question {i}",
                    option_d=f"Option D for Question {i}",
                    correct_option=correct
                )
                db.session.add(q)
    
    db.session.commit()
    print("Database seeding completed.")
