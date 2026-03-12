from flask import Flask, render_template, request, redirect, url_for, flash
import os
import psycopg2
import psycopg2.extras

app = Flask(__name__)
app.secret_key = 'your_secret_key' 

# Database Configuration
DATABASE_URL = os.environ.get('DATABASE_URL', 'postgresql://postgres:eshan8967@localhost:5432/usv_neil_db')

def get_db_connection():
    try:
        conn = psycopg2.connect(DATABASE_URL)
        return conn, psycopg2.extras.RealDictCursor
    except Exception as e:
        print(f"Database Connection Error: {e}")
        return None, None

def init_db():
    conn, _ = get_db_connection()
    if conn:
        cur = conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS contact_submissions (
                id SERIAL PRIMARY KEY,
                name VARCHAR(255) NOT NULL,
                email VARCHAR(255) NOT NULL,
                phone VARCHAR(50),
                subject VARCHAR(255),
                message TEXT NOT NULL,
                submission_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """)
        conn.commit()
        cur.close()
        conn.close()

with app.app_context():
    init_db()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/submit_contact', methods=['POST'])
def submit_contact():
    name = request.form['name']
    email = request.form['email']
    phone = request.form.get('phone')
    subject = request.form.get('subject')
    message = request.form['message']

    conn, _ = get_db_connection()
    if conn:
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO contact_submissions (name, email, phone, subject, message) VALUES (%s, %s, %s, %s, %s)",
            (name, email, phone, subject, message)
        )
        conn.commit()
        cur.close()
        conn.close()
        flash("Your message has been sent successfully!")
    else:
        flash("Database error. Please try again later.")
    return redirect(url_for('index'))

@app.route('/admin/messages')
def view_messages():
    conn, factory = get_db_connection()
    messages = []
    if conn:
        cur = conn.cursor(cursor_factory=factory)
        cur.execute("SELECT * FROM contact_submissions ORDER BY submission_date DESC")
        messages = cur.fetchall()
        cur.close()
        conn.close()
    return render_template('messages.html', messages=messages)

@app.errorhandler(404)
def page_not_found(e):
    return render_template('404.html'), 404

if __name__ == '__main__':
    app.run(debug=True)