
# Healthy Meal Planner – Flask Demo App

This is a small Flask web application that demonstrates the core ideas from a healthy meal planning app:

- User registration and login
- Dashboard with demo recipes
- Simple supermarket-style view
- Cart where logged-in users can add / remove items

> Important: Treat this as **starter / reference code**. You should adapt it to your own assignment requirements and write your own features and styling.

## Quick start

1. Create and activate a virtual environment (example using `venv` on Windows):

```bash
python -m venv venv
venv\Scripts\activate
```

On macOS / Linux:

```bash
python -m venv venv
source venv/bin/activate
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Initialise the database and demo data:

```bash
flask --app app.py init-db
```

4. Run the development server:

```bash
flask --app app.py run
```

Then open the link shown in the terminal (usually http://127.0.0.1:5000).

## Notes

- The database is an SQLite file called `mealplanner.db` created in the project folder.
- Passwords are hashed with `Flask-Bcrypt`.
- For a real submission you will likely need to extend:
  - the database schema,
  - the planner logic (e.g. day-by-day plans, calorie calculation),
  - and the front‑end design to match your own idea and assessment brief.
