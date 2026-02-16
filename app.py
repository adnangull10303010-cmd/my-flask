from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import os

app = Flask(__name__)

# Secret key session ke liye
app.secret_key = 'danigull-adnan123-websiteadmin'

# Admin Credentials
ADMIN_USERNAME = 'danigull'
ADMIN_PASSWORD = 'adnan123'

# Database Configuration - path ko root mein rakhein
basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{os.path.join(basedir, "contact_messages.db")}'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# Database Model
class Message(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), nullable=False)
    password = db.Column(db.String(100), nullable=False)
    message = db.Column(db.Text, nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<Message {self.name}>'

# Database initialization
def init_db():
    with app.app_context():
        try:
            db.create_all()
            print("✓ Database initialized successfully")
        except Exception as e:
            print(f"✗ Database initialization error: {e}")

# Home Page dikhane ke liye
@app.route('/')
def home():
    return render_template('index.html')

# Form ka data handle karne ke liye
@app.route('/submit', methods=['POST'])
def submit():
    data = request.json
    user_name = data.get('name')
    user_email = data.get('email')
    user_password = data.get('password')
    user_msg = data.get('message')
    
    # Validation
    if not user_name or not user_email or not user_password or not user_msg:
        return jsonify({"status": "error", "message": "❌ Tamam fields required hain!"}), 400
    
    if len(user_password) < 6:
        return jsonify({"status": "error", "message": "❌ Password kam az kam 6 characters ka hona chahiye!"}), 400
    
    # Database mein message save karna
    try:
        new_message = Message(name=user_name, email=user_email, password=user_password, message=user_msg)
        db.session.add(new_message)
        db.session.commit()
        print(f"Naya Message Save Ho Gya: {user_name} ({user_email})")
        return jsonify({"status": "success", "message": f"✅ Shukriya {user_name}, message successfully send ہوگیا!"})
    except Exception as e:
        db.session.rollback()
        print(f"Database Error: {str(e)}")
        return jsonify({"status": "error", "message": "❌ Database mein error. Please try again."}), 500

# Admin Page - Messages dekhne ke liye
@app.route('/admin')
def admin():
    # Agar logged in nahi ہے تو login page پر redirect karo
    if 'logged_in' not in session or not session['logged_in']:
        return redirect(url_for('login'))
    
    messages = Message.query.order_by(Message.timestamp.desc()).all()
    return render_template('admin.html', messages=messages)

# Login Page
@app.route('/login', methods=['GET', 'POST'])
def login():
    error = None
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            session['logged_in'] = True
            session['username'] = username
            return redirect(url_for('admin'))
        else:
            error = '❌ غلط Username یا Password!'
    
    return render_template('login.html', error=error)

# Logout
@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

# Delete Message
@app.route('/delete/<int:message_id>', methods=['POST'])
def delete_message(message_id):
    if 'logged_in' not in session or not session['logged_in']:
        return redirect(url_for('login'))
    
    try:
        message = Message.query.get(message_id)
        if message:
            db.session.delete(message)
            db.session.commit()
            print(f"Message Delete Ho Gya: {message_id}")
    except Exception as e:
        print(f"Delete Error: {str(e)}")
    
    return redirect(url_for('admin'))

if __name__ == '__main__':
    init_db()
    app.run(debug=True)