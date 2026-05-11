from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3
from datetime import datetime
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

app = Flask(__name__, 
            template_folder=os.path.join(BASE_DIR, 'html'),
            static_folder=BASE_DIR,
            static_url_path='/')
app.secret_key = 'hotel_super_secret_key'

DATABASE = os.path.join(BASE_DIR, 'python', 'hotel.db')

def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/rooms')
def rooms():
    conn = get_db_connection()
    rooms_data = conn.execute('SELECT * FROM details').fetchall()
    conn.close()
    return render_template('rooms.html', rooms=rooms_data)

@app.route('/book/<room_no>', methods=['GET', 'POST'])
def book(room_no):
    if 'user' not in session:
        flash("Please log in to book a room.", "warning")
        return redirect(url_for('login'))
        
    if request.method == 'POST':
        contact = request.form['contact']
        checkin = request.form['checkin']
        checkout = request.form['checkout']
        meal = request.form['meal']
        
        # Calculate days
        in_date = datetime.strptime(checkin, '%Y-%m-%d')
        out_date = datetime.strptime(checkout, '%Y-%m-%d')
        noofdays = abs((out_date - in_date).days)
        if noofdays == 0: noofdays = 1
        
        conn = get_db_connection()
        room_details = conn.execute('SELECT RoomType, Price FROM details WHERE RoomNo = ?', (room_no,)).fetchone()
        
        if not room_details:
            flash("Room not found.", "error")
            return redirect(url_for('rooms'))
            
        room_price = room_details['Price']
        meal_cost = 1000 if meal != 'None' else 0
        
        # Smart Dynamic Pricing logic: Discount for >3 days
        discount = 0.1 if noofdays > 3 else 0
        
        subtotal = (room_price + meal_cost) * noofdays
        subtotal_discounted = subtotal * (1 - discount)
        total_cost = subtotal_discounted * 1.09 # 9% tax
        
        try:
            conn.execute('''
                INSERT INTO room (UserName, Contact, CheckIn, CheckOut, RoomType, RoomAvailable, Meal, NoOfDays, TotalCost, Status)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'Pending')
            ''', (session['user'], contact, checkin, checkout, room_details['RoomType'], room_no, meal, noofdays, total_cost))
            conn.commit()
            flash(f"Room booked successfully! Total Cost: Rs. {total_cost:.2f}", "success")
        except sqlite3.Error as e:
            flash("Booking failed.", "error")
            print(e)
        finally:
            conn.close()
        
        return redirect(url_for('dashboard'))
        
    return render_template('book.html', room_no=room_no)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        name = request.form['username']
        password = request.form['password']
        
        conn = get_db_connection()
        user = conn.execute('SELECT * FROM user WHERE Name = ? AND Password = ?', (name, password)).fetchone()
        conn.close()
        
        if user:
            session['user'] = user['Name']
            session['is_admin'] = user['IsAdmin']
            flash("Logged in successfully!", "success")
            if user['IsAdmin']:
                return redirect(url_for('admin'))
            return redirect(url_for('dashboard'))
        else:
            flash("Invalid credentials.", "error")
            
    return render_template('auth.html', action='login')

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        name = request.form['username']
        email = request.form['email']
        contact = request.form['contact']
        password = request.form['password']
        
        conn = get_db_connection()
        existing_user = conn.execute('SELECT * FROM user WHERE Name = ?', (name,)).fetchone()
        
        if existing_user:
            flash("User already exists.", "error")
        else:
            conn.execute('INSERT INTO user (Name, Email, Contact, Password) VALUES (?, ?, ?, ?)',
                         (name, email, contact, password))
            conn.commit()
            flash("Sign up successful! Please log in.", "success")
            conn.close()
            return redirect(url_for('login'))
            
        conn.close()
        
    return render_template('auth.html', action='signup')

@app.route('/dashboard')
def dashboard():
    if 'user' not in session:
        return redirect(url_for('login'))
        
    conn = get_db_connection()
    bookings = conn.execute('SELECT * FROM room WHERE UserName = ? ORDER BY id DESC', (session['user'],)).fetchall()
    conn.close()
    
    return render_template('dashboard.html', bookings=bookings)

@app.route('/request_bill/<int:id>', methods=['POST'])
def request_bill(id):
    if 'user' not in session:
        return redirect(url_for('login'))
        
    conn = get_db_connection()
    conn.execute('UPDATE room SET BillRequested = 1 WHERE id = ? AND UserName = ?', (id, session['user']))
    conn.commit()
    conn.close()
    flash("Bill requested successfully. Front desk will review.", "success")
    return redirect(url_for('dashboard'))

@app.route('/admin')
def admin():
    if 'user' not in session or not session.get('is_admin'):
        flash("Unauthorized access.", "error")
        return redirect(url_for('index'))
        
    conn = get_db_connection()
    bookings = conn.execute('SELECT * FROM room ORDER BY id DESC').fetchall()
    conn.close()
    
    return render_template('admin.html', bookings=bookings)

@app.route('/admin/action/<action>/<int:id>', methods=['POST'])
def admin_action(action, id):
    if 'user' not in session or not session.get('is_admin'):
        return redirect(url_for('index'))
        
    conn = get_db_connection()
    if action == 'approve':
        conn.execute('UPDATE room SET Status = "Approved" WHERE id = ?', (id,))
        flash("Booking approved.", "success")
    elif action == 'reject':
        conn.execute('UPDATE room SET Status = "Rejected" WHERE id = ?', (id,))
        flash("Booking rejected.", "info")
    elif action == 'checkout':
        conn.execute('UPDATE room SET Status = "Checked-Out", BillRequested = 0 WHERE id = ?', (id,))
        flash("User checked out and bill settled.", "success")
        
    conn.commit()
    conn.close()
    return redirect(url_for('admin'))

@app.route('/logout')
def logout():
    session.clear()
    flash("Logged out.", "info")
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
