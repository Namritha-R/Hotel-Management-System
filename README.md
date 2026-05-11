# Hotel Royal - Advanced Hotel Management System

A modern, real-world web application for luxury hotel management. This project resolves common friction points in hotel booking by providing transparent upfront dynamic pricing and a seamless post-booking guest portal. 

## 🌟 Key Features
- **Zero-Friction Guest Portal**: Guests can view real-time booking statuses and instantly "Request Bill" from their dashboard, directly alerting the front desk.
- **Smart Dynamic Pricing**: Calculates total costs upfront (including meals and 9% tax) with zero hidden fees. Automatically applies a 10% discount for stays longer than 3 days!
- **Admin Dashboard**: Full-fledged portal for staff to Approve/Reject bookings, monitor bill requests, and finalize checkouts.
- **Clean Architecture**: Separated frontend (`html`, `images`) and backend (`python`) logic for maximum maintainability.

## 💻 Tech Stack
- **Backend:** Python, Flask
- **Database:** SQLite
- **Frontend:** HTML5, Vanilla CSS (Glassmorphism & Custom Palettes)
- **Design:** AI-Generated premium aesthetics

## 🚀 How to Run Locally

### 1. Install Dependencies
Make sure you have Python installed, then run:
```bash
pip install -r requirements.txt
```

### 2. Initialize the Database
If you need to create a fresh database with the admin account, run the initialization script:
```bash
python python/init_new_db.py
```
*(Default Admin Login: Username: `admin`, Password: `admin123`)*

### 3. Start the Server
Run the Flask application:
```bash
python python/app.py
```

### 4. Open in Browser
Navigate to `http://localhost:5000` in your web browser.
