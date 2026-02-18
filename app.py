from flask import Flask, render_template, request, redirect, session
import os
import mysql.connector

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "fallback-secret")


# -------- DATABASE CONNECTION --------
def get_db_connection():
    try:
        conn = mysql.connector.connect(
            host=os.environ.get("DB_HOST"),
            user=os.environ.get("DB_USER"),
            password=os.environ.get("DB_PASSWORD"),
            database=os.environ.get("DB_NAME"),
             port=int(os.environ.get("DB_PORT", 3306))
        )
        return conn
    except Exception as e:
        print("DATABASE ERROR:", e)
        return None


# -------- HOME --------
@app.route("/")
def home():
    return redirect("/login")


# -------- REGISTER (STUDENT) --------
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO users (username, password, role) VALUES (%s, %s, %s)",
            (username, password, "student")
        )
        conn.commit()
        cursor.close()
        conn.close()

        return redirect("/login")

    return render_template("register.html")


# -------- LOGIN --------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT id, role FROM users WHERE username=%s AND password=%s",
            (username, password)
        )
        user = cursor.fetchone()

        cursor.close()
        conn.close()

        if user:
            session["user_id"] = user[0]
            session["role"] = user[1]

            if user[1] == "admin":
                return redirect("/admin_dashboard")
            else:
                return redirect("/student_dashboard")
        else:
            return "Invalid Login"

    return render_template("login.html")


# -------- STUDENT DASHBOARD --------
@app.route("/student_dashboard")
def student_dashboard():
    if "user_id" not in session or session.get("role") != "student":
        return redirect("/login")

    return render_template("student_dashboard.html")


# -------- ADMIN DASHBOARD --------
@app.route("/admin_dashboard")
def admin_dashboard():
    if "user_id" not in session or session.get("role") != "admin":
        return redirect("/login")

    return render_template("admin_dashboard.html")


# -------- LOGOUT --------
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")

if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 8080))
    )


    



