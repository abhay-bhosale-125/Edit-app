# ============================================================
# Royal Stay Hotel Management System
# Flask Backend - app.py
# ============================================================

from flask import Flask, render_template, request, redirect, url_for, flash, session
import mysql.connector
from datetime import datetime
import smtplib
from email.message import EmailMessage
import random


# ---- App Initialization ----
app = Flask(__name__)
app.secret_key = 'royal_stay_secret_key_2024'   # Required for sessions and flash messages

# ---- Admin Credentials (hardcoded for simplicity) ----
ADMIN_USERNAME = 'admin'
ADMIN_PASSWORD = 'admin123'

# ---- Database Configuration ----
# Change these values to match your MySQL setup
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',          # Your MySQL username
    'password': '1234',      # Your MySQL password
    'database': 'hotel_db'
}

# ---- Email Configuration ----
MAIL_USERNAME = 'abhaybhosale125@gmail.com'
MAIL_PASSWORD = 'yyrt nsuk flvb lvfx'

def send_otp_email(receiver_email, otp):
    """Send OTP to the given email address."""
    try:
        msg = EmailMessage()
        msg.set_content(f"Your Royal Stay Hotel booking verification code is: {otp}\n\nPlease enter this code to confirm your booking.")
        msg['Subject'] = 'Hotel Booking Verification Code'
        msg['From'] = MAIL_USERNAME
        msg['To'] = receiver_email

        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(MAIL_USERNAME, MAIL_PASSWORD)
        server.send_message(msg)
        server.quit()
        print(f"[SUCCESS] OTP email sent to {receiver_email}")
        return True
    except Exception as e:
        print(f"[ERROR or FALLBACK] Could not send email (Maybe credentials missing).")
        print(f"\n==============================")
        print(f"  OTP FOR {receiver_email} IS: {otp}")
        print(f"==============================\n")
        return False


def get_db():
    """Create and return a MySQL database connection."""
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        return conn
    except mysql.connector.Error as e:
        print(f"Database connection error: {e}")
        return None


# ============================================================
# HOME PAGE
# ============================================================
@app.route('/')
def index():
    """Render the home page."""
    conn = get_db()
    room_prices = {'Standard': 0, 'Deluxe': 0, 'Suite': 0} # Fallbacks
    if conn:
        try:
            cursor = conn.cursor(dictionary=True)
            # Fetch minimum price for each room type
            cursor.execute("""
                SELECT room_type, MIN(price) as min_price 
                FROM rooms 
                GROUP BY room_type
            """)
            prices = cursor.fetchall()
            for p in prices:
                room_prices[p['room_type']] = p['min_price']
        except Exception as e:
            print(f"[ERROR] Fetching room prices: {e}")
        finally:
            cursor.close()
            conn.close()
            
    return render_template('index.html', room_prices=room_prices)


# ============================================================
# ROOMS PAGE
# ============================================================
@app.route('/rooms')
def rooms():
    """Fetch all rooms from the database and display them."""
    conn = get_db()
    if not conn:
        flash('Database connection failed. Please try again later.', 'danger')
        return render_template('rooms.html', rooms=[])

    all_rooms = []
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM rooms ORDER BY price ASC")
        all_rooms = cursor.fetchall()
        cursor.close()
    except Exception as e:
        print(f"[ERROR] rooms route: {e}")
        flash(f'Error fetching rooms: {e}', 'danger')
    finally:
        conn.close()

    return render_template('rooms.html', rooms=all_rooms)


# ============================================================
# BOOK ROOM PAGE
# ============================================================
@app.route('/book', methods=['GET', 'POST'])
def book():
    """Handle room booking. GET shows form, POST processes it."""
    if request.method == 'POST':
        # Retrieve form data
        customer_name = request.form.get('customer_name', '').strip()
        email         = request.form.get('email', '').strip()
        phone         = request.form.get('phone', '').strip()
        room_type     = request.form.get('room_type', '').strip()
        check_in      = request.form.get('check_in', '').strip()
        check_out     = request.form.get('check_out', '').strip()

        # Basic validation
        if not all([customer_name, email, phone, room_type, check_in, check_out]):
            flash('Please fill in all fields.', 'warning')
            return redirect(url_for('book'))

        if check_in >= check_out:
            flash('Check-out date must be after check-in date.', 'warning')
            return redirect(url_for('book'))

        conn = get_db()
        if not conn:
            flash('Database connection failed. Please try again later.', 'danger')
            return redirect(url_for('book'))

        try:
            cursor = conn.cursor(dictionary=True)

            # Check if an available room of the selected type exists
            cursor.execute(
                "SELECT id FROM rooms WHERE room_type = %s AND status = 'Available' LIMIT 1",
                (room_type,)
            )
            available_room = cursor.fetchone()

            if not available_room:
                flash(f'Sorry! No available {room_type} rooms at the moment.', 'danger')
                return redirect(url_for('book'))

            room_id = available_room['id']

            # Store in session and generate OTP
            otp = str(random.randint(100000, 999999))
            session['booking_data'] = {
                'customer_name': customer_name,
                'email': email,
                'phone': phone,
                'room_type': room_type,
                'check_in': check_in,
                'check_out': check_out,
                'otp': otp
            }

            send_otp_email(email, otp)
            
            flash('We have sent a 6-digit verification code to your email. Please check your inbox (or terminal if testing locally).', 'info')
            return redirect(url_for('verify_otp'))

        except mysql.connector.Error as e:
            conn.rollback()
            flash(f'Booking failed: {e}', 'danger')
            return redirect(url_for('book'))
        finally:
            cursor.close()
            conn.close()

    # GET request — show the booking form with dynamic prices
    conn = get_db()
    room_prices = {'Standard': 999, 'Deluxe': 1700, 'Suite': 3000} # Fallbacks
    if conn:
        try:
            cursor = conn.cursor(dictionary=True)
            # Fetch minimum price for each room type
            cursor.execute("""
                SELECT room_type, MIN(price) as min_price 
                FROM rooms 
                GROUP BY room_type
            """)
            prices = cursor.fetchall()
            for p in prices:
                room_prices[p['room_type']] = p['min_price']
        except Exception as e:
            print(f"[ERROR] Fetching room prices: {e}")
        finally:
            cursor.close()
            conn.close()

    return render_template('book.html', room_prices=room_prices)


# ============================================================
# VERIFY OTP PAGE
# ============================================================
@app.route('/verify_otp', methods=['GET', 'POST'])
def verify_otp():
    """Verify email OTP before confirming booking."""
    if 'booking_data' not in session:
        flash('No pending booking found. Please start a new booking.', 'warning')
        return redirect(url_for('book'))

    if request.method == 'POST':
        user_otp = request.form.get('otp', '').strip()
        booking_data = session['booking_data']

        if user_otp == booking_data['otp']:
            # OTP matched, proceed with booking
            conn = get_db()
            if not conn:
                flash('Database connection failed. Please try again.', 'danger')
                return redirect(url_for('verify_otp'))
            
            try:
                cursor = conn.cursor(dictionary=True)

                # Re-check room availability
                cursor.execute(
                    "SELECT id FROM rooms WHERE room_type = %s AND status = 'Available' LIMIT 1",
                    (booking_data['room_type'],)
                )
                available_room = cursor.fetchone()

                if not available_room:
                    flash(f"Sorry! The {booking_data['room_type']} room is no longer available.", 'danger')
                    session.pop('booking_data', None)
                    return redirect(url_for('book'))

                room_id = available_room['id']

                # Insert booking record
                cursor.execute(
                    """INSERT INTO bookings (customer_name, email, phone, room_type, check_in, check_out)
                       VALUES (%s, %s, %s, %s, %s, %s)""",
                    (booking_data['customer_name'], booking_data['email'], booking_data['phone'], 
                     booking_data['room_type'], booking_data['check_in'], booking_data['check_out'])
                )

                # Mark room as Booked
                cursor.execute("UPDATE rooms SET status = 'Booked' WHERE id = %s", (room_id,))
                
                conn.commit()
                flash(f"Booking confirmed! Welcome, {booking_data['customer_name']}. Enjoy your {booking_data['room_type']} stay!", 'success')
                session.pop('booking_data', None)
                return redirect(url_for('index'))

            except mysql.connector.Error as e:
                conn.rollback()
                flash(f'Booking failed during database update: {e}', 'danger')
                return redirect(url_for('verify_otp'))
            finally:
                cursor.close()
                conn.close()
        else:
            flash('Invalid OTP. Please try again.', 'danger')

    return render_template('verify_otp.html')


# ============================================================
# ADMIN LOGIN PAGE
# ============================================================
@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    """Admin login page. Uses Flask session for security."""
    if session.get('admin_logged_in'):
        return redirect(url_for('admin_dashboard'))

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()

        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            session['admin_logged_in'] = True
            flash('Welcome back, Admin!', 'success')
            return redirect(url_for('admin_dashboard'))
        else:
            flash('Invalid username or password.', 'danger')

    return render_template('admin_login.html')


# ============================================================
# ADMIN DASHBOARD
# ============================================================
@app.route('/admin/dashboard')
def admin_dashboard():
    """Show admin dashboard with booking stats and room info."""
    # Protect the route — only allow logged-in admin
    if not session.get('admin_logged_in'):
        flash('Please log in to access the admin panel.', 'warning')
        return redirect(url_for('admin_login'))

    conn = get_db()
    if not conn:
        flash('Database connection failed.', 'danger')
        return redirect(url_for('index'))

    try:
        cursor = conn.cursor(dictionary=True)

        # Total rooms
        cursor.execute("SELECT COUNT(*) AS total FROM rooms")
        total_rooms = cursor.fetchone()['total']

        # Available rooms
        cursor.execute("SELECT COUNT(*) AS total FROM rooms WHERE status = 'Available'")
        available_rooms = cursor.fetchone()['total']

        # Total bookings
        cursor.execute("SELECT COUNT(*) AS total FROM bookings")
        total_bookings = cursor.fetchone()['total']

        # Total earnings (price * nights for each booking)
        cursor.execute("""
            SELECT COALESCE(SUM(r.price * DATEDIFF(b.check_out, b.check_in)), 0) AS total_earnings
            FROM bookings b
            JOIN rooms r ON r.room_type = b.room_type
            WHERE r.id = (
                SELECT MIN(id) FROM rooms WHERE room_type = b.room_type
            )
        """)
        total_earnings = cursor.fetchone()['total_earnings']

        # All bookings table
        cursor.execute("SELECT * FROM bookings ORDER BY booking_date DESC")
        all_bookings = cursor.fetchall()

    except mysql.connector.Error as e:
        flash(f'Error loading dashboard: {e}', 'danger')
        total_rooms = available_rooms = total_bookings = 0
        total_earnings = 0
        all_bookings = []
    finally:
        cursor.close()
        conn.close()

    return render_template(
        'admin_dashboard.html',
        total_rooms=total_rooms,
        available_rooms=available_rooms,
        total_bookings=total_bookings,
        total_earnings=total_earnings,
        all_bookings=all_bookings
    )


# ============================================================
# DELETE BOOKING (Admin only)
# ============================================================
@app.route('/admin/delete_booking/<int:booking_id>', methods=['POST'])
def delete_booking(booking_id):
    """Delete a booking and free up the corresponding room."""
    if not session.get('admin_logged_in'):
        flash('Unauthorized access.', 'danger')
        return redirect(url_for('admin_login'))

    conn = get_db()
    if not conn:
        flash('Database connection failed.', 'danger')
        return redirect(url_for('admin_dashboard'))

    try:
        cursor = conn.cursor(dictionary=True)

        # Get the booking to find which room_type to free
        cursor.execute("SELECT room_type FROM bookings WHERE id = %s", (booking_id,))
        booking = cursor.fetchone()

        if booking:
            # Delete the booking
            cursor.execute("DELETE FROM bookings WHERE id = %s", (booking_id,))

            # Free up one room of that type (set first Booked one back to Available)
            cursor.execute(
                """UPDATE rooms SET status = 'Available'
                   WHERE room_type = %s AND status = 'Booked'
                   LIMIT 1""",
                (booking['room_type'],)
            )
            conn.commit()
            flash('Booking deleted and room is now available again.', 'success')
        else:
            flash('Booking not found.', 'warning')

    except mysql.connector.Error as e:
        conn.rollback()
        flash(f'Error deleting booking: {e}', 'danger')
    finally:
        cursor.close()
        conn.close()

    return redirect(url_for('admin_dashboard'))


# ============================================================
# ADMIN — ROOMS MANAGEMENT
# ============================================================

@app.route('/admin/rooms')
def admin_rooms():
    """Show all rooms so admin can manage them."""
    if not session.get('admin_logged_in'):
        flash('Please log in to access the admin panel.', 'warning')
        return redirect(url_for('admin_login'))

    conn = get_db()
    if not conn:
        flash('Database connection failed.', 'danger')
        return redirect(url_for('admin_dashboard'))

    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM rooms ORDER BY room_type, price ASC")
        all_rooms = cursor.fetchall()
    except mysql.connector.Error as e:
        flash(f'Error loading rooms: {e}', 'danger')
        all_rooms = []
    finally:
        cursor.close()
        conn.close()

    return render_template('admin_rooms.html', all_rooms=all_rooms)


@app.route('/admin/add_room', methods=['POST'])
def admin_add_room():
    """Admin adds a new room with type and price."""
    if not session.get('admin_logged_in'):
        flash('Unauthorized access.', 'danger')
        return redirect(url_for('admin_login'))

    room_type = request.form.get('room_type', '').strip()
    price     = request.form.get('price', '').strip()

    if not room_type or not price:
        flash('Please fill in all fields.', 'warning')
        return redirect(url_for('admin_rooms'))

    try:
        price = float(price)
        if price <= 0:
            raise ValueError
    except ValueError:
        flash('Price must be a positive number.', 'warning')
        return redirect(url_for('admin_rooms'))

    conn = get_db()
    if not conn:
        flash('Database connection failed.', 'danger')
        return redirect(url_for('admin_rooms'))

    try:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO rooms (room_type, price, status) VALUES (%s, %s, 'Available')",
            (room_type, price)
        )
        conn.commit()
        flash(f'{room_type} room added successfully at ₹{price:.2f}/night!', 'success')
    except mysql.connector.Error as e:
        conn.rollback()
        flash(f'Error adding room: {e}', 'danger')
    finally:
        cursor.close()
        conn.close()

    return redirect(url_for('admin_rooms'))


@app.route('/admin/update_price/<int:room_id>', methods=['POST'])
def admin_update_price(room_id):
    """Admin updates the price of an existing room."""
    if not session.get('admin_logged_in'):
        flash('Unauthorized access.', 'danger')
        return redirect(url_for('admin_login'))

    new_price = request.form.get('price', '').strip()

    try:
        new_price = float(new_price)
        if new_price <= 0:
            raise ValueError
    except ValueError:
        flash('Please enter a valid positive price.', 'warning')
        return redirect(url_for('admin_rooms'))

    conn = get_db()
    if not conn:
        flash('Database connection failed.', 'danger')
        return redirect(url_for('admin_rooms'))

    try:
        cursor = conn.cursor()
        cursor.execute("UPDATE rooms SET price = %s WHERE id = %s", (new_price, room_id))
        conn.commit()
        flash(f'Room price updated to ₹{new_price:.2f} successfully!', 'success')
    except mysql.connector.Error as e:
        conn.rollback()
        flash(f'Error updating price: {e}', 'danger')
    finally:
        cursor.close()
        conn.close()

    return redirect(url_for('admin_rooms'))


@app.route('/admin/delete_room/<int:room_id>', methods=['POST'])
def admin_delete_room(room_id):
    """Admin deletes a room (only if it is Available)."""
    if not session.get('admin_logged_in'):
        flash('Unauthorized access.', 'danger')
        return redirect(url_for('admin_login'))

    conn = get_db()
    if not conn:
        flash('Database connection failed.', 'danger')
        return redirect(url_for('admin_rooms'))

    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT status FROM rooms WHERE id = %s", (room_id,))
        room = cursor.fetchone()

        if not room:
            flash('Room not found.', 'warning')
        elif room['status'] == 'Booked':
            flash('Cannot delete a room that is currently Booked. Cancel the booking first.', 'danger')
        else:
            cursor.execute("DELETE FROM rooms WHERE id = %s", (room_id,))
            conn.commit()
            flash('Room deleted successfully.', 'success')
    except mysql.connector.Error as e:
        conn.rollback()
        flash(f'Error deleting room: {e}', 'danger')
    finally:
        cursor.close()
        conn.close()

    return redirect(url_for('admin_rooms'))


# ============================================================
# ADMIN LOGOUT
# ============================================================
@app.route('/admin/logout')
def admin_logout():
    """Clear admin session and redirect to home."""
    session.pop('admin_logged_in', None)
    flash('You have been logged out.', 'info')
    return redirect(url_for('index'))


# ============================================================
# MY BOOKINGS (Guest lookup by email)
# ============================================================
@app.route('/my-bookings', methods=['GET', 'POST'])
def my_bookings():
    """Allow guests to look up their bookings by email address."""
    bookings = []
    searched = False
    search_email = ''

    if request.method == 'POST':
        search_email = request.form.get('email', '').strip()
        searched = True

        if not search_email:
            flash('Please enter your email address.', 'warning')
            return render_template('my_bookings.html', bookings=[], searched=False, search_email='')

        conn = get_db()
        if not conn:
            flash('Database connection failed. Please try again.', 'danger')
            return render_template('my_bookings.html', bookings=[], searched=True, search_email=search_email)

        try:
            cursor = conn.cursor(dictionary=True)
            cursor.execute(
                "SELECT * FROM bookings WHERE email = %s ORDER BY booking_date DESC",
                (search_email,)
            )
            bookings = cursor.fetchall()
            cursor.close()
        except Exception as e:
            print(f"[ERROR] my_bookings route: {e}")
            flash(f'Error fetching bookings: {e}', 'danger')
        finally:
            conn.close()

        if not bookings:
            flash(f'No bookings found for {search_email}.', 'info')

    return render_template('my_bookings.html', bookings=bookings, searched=searched, search_email=search_email)


# ============================================================
# CONTACT PAGE
# ============================================================
@app.route('/contact')
def contact():
    """Render the contact page."""
    return render_template('contact.html')


# ============================================================
# RUN THE APP
# ============================================================
if __name__ == '__main__':
    app.run(debug=True)
