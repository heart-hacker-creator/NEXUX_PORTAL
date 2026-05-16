from app import app, db
from app.seed import seed_db

with app.app_context():
    # Automatically create tables and seed data
    db.create_all()
    seed_db()

if __name__ == "__main__":
    app.run(debug=True, port=5000)
