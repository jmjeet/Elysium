# 🎬 Elysium – OTT Streaming Platform

Elysium is a full-stack OTT (Over-the-Top) streaming platform developed using **Python, Flask, MySQL, HTML, CSS, and JavaScript**. The application provides a modern movie streaming experience with user authentication, subscription plans, personalized watchlists, mood-based recommendations, and an admin dashboard for managing movie content.

---

## 🚀 Features

### 👤 User Features
- User Registration and Login
- Session-based Authentication
- Subscription Plan Selection
- Secure Movie Streaming
- Personalized Watchlist
- Movie Search with Live Suggestions
- Mood-based Movie Filtering
- "Surprise Me" Random Movie Recommendation
- Trending Movies Section
- Responsive User Interface

### 🔐 Admin Features
- Admin Login
- Add New Movies
- Upload Movie Posters and Videos
- Edit Movie Details
- Delete Movies
- Manage Movie Categories (Mood)
- View All Movies from Dashboard

---

## 🛠 Tech Stack

- **Backend:** Python, Flask
- **Frontend:** HTML5, CSS3, JavaScript
- **Database:** MySQL
- **Database Management:** phpMyAdmin
- **Templating Engine:** Jinja2

---

## 📂 Project Structure

```
Elysium/
│
├── static/
│   ├── css/
│   ├── images/
│   └── videos/
│
├── templates/
│   ├── landing.html
│   ├── index.html
│   ├── login.html
│   ├── signup.html
│   ├── subscription.html
│   ├── watch.html
│   ├── watchlist.html
│   ├── dashboard.html
│   ├── edit.html
│   ├── admin_login.html
│   └── login_required.html
│
├── app.py
├── requirements.txt
└── README.md
```

---

## ⚙️ Installation

### 1. Clone the Repository

```bash
git clone https://github.com/your-username/elysium-ott.git
cd elysium-ott
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

### 3. Activate Virtual Environment

**Windows**

```bash
venv\Scripts\activate
```

**macOS/Linux**

```bash
source venv/bin/activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

---

## 🗄 Database Setup

1. Open **phpMyAdmin**.
2. Create a database named:

```text
ott_db
```

3. Create the required tables:

- users
- movies
- watchlist

4. Update database credentials inside `app.py` if necessary.

```python
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="",
    database="ott_db"
)
```

---

## ▶️ Run the Application

```bash
python app.py
```

Open your browser and visit:

```
http://127.0.0.1:5000
```

---

## 📸 Key Modules

- Landing Page
- User Authentication
- Subscription Management
- Home Dashboard
- Movie Streaming
- Watchlist Management
- Mood-based Recommendations
- Search Functionality
- Surprise Me Recommendation
- Admin Dashboard
- Movie Management (CRUD)

---

## 🔑 Demo Credentials

### Admin

```
Username: admin
Password: admin123
```

---

## 📚 Future Enhancements

- Password Hashing
- Online Payment Gateway
- Email Verification
- Movie Ratings & Reviews
- Recommendation Engine using Machine Learning
- JWT Authentication
- REST API Support
- User Profile Management
- Multiple Admin Roles

---

## 🎯 Learning Outcomes

This project helped strengthen practical knowledge of:

- Flask Framework
- MySQL Database Design
- CRUD Operations
- Session Management
- Authentication & Authorization
- File Upload Handling
- Responsive UI Design
- Frontend-Backend Integration

---

## 👩‍💻 Developed By

**Jeet Mehta**

---

## 📄 License

This project is developed for educational and portfolio purposes.
