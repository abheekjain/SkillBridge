# SkillBridge

Academia–industry skill mapping and placement prototype (Flask + SQLAlchemy + SQLite).
Three portals: Student, Industry, Institution.

## Run
```bash
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
python database/seed.py     # creates and seeds skillbridge.db
python app.py               # http://localhost:5000
```
Set `SECRET_KEY` (and optionally `FLASK_DEBUG=1`) via environment; see `.env.example`.

## Demo logins
| Role | Email | Password |
|---|---|---|
| Student | student@skillbridge.demo | student123 |
| Industry | industry@skillbridge.demo | industry123 |
| Institution | institution@skillbridge.demo | institution123 |

Demo prototype only: no CSRF protection or rate limiting.
