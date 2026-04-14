# """
# One-time database setup script.
# Run this ONCE with: python setup_db.py
# """
# import mysql.connector

# conn = mysql.connector.connect(
#     host='localhost',
#     user='root',
#     password='1234'
# )
# cur = conn.cursor()

# # Create database
# cur.execute('CREATE DATABASE IF NOT EXISTS hotel_db')
# cur.execute('USE hotel_db')
# print('Database hotel_db ready.')

# # Create rooms table
# cur.execute('''
#     CREATE TABLE IF NOT EXISTS rooms (
#         id INT AUTO_INCREMENT PRIMARY KEY,
#         room_type VARCHAR(50) NOT NULL,
#         price DECIMAL(10,2) NOT NULL,
#         status ENUM("Available","Booked") DEFAULT "Available"
#     )
# ''')
# print('Table rooms ready.')

# # Create bookings table
# cur.execute('''
#     CREATE TABLE IF NOT EXISTS bookings (
#         id INT AUTO_INCREMENT PRIMARY KEY,
#         customer_name VARCHAR(100) NOT NULL,
#         email VARCHAR(100) NOT NULL,
#         phone VARCHAR(20) NOT NULL,
#         room_type VARCHAR(50) NOT NULL,
#         check_in DATE NOT NULL,
#         check_out DATE NOT NULL,
#         booking_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
#     )
# ''')
# print('Table bookings ready.')

# # Insert seed rooms only if table is empty
# cur.execute('SELECT COUNT(*) FROM rooms')
# count = cur.fetchone()[0]

# if count == 0:
#     rooms = [
#         ('Standard', 999.00),
#         ('Standard', 999.00),
#         ('Standard', 999.00),
#         ('Deluxe',   1700.00),
#         ('Deluxe',   1700.00),
#         ('Deluxe',   1700.00),
#         ('Suite',    3000.00),
#         ('Suite',    3000.00),
#         ('Suite',    3000.00),
#     ]
#     cur.executemany('INSERT INTO rooms (room_type, price) VALUES (%s, %s)', rooms)
#     conn.commit()
#     print('9 rooms inserted successfully!')
# else:
#     print(f'Rooms table already has {count} rooms — skipping seed.')

# cur.close()
# conn.close()
# print('\nAll done! You can now run: python app.py')
