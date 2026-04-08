import sqlite3
import json
from flask import Flask, render_template, request, url_for, flash, redirect, session
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.config['SECRET_KEY'] = 'mufasa_premium_secret_key_999'

def get_db_connection():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/register', methods=('GET', 'POST'))
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        if not username or not password:
            flash('Username and password are required.')
        else:
            conn = get_db_connection()
            try:
                conn.execute('INSERT INTO users (username, password_hash) VALUES (?, ?)',
                             (username, generate_password_hash(password)))
                conn.commit()
                flash('Registration successful. Please log in.')
                return redirect(url_for('login'))
            except sqlite3.IntegrityError:
                flash(f'User {username} is already registered.')
            finally:
                conn.close()

    return render_template('register.html')

@app.route('/login', methods=('GET', 'POST'))
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        conn = get_db_connection()
        user = conn.execute('SELECT * FROM users WHERE username = ?', (username,)).fetchone()
        conn.close()

        if user is None or not check_password_hash(user['password_hash'], password):
            flash('Invalid credentials.')
        else:
            session['user_id'] = user['id']
            session['username'] = user['username']
            return redirect(url_for('dashboard'))

    return render_template('login.html')

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
        
    conn = get_db_connection()
    procedures = conn.execute('SELECT * FROM procedures WHERE user_id = ? ORDER BY created_at DESC', (session['user_id'],)).fetchall()
    conn.close()
    
    return render_template('dashboard.html', procedures=procedures)

@app.route('/generate', methods=('GET', 'POST'))
def generate():
    if 'user_id' not in session:
        return redirect(url_for('login'))
        
    if request.method == 'POST':
        product_name = request.form['product_name']
        materials = request.form['materials']
        standards = request.form['standards']
        twin = request.form.get('digital_twin', 'Standard Simulation')
        
        # AQIA Intelligence Generation Mock
        title = f"AQIA Report: {product_name}"
        content = f"""
        <div class="report-document">
            <h1>Autonomous Quality Intelligence Framework: {product_name}</h1>
            <p><strong>Context Variables:</strong> {materials} <br> <strong>Compliance:</strong> {standards} <br> <strong>Simulation:</strong> {twin}</p>
            
            <h2>1. Dynamic Quality Control Architecture</h2>
            <div class="report-item-box">
                <p>Deploying continuous Statistical Process Control (SPC). Incoming materials inspected via automated spectroscopy. In-line scanners connected to control loops ensuring zero-defect limits.</p>
            </div>

            <h2>2. AI-Generated Checklists</h2>
            <ul>
                <li><strong>Machine Calibration:</strong> Autonomic sensor verification before shift start.</li>
                <li><strong>Raw Material Checks:</strong> IoT monitoring of storage conditions.</li>
            </ul>

            <h2>3. Testing Protocol Engine</h2>
            <table>
                <tr><th>Protocol</th><th>Methodology</th><th>Threshold</th></tr>
                <tr><td>Mechanical Stress</td><td>Multi-axis Vibe Table</td><td>Zero housing deformation</td></tr>
                <tr><td>High-Pot testing</td><td>Continuous 5kV Sweep</td><td>Leakage &lt; 1mA</td></tr>
            </table>

            <h2>4. Predictive Risk & Defect Prevention</h2>
            <div class="report-item-box" style="border-getColor: #e74c3c;">
                <strong>Top Predicted Failure Mode:</strong> Micro-fractures during final assembly.<br>
                <em>Root Cause (5-Why):</em> Tool pressure variance &rarr; Sensor Lag &rarr; Network Latency.<br>
                <em>CAPA:</em> Auto-calibrate torque drivers locally to bypass network latency.
            </div>

            <h2>5. Digital Twin & Simulation Insight ({twin})</h2>
            <p>Running 10,000 Monte Carlo simulations. The current conveyor speeds yield a 0.2% probability of defect. <strong>Action:</strong> Decrease feed rate by 3% for +0.15% yield gain.</p>

        </div>
        """
        
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute('INSERT INTO procedures (user_id, title, content) VALUES (?, ?, ?)',
                     (session['user_id'], title, content))
        conn.commit()
        proc_id = cur.lastrowid
        conn.close()
        
        return redirect(url_for('view_report', id=proc_id))
        
    return render_template('generate.html')

@app.route('/reports/<int:id>')
def view_report(id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
        
    conn = get_db_connection()
    procedure = conn.execute('SELECT * FROM procedures WHERE id = ?', (id,)).fetchone()
    conn.close()
    
    if procedure is None or procedure['user_id'] != session['user_id']:
        flash('Report not found or unauthorized access.')
        return redirect(url_for('dashboard'))
        
    return render_template('report.html', procedure=procedure)

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True, port=3000)
