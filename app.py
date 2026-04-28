from flask import Flask, render_template, request, redirect, session
from db import Base, engine, SessionLocal
import models
import PyPDF2
import docx
import json
from ai import analyze_resume, analyze_ats
import secrets
import datetime


app = Flask(__name__)  # create flask app
app.secret_key= "secret123"

Base.metadata.create_all(bind=engine)


#Home
@app.route("/") # create a web URL like a home page
def home():
    if "user" in session:
        return redirect("/dashboard") #when we got to ("/") then retun this
    return redirect("/login")

#Signup
@app.route("/signup", methods = ["GET", "POST"])
def signup():
    db = SessionLocal()

    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")

        existing_user = db.query(models.User).filter_by(email=email).first()
        if existing_user:
            return "User Already Exists"
        
        user = models.User(email=email, password=password)
        db.add(user)
        db.commit()

        return redirect("/login")
    
    return render_template("signup.html")

#login
@app.route("/login", methods = ["GET", "POST"])
def login():
    db = SessionLocal()

    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")

        user = db.query(models.User).filter_by(email=email, password=password ).first()

        if user :
            session["user"] = user.email
            return redirect("/dashboard")
        
        else:
            return "Invalid Credentials"
        
    return render_template("login.html")

@app.route("/dashboard", methods=["GET", "POST"])
def dashboard():
    if "user" not in session:
        return redirect("/login")

    result = None

    if request.method == "POST":
        user_goal = request.form.get("role")
        user_text = request.form.get("resume")
        file = request.files.get("file")
        resume_text = user_text or ""

        # File handling
        if file and file.filename != "":
            if file.filename.endswith(".pdf"):
                try:
                    pdf_reader = PyPDF2.PdfReader(file)
                    text = ""
                    for page in pdf_reader.pages:
                        text += page.extract_text() or ""
                    resume_text = text
                except Exception as e:
                    result = {"error": f"PDF Error: {str(e)}"}

            elif file.filename.endswith(".docx"):
                try:
                    doc = docx.Document(file)
                    text = ""
                    for para in doc.paragraphs:
                        text += para.text + "\n"
                    resume_text = text
                except Exception as e:
                    result = {"error": f"Docx Error: {str(e)}"}

        if resume_text and user_goal:
            try:
                result = analyze_resume(resume_text, user_goal)

                db = SessionLocal()
                user = db.query(models.User).filter_by(email=session["user"]).first()

                report = models.Reports(
                    user_id=user.id,
                    resume_text=resume_text,
                    result=json.dumps(result)
                )

                db.add(report)
                db.commit()

            except Exception as e:
                result = {"error": f"AI Error: {str(e)}"}

        # ✅ Always return for POST
        return render_template(
            "dashboard.html",
            user=session["user"],
            result=result
        )

    #  Handle GET request
    return render_template(
        "dashboard.html",
        user=session["user"],
        result=None
    )

#history
@app.route("/history")
def history():

    if "user" not in session:
        return redirect("/login")
    
    db = SessionLocal()
    user = db.query(models.User).filter_by(email=session["user"]).first()

    reports = db.query(models.Reports).filter_by(user_id=user.id).all()

    # convert JSON string to dict
    parsed_reports = []
    for r in reports:
        try:
            parsed_result = json.loads(r.result)
        except:
            parsed_result = []
        parsed_reports.append({
            "resume_text": r.resume_text,
            "result": parsed_result
        })

    return render_template("history.html", reports=parsed_reports)
#logout
@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect("/login")   

#forgot password
@app.route("/forgot_password", methods=["GET", "POST"])
def forgot_password():
    if request.method == "POST":
        email = request.form.get("email")
        db = SessionLocal()
        user = db.query(models.User).filter_by(email=email).first()
        if user:
            session["reset_email"] = email
            return redirect("/reset_password")
        else:
            return "Email not found"
    return render_template("forgot_password.html")

#reset password
@app.route("/reset_password", methods=["GET", "POST"])
def reset_password():
    if "reset_email" not in session:
        return redirect("/forgot_password")
    
    email = session["reset_email"]
    if request.method == "POST":
        new_password = request.form.get("new_password")
        confirm_password = request.form.get("confirm_password")
        if new_password == confirm_password and len(new_password) >= 6:
            db = SessionLocal()
            user = db.query(models.User).filter_by(email=email).first()
            user.password = new_password
            db.commit()
            session.pop("reset_email", None)
            return redirect("/login")
        else:
            return "Passwords do not match or too short"
    return render_template("reset_password.html", email=email)

#ats simulator
@app.route("/ats_simulator", methods=["GET", "POST"])
def ats_simulator():
    if "user" not in session:
        return redirect("/login")

    result = None

    if request.method == "POST":
        resume_text = request.form.get("resume")
        file = request.files.get("file")
        job_description = request.form.get("job_description")

        if file and file.filename != "":
            if file.filename.endswith(".pdf"):
                try:
                    pdf_reader = PyPDF2.PdfReader(file)
                    text = ""
                    for page in pdf_reader.pages:
                        text += page.extract_text() or ""
                    resume_text = text
                except Exception as e:
                    result = {"error": f"PDF Error: {str(e)}"}
            elif file.filename.endswith(".docx"):
                try:
                    doc = docx.Document(file)
                    text = ""
                    for para in doc.paragraphs:
                        text += para.text + "\n"
                    resume_text = text
                except Exception as e:
                    result = {"error": f"Docx Error: {str(e)}"}

        if resume_text and job_description:
            try:
                result = analyze_ats(resume_text, job_description)
            except Exception as e:
                result = {"error": f"AI Error: {str(e)}"}

    return render_template("ats_simulator.html", result=result)

if __name__ == "__main__":
    app.run(debug=True)