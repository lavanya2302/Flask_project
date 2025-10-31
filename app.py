from flask import Flask, render_template, request, session, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime 
# IMPORTANT: Need to import the password hashing utilities
from werkzeug.security import generate_password_hash, check_password_hash


# 1. Configuration Setup
app = Flask(__name__)

# NOTE: You MUST set a SECRET_KEY for sessions to work (required for login/logout)
app.config['SECRET_KEY'] = 'your_super_secret_key_here_M_2025' 
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+mysqlconnector://root:Lavanya%4023@localhost/movie_booking_miniproject'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# 2. Initialize SQLAlchemy DB Object
db = SQLAlchemy(app)

# -------------------- 3. Define Database Models (Schema) --------------------

class Movie(db.Model):
    __tablename__ = 'movie'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    genre = db.Column(db.String(100), nullable=False)
    image = db.Column(db.String(100), nullable=False)
    rating = db.Column(db.Float, nullable=False)
    language = db.Column(db.String(50), nullable=False)
    release_date = db.Column(db.String(50), nullable=False)
    shows = db.relationship('Show', backref='movie', lazy=True) 

class User(db.Model):
    __tablename__ = 'users'
    user_id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(10), default='user')
    bookings = db.relationship('Booking', backref='user', lazy=True) 

class Theater(db.Model):
    __tablename__ = 'theaters'
    theater_id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    location = db.Column(db.String(200), nullable=False)
    shows = db.relationship('Show', backref='theater', lazy=True) 

class Show(db.Model):
    __tablename__ = 'shows'
    show_id = db.Column(db.Integer, primary_key=True)
    movie_id = db.Column(db.Integer, db.ForeignKey('movie.id'), nullable=False)
    theater_id = db.Column(db.Integer, db.ForeignKey('theaters.theater_id'), nullable=False)
    show_time = db.Column(db.DateTime, nullable=False)
    seats = db.relationship('Seat', backref='show', lazy=True)
    bookings = db.relationship('Booking', backref='show', lazy=True) 

class Seat(db.Model):
    __tablename__ = 'seats'
    seat_id = db.Column(db.Integer, primary_key=True)
    show_id = db.Column(db.Integer, db.ForeignKey('shows.show_id'), nullable=False)
    seat_number = db.Column(db.String(5), nullable=False)
    status = db.Column(db.String(10), default='available')
    booking_reference = db.relationship('Booking', backref='seat', lazy=True, uselist=False) 

class Booking(db.Model):
    __tablename__ = 'bookings'
    booking_id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.user_id'), nullable=False)
    show_id = db.Column(db.Integer, db.ForeignKey('shows.show_id'), nullable=False)
    seat_id = db.Column(db.Integer, db.ForeignKey('seats.seat_id'), nullable=False, unique=True)
    booking_time = db.Column(db.DateTime, default=datetime.utcnow)

# -------------------- 4. Centralized Movie Data (To be replaced by DB) --------------------
# NOTE: Removed string quotes from rating to align with the Float type in the Movie model
all_movies = [
    {"title": "Sunny Sanskari Ki Tulsi Kumari", "genre": "Comedy / Romantic", "image": "card_movie1.jpeg", "rating": 7.4, "language": "Hindi", "release_date": "2 Oct, 2025"},
    {"title": "Kantara: A Legend Chapter-1", "genre": "Adventure / Drama / Thriller", "image": "card_movie2.jpeg", "rating": 8.5, "language": "Kannada", "release_date": "15 Sep, 2025"},
    {"title": "Jolly LLB 3", "genre": "Comedy / Drama", "image": "card_movie3.jpeg", "rating": 7.8, "language": "Hindi", "release_date": "10 Oct, 2025"},
    {"title": "Shin Chan: The Spicy Kasukabe Dancers", "genre": "Animation / Comedy / Family", "image": "card_movie4.jpeg", "rating": 8.2, "language": "Japanese", "release_date": "5 Oct, 2025"},
    {"title": "Demon Slayer: Kimetsu no Yaiba Infinity Castle", "genre": "Action/Adventure/Anime", "image": "card_movie5.jpeg", "rating": 9.1, "language": "Japanese", "release_date": "20 Oct, 2025"},
    {"title": "Homebound", "genre": "Drama", "image": "card_movie6.jpeg", "rating": 6.9, "language": "English", "release_date": "18 Oct, 2025"},
    {"title": "Idli Kadai", "genre": "Action/Drama/Family", "image": "card_movie12.jpeg", "rating": 7.5, "language": "Tamil", "release_date": "12 Oct, 2025"},
    {"title": "One Battle After Another", "genre": "Action/Comedy/Crime/Drama/Thriller", "image": "card_movie14.jpeg", "rating": 8.0, "language": "Hindi", "release_date": "22 Oct, 2025"}
]

hardcoded_showtimes = [
    { "title": "Sunny Sanskari Ki Tulsi Kumari", "language": "Hindi", "times": ["10:00 AM", "1:00 PM", "4:00 PM"], "screen": "Screen 1" },
    { "title": "Kantara: A Legend Chapter-1", "language": "Kannada", "times": ["11:30 AM", "2:30 PM", "5:30 PM"], "screen": "Screen 2" },
    { "title": "Demon Slayer: Kimetsu no Yaiba Infinity Castle", "language": "Japanese", "times": ["12:00 PM", "3:00 PM", "6:00 PM"], "screen": "Screen 3" },
    { "title": "Idli Kadai", "language": "Tamil", "times": ["9:30 AM", "12:30 PM", "3:30 PM"], "screen": "Screen 4" }
]


# -------------------- 5. Routes --------------------

@app.route('/')
def home():
    recommended_movies = all_movies[:4]
    # Check if user is logged in for personalized experience (optional)
    is_logged_in = 'user_id' in session
    user_name = session.get('user_name', 'Guest')
    return render_template('index.html', recommended_movies=recommended_movies, is_logged_in=is_logged_in, user_name=user_name)

@app.route('/movies')
def movies():
    return render_template('movies.html', all_movies=all_movies)
    
@app.route('/movie/<title>')
def movie_detail(title):
    movie = next((m for m in all_movies if m["title"] == title), None)
    if movie:
        return render_template('movie_detail.html', movie=movie)
    return "Movie not found", 404

@app.route('/showtimes')
def showtimes():
    shows = Show.query.all()
    return render_template("showtimes.html", shows=shows)


@app.route('/select_seats/<int:show_id>')
def select_seats(show_id):
    show = Show.query.get_or_404(show_id)
    seats = Seat.query.filter_by(show_id=show_id).all()
    return render_template('seat_selection.html', seats=seats, show_id=show_id)

@app.route('/book_seats', methods=['POST'])
def book_seats():
    if 'user_id' not in session:
        return redirect(url_for('login', next=request.url))

    selected_seats = request.form.get('selected_seats', '').split(',')
    show_id = request.form.get('show_id')
    user_id = session['user_id']

    for seat_number in selected_seats:
        seat = Seat.query.filter_by(show_id=show_id, seat_number=seat_number, status='available').first()
        if seat:
            seat.status = 'booked'
            booking = Booking(user_id=user_id, show_id=show_id, seat_id=seat.seat_id)
            db.session.add(booking)

    try:
        db.session.commit()
        return redirect(url_for('profile'))  # Or booking history page
    except Exception as e:
        db.session.rollback()
        return f"Booking failed: {e}", 500





# --------- USER AUTHENTICATION ROUTES (Fully Implemented) ---------

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        
        # 1. Check if user already exists
        if User.query.filter_by(email=email).first():
            # In a real app, you would use flash messages here
            return render_template('register.html', error="An account with this email already exists.")

        # 2. Hash the password for security
        hashed_password = generate_password_hash(password, method='pbkdf2:sha256')
        new_user = User(name=name, email=email, password=hashed_password, role='user')

        # 3. Add to database
        try:
            db.session.add(new_user)
            db.session.commit()
            return redirect(url_for('login')) 
        except Exception as e:
            db.session.rollback()
            return render_template('register.html', error=f"An error occurred during registration: {e}")

    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        
        user = User.query.filter_by(email=email).first()

        if user and check_password_hash(user.password, password):
            # Login successful: Set session variables
            session['user_id'] = user.user_id
            session['user_name'] = user.name
            session['role'] = user.role
            
            # 1. Get the 'next' URL from the form hidden field or the URL parameter
            next_url = request.form.get('next') or request.args.get('next')
            
            if user.role == 'admin':
                return redirect(url_for('admin_dashboard'))
            
            # 2. If a 'next' URL was provided, redirect there. Otherwise, go home.
            if next_url:
                return redirect(next_url)
                
            return redirect(url_for('home'))
        
        # Login failed
        return render_template('login.html', error="Invalid email or password.")
    
    # GET request: Pass 'next' parameter from the URL to the template
    next_url = request.args.get('next')
    return render_template('login.html', next_url=next_url)

@app.route('/logout')
def logout():
    session.pop('user_id', None)
    session.pop('user_name', None)
    session.pop('role', None)
    return redirect(url_for('home'))

@app.route('/profile')
def profile():
    return render_template('profile.html')

# ---------------- Admin CRUD Routes ----------------
@app.route('/admin/dashboard')
def admin_dashboard():
    # Simple check to ensure only admin can access this page
    if session.get('role') != 'admin':
        return redirect(url_for('login'))
        
    movies = Movie.query.all()
    # Placeholder for a full dashboard template
    return render_template('admin_dashboard.html', movies=movies)


# -------------------- 6. Application Runner and Database Setup (CRITICAL FIX) --------------------

if __name__ == '__main__':
    # *** IMPORTANT SETUP STEP: Use app_context for DB operations ***
    with app.app_context():
        # 1. This is where the database tables are created.
        print("Creating database tables...")
        db.create_all()
        print("Tables created/checked.")
        
        # 2. Create a default admin user if one doesn't exist (for testing)
        if not User.query.filter_by(role='admin').first():
            print("Creating default admin user: admin@admin.com / adminpass")
            admin_user = User(
                name='Admin User',
                # admin@admin.com
                email='admin@admin.com',   
                # Hash the password!
                password=generate_password_hash('adminpass', method='pbkdf2:sha256'),
                role='admin'
            )
            db.session.add(admin_user)
            db.session.commit()
            print("Default admin created.")

            

    # Start the Flask application
    app.run(debug=True)
