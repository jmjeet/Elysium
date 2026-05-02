from flask import Flask, render_template, request, redirect, session, flash
import mysql.connector
import os
import random

app = Flask(__name__)
app.secret_key = "secret123"

# Database Connection
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="",
    database="ott_db"
)
cursor = db.cursor(dictionary=True)

UPLOAD_IMAGE = "static/images"
UPLOAD_VIDEO = "static/videos"

os.makedirs(UPLOAD_IMAGE, exist_ok=True)
os.makedirs(UPLOAD_VIDEO, exist_ok=True)

# Famous Movie Quotes
FAMOUS_QUOTES = [
    {"quote": "I'll be back.", "movie": "The Terminator (1984)"},
    {"quote": "May the Force be with you.", "movie": "Star Wars"},
    {"quote": "You shall not pass!", "movie": "The Lord of the Rings"},
    {"quote": "I am Iron Man.", "movie": "Iron Man"},
    {"quote": "Why so serious?", "movie": "The Dark Knight"},
    {"quote": "Here's looking at you, kid.", "movie": "Casablanca"},
    {"quote": "To infinity and beyond!", "movie": "Toy Story"},
    {"quote": "Hakuna Matata.", "movie": "The Lion King"},
    {"quote": "Just keep swimming.", "movie": "Finding Nemo"},
    {"quote": "Avengers... Assemble!", "movie": "Avengers: Endgame"},
    {"quote": "I see dead people.", "movie": "The Sixth Sense"},
    {"quote": "Life is like a box of chocolates.", "movie": "Forrest Gump"}
]


# =========================
# ROOT ROUTE
# =========================
@app.route("/")
def root():
    return render_template("landing.html")


# =========================
# SUBSCRIPTION PAGE
# =========================
@app.route("/subscription")
def subscription():
    if "user" not in session:
        return redirect("/login")

    cursor.execute("SELECT is_subscribed, subscription_plan FROM users WHERE first_name = %s",
                   (session["user"],))
    result = cursor.fetchone()

    user_is_subscribed = result['is_subscribed'] if result else False
    current_plan = result['subscription_plan'] if result else None

    return render_template("subscription.html",
                           user=session.get("user"),
                           user_is_subscribed=user_is_subscribed,
                           current_plan=current_plan)


# =========================
# PROCESS SUBSCRIPTION
# =========================
@app.route("/subscribe/<plan>")
def process_subscription(plan):
    if "user" not in session:
        return redirect("/login")

    plan_map = {
        "basic": "480p",
        "hd": "720p",
        "full_hd": "1080p",
        "premium": "4K Dolby Vision"
    }

    display_plan = plan_map.get(plan.lower(), "Premium")

    cursor.execute("""
        UPDATE users 
        SET is_subscribed = TRUE, 
            subscription_plan = %s, 
            subscription_start = CURDATE()
        WHERE first_name = %s
    """, (display_plan, session["user"]))
    db.commit()

    flash(f"✅ Successfully subscribed to {display_plan} plan!", "success")
    return redirect("/home")


# =========================
# HOME PAGE
# =========================
@app.route("/home")
def home():
    if "user" not in session:
        return render_template("login_required.html")

    cursor.execute("SELECT * FROM movies ORDER BY id ASC")
    movies = cursor.fetchall()

    quote = random.choice(FAMOUS_QUOTES)

    return render_template("index.html", movies=movies, user=session["user"], quote=quote)


# =========================
# SURPRISE ME
# =========================
@app.route("/surprise")
@app.route("/surprise/<mood>")
def surprise(mood=None):
    if "user" not in session:
        return redirect("/login")

    if mood and mood != "All":
        cursor.execute("SELECT video FROM movies WHERE mood = %s ORDER BY RAND() LIMIT 1", (mood,))
    else:
        cursor.execute("SELECT video FROM movies ORDER BY RAND() LIMIT 1")

    result = cursor.fetchone()
    if result:
        video_name = result['video'].split('/')[-1]
        return redirect(f"/watch/{video_name}")
    return redirect("/home")


# =========================
# MOOD FILTER
# =========================
@app.route("/mood/<mood>")
def mood_filter(mood):
    if "user" not in session:
        return render_template("login_required.html")

    cursor.execute("SELECT * FROM movies WHERE mood = %s ORDER BY id ASC", (mood,))
    movies = cursor.fetchall()
    quote = random.choice(FAMOUS_QUOTES)

    return render_template("index.html", movies=movies, user=session["user"], quote=quote, mood_filter=mood)


# =========================
# WATCHLIST FEATURE
# =========================
@app.route("/watchlist")
def watchlist():
    if "user" not in session:
        return render_template("login_required.html")

    cursor.execute("""
        SELECT m.*
        FROM movies m
        JOIN watchlist w ON m.id = w.movie_id
        WHERE w.user_id = (SELECT id FROM users WHERE first_name = %s)
        ORDER BY w.added_at DESC
    """, (session["user"],))
    watchlist_movies = cursor.fetchall()

    return render_template("watchlist.html", movies=watchlist_movies, user=session["user"])


@app.route("/add_to_watchlist/<int:movie_id>")
def add_to_watchlist(movie_id):
    if "user" not in session:
        return redirect("/login")

    cursor.execute("SELECT id FROM users WHERE first_name = %s", (session["user"],))
    user = cursor.fetchone()
    if not user:
        return redirect("/home")

    cursor.execute("SELECT * FROM watchlist WHERE user_id = %s AND movie_id = %s", (user['id'], movie_id))
    if cursor.fetchone():
        return redirect("/home")

    cursor.execute("INSERT INTO watchlist (user_id, movie_id) VALUES (%s, %s)", (user['id'], movie_id))
    db.commit()
    return redirect("/home")


@app.route("/remove_from_watchlist/<int:movie_id>")
def remove_from_watchlist(movie_id):
    if "user" not in session:
        return redirect("/login")

    cursor.execute("SELECT id FROM users WHERE first_name = %s", (session["user"],))
    user = cursor.fetchone()
    if user:
        cursor.execute("DELETE FROM watchlist WHERE user_id = %s AND movie_id = %s", (user['id'], movie_id))
        db.commit()
    return redirect("/watchlist")


# =========================
# WATCH PAGE
# =========================
@app.route("/watch/<video>")
def watch(video):
    if "user" not in session:
        return render_template("login_required.html")

    # Check subscription before allowing watch
    cursor.execute("SELECT is_subscribed FROM users WHERE first_name = %s", (session["user"],))
    sub = cursor.fetchone()
    if not sub or not sub.get('is_subscribed'):
        return redirect("/subscription")

    return render_template("watch.html", video=video)


# =========================
# LOGIN
# =========================
@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        email = request.form["email"].strip()
        password = request.form["password"].strip()
        cursor.execute("SELECT * FROM users WHERE email=%s AND password=%s", (email, password))
        user = cursor.fetchone()
        if user:
            session["user"] = user["first_name"]
            return redirect("/home")
        error = "Invalid email or password"
    return render_template("login.html", error=error)


# =========================
# SIGNUP - Auto login + redirect to subscription
# =========================
@app.route("/signup", methods=["GET", "POST"])
def signup():
    error = None
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "").strip()

        if not name or not email or not password:
            error = "All fields are required"
            return render_template("signup.html", error=error)

        cursor.execute("SELECT * FROM users WHERE email=%s", (email,))
        if cursor.fetchone():
            error = "Email already exists"
            return render_template("signup.html", error=error)

        # Create new user
        cursor.execute(
            "INSERT INTO users (first_name, email, password, is_subscribed) VALUES (%s, %s, %s, %s)",
            (name, email, password, False)
        )
        db.commit()

        # Auto login after successful signup
        session["user"] = name

        # Redirect to subscription page
        return redirect("/subscription")

    return render_template("signup.html", error=error)


# =========================
# LOGOUT
# =========================
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


# =========================
# ADMIN LOGIN
# =========================
@app.route("/admin", methods=["GET", "POST"])
def admin():
    error = None
    if request.method == "POST":
        if request.form["username"] == "admin" and request.form["password"] == "admin123":
            session["admin"] = True
            return redirect("/dashboard")
        error = "Invalid credentials"
    return render_template("admin_login.html", error=error)


# =========================
# ADMIN DASHBOARD
# =========================
@app.route("/dashboard")
def dashboard():
    if "admin" not in session:
        return redirect("/admin")
    cursor.execute("SELECT * FROM movies ORDER BY id ASC")
    movies = cursor.fetchall()
    return render_template("dashboard.html", movies=movies)


# =========================
# ADD MOVIE
# =========================
@app.route("/add", methods=["POST"])
def add_movie():
    if "admin" not in session:
        return redirect("/admin")

    title = request.form["title"]
    description = request.form.get("description", "").strip()
    mood = request.form.get("mood", "").strip()
    image = request.files["image"]
    video = request.files["video"]

    image_path = os.path.join(UPLOAD_IMAGE, image.filename)
    video_path = os.path.join(UPLOAD_VIDEO, video.filename)

    image.save(image_path)
    video.save(video_path)

    cursor.execute(
        "INSERT INTO movies (title, image, video, description, mood) VALUES (%s,%s,%s,%s,%s)",
        (title, "images/" + image.filename, "videos/" + video.filename, description, mood)
    )
    db.commit()
    return redirect("/dashboard")


# =========================
# EDIT MOVIE
# =========================
@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit_movie(id):
    if "admin" not in session:
        return redirect("/admin")

    if request.method == "POST":
        title = request.form["title"]
        description = request.form.get("description", "").strip()
        mood = request.form.get("mood", "").strip()
        image_file = request.files.get("image")
        video_file = request.files.get("video")

        cursor.execute("SELECT image, video FROM movies WHERE id=%s", (id,))
        current = cursor.fetchone()
        image_db = current["image"]
        video_db = current["video"]

        if image_file and image_file.filename:
            image_path = os.path.join(UPLOAD_IMAGE, image_file.filename)
            image_file.save(image_path)
            image_db = "images/" + image_file.filename

        if video_file and video_file.filename:
            video_path = os.path.join(UPLOAD_VIDEO, video_file.filename)
            video_file.save(video_path)
            video_db = "videos/" + video_file.filename

        cursor.execute(
            "UPDATE movies SET title=%s, image=%s, video=%s, description=%s, mood=%s WHERE id=%s",
            (title, image_db, video_db, description, mood, id)
        )
        db.commit()
        return redirect("/dashboard")

    cursor.execute("SELECT * FROM movies WHERE id=%s", (id,))
    movie = cursor.fetchone()
    return render_template("edit.html", movie=movie)


# =========================
# DELETE MOVIE
# =========================
@app.route("/delete/<int:id>")
def delete_movie(id):
    if "admin" not in session:
        return redirect("/admin")
    cursor.execute("DELETE FROM movies WHERE id=%s", (id,))
    db.commit()
    return redirect("/dashboard")


# =========================
# RUN APP
# =========================
if __name__ == "__main__":
    app.run(debug=True)