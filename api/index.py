import sys
import os

# Add the parent directory to sys.path so 'app' can be imported
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import app, db
from app.seed import seed_db

# Vercel serverless functions might run this file multiple times,
# but db.create_all() is generally safe (it creates tables only if they don't exist).
# However, for a production Postgres DB, it's safer to only seed if empty.
with app.app_context():
    db.create_all()
    seed_db()

# Vercel looks for 'app' by default in api/index.py
