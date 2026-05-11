import sqlite3
import os

DB_NAME = "HotelWeb/hotel.db"

def init_db():
    if os.path.exists(DB_NAME):
        os.remove(DB_NAME)

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    # Create user table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS user (
        Name TEXT PRIMARY KEY,
        Email TEXT,
        Contact TEXT,
        Password TEXT,
        IsAdmin INTEGER DEFAULT 0
    )
    """)

    # Create details (rooms) table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS details (
        Floor TEXT,
        RoomNo TEXT PRIMARY KEY,
        RoomType TEXT,
        Price REAL
    )
    """)

    # Create room (booking) table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS room (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        UserName TEXT,
        Contact TEXT,
        CheckIn TEXT,
        CheckOut TEXT,
        RoomType TEXT,
        RoomAvailable TEXT,
        Meal TEXT,
        NoOfDays INTEGER,
        Status TEXT DEFAULT 'Pending',
        BillRequested INTEGER DEFAULT 0,
        TotalCost REAL
    )
    """)

    # Insert default admin user
    cursor.execute("INSERT INTO user (Name, Email, Contact, Password, IsAdmin) VALUES ('admin', 'admin@hotel.com', '0000000000', 'admin123', 1)")
    
    # Insert some dummy rooms since old ones are gone
    rooms_data = [
        ('1', '101', 'Single', 2000.0),
        ('1', '102', 'Double', 3000.0),
        ('2', '201', 'Suite', 5000.0),
        ('2', '202', 'Suite', 5000.0)
    ]
    cursor.executemany("INSERT INTO details (Floor, RoomNo, RoomType, Price) VALUES (?, ?, ?, ?)", rooms_data)

    conn.commit()
    conn.close()

if __name__ == "__main__":
    init_db()
    print("Upgraded Database initialized successfully.")
