import os
import pandas as pd
import plotly.graph_objects as go
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt
from flask_session import Session
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user

# Initialize Flask app
app = Flask(__name__)
app.secret_key = "your_secret_key"  # Change this for security

# 🔹 MySQL Configuration
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql://root:....../carmo_db'  # Update with your database URI
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config["SESSION_PERMANENT"] = False
app.config["SESSION_TYPE"] = "filesystem"

# Initialize SQLAlchemy, Bcrypt, and Session
db = SQLAlchemy(app)
bcrypt = Bcrypt(app)
Session(app)

# Initialize LoginManager
login_manager = LoginManager()
login_manager.login_view = "login" 
login_manager.session_protection = "strong"
login_manager.init_app(app)

# 🔹 User Model
class User(UserMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)  # Added name field
    email = db.Column(db.String, unique=True, nullable=False)
    password = db.Column(db.String, nullable=False)

    def __init__(self, name, email, password, is_admin=False):
        self.name = name
        self.email = email
        self.password = bcrypt.generate_password_hash(password).decode('utf-8')
        self.is_admin = is_admin

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# 🔹 Car Brands and Sales Data (from Code 2)
car_brands = ['Jaguar','Rolls Royce','Maruti Suzuki','Porsche','Toyota','Land Rover','Volkswagen','Bentley','Audi','Renault','Maserati','Ferrari','Ford','Mercedes','Honda','Lamborghini','Nissan','BMW','Hyundai','MG Motor','Tata Motors','Skoda','Kia','Mahindra']
years = [2022, 2023, 2024]
months = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']

# 🔹 Manually Defined Unique Monthly Sales Data for Each Brand (Ensuring 12 Months for Each) (from Code 2)
monthly_sales_data = {
    year: {brand: sales if len(sales) == 12 else sales + [sales[-1]] * (12 - len(sales))  # Fill missing months with last value
           for brand, sales in data.items()}
    for year, data in {
    2022:
    {
    "Jaguar": [600, 550, 700, 720, 606, 800, 900, 790, 1200, 750, 1050, 990],
    "Rolls Royce": [200, 180, 250, 270, 300, 320, 270, 490, 620, 250, 570, 100],
    "Maruti Suzuki": [6000, 6750, 6500, 7050, 7500, 7100, 7900, 7010, 8000, 7500, 8010, 8080],
    "Porsche": [650, 300, 450, 100, 650, 200, 450, 460, 250, 600, 700, 400],
    "Toyota": [3750, 3900, 3800, 4000, 4050, 4470, 4350, 4550, 4050, 4670, 4800, 4100],
    "Land Rover": [800, 550, 300, 650, 900, 750, 604, 806, 900, 250, 650, 1050],
    "Volkswagen": [1600, 1200, 1650, 1800, 1910, 2200, 1850, 2100, 2150, 2350, 1550, 2500],
    "Bentley": [203, 300, 320, 340, 360, 380, 400, 420, 450, 470, 490, 500],
    "Audi": [750, 800, 850, 900, 950, 1000, 950, 1050, 1150, 1100, 1250, 1350],
    "Renault": [2000, 2100, 2050, 2200, 2300, 2400, 2350, 2500, 2650, 2600, 2750, 2900],
    "Maserati": [180, 200, 250, 270, 300, 320, 350, 370, 400, 420, 450, 500],
    "Ferrari": [150, 200, 250, 300, 350, 400, 350, 450, 550, 500, 600, 700],
    "Ford": [1000, 1050, 1100, 1150, 1200, 1300, 1250, 1400, 1500, 1450, 1600, 1750],
    "Mercedes": [900, 950, 1000, 1050, 1100, 1150, 1100, 1200, 1300, 1250, 1400, 1500],
    "Honda": [2500, 2650, 2600, 2750, 2850, 3000, 2950, 3100, 3250, 3200, 3350, 3500],
    "Lamborghini": [180, 250, 300, 350, 400, 450, 400, 500, 600, 550, 650, 690],
    "Nissan": [1150, 1250, 1200, 1300, 1400, 1450, 1375, 1500, 1600, 1550, 1700, 1800],
    "BMW": [850, 900, 950, 1000, 1050, 1100, 1050, 1150, 1250, 1200, 1350, 1450],
    "Hyundai": [5850, 5750, 6250, 6500, 6750, 7000, 6900, 7250, 7500, 7250, 7750, 7000],
    "MG Motor": [1750, 1850, 1800, 1900, 1950, 2000, 1950, 2100, 2200, 2150, 2300, 2400],
    "Tata Motors": [500, 5080, 5500, 5400, 6000, 6350, 6000, 6400, 6600, 7400, 6750, 7000],
    "Skoda": [1250, 1350, 1300, 1400, 1450, 1500, 1450, 1550, 1650, 1600, 1750, 1850],
    "Kia": [4250, 4400, 4050, 4550, 4800, 4200, 4400, 4150, 4250, 4350, 4000, 4150],
    "Mahindra": [3500, 4000, 3050, 3250, 3050, 4500, 4650, 3950, 4050, 4550, 3900, 4090]
    },
    2023:{
    "Maruti Suzuki": [6000, 5750, 5500, 7000, 7500, 7000, 7000, 7000, 8000, 7500, 8000, 8000],
    "Hyundai": [5850, 5750, 6250, 6500, 6750, 7000, 6900, 7250, 7500, 7250, 7750, 7000],
    "Tata Motors": [5000, 5080, 5500, 5400, 6000, 6350, 6000, 6400, 6600, 7400, 6750, 7000],
    "Mahindra": [3500, 4000, 3050, 4250, 4050, 4700, 4650, 4450, 4650, 4550, 4900, 4090],
    "Toyota": [3750, 3900, 3800, 4000, 4050, 4470, 4350, 4550, 4050, 4670, 4800, 4100],
    "Kia": [4250, 4400, 4050, 4550, 4800, 4200, 4400, 4150, 4250, 4350, 4000, 4150],
    "Honda": [2500, 2650, 2600, 2750, 2850, 3000, 2950, 3100, 3250, 3200, 3350, 3500],
    "Volkswagen": [1600, 1700, 1650, 1800, 1900, 2000, 1950, 2100, 2250, 2150, 2350, 2500],
    "Renault": [2000, 2100, 2050, 2200, 2300, 2400, 2350, 2500, 2650, 2600, 2750, 2900],
    "Skoda": [1250, 1350, 1300, 1400, 1450, 1500, 1450, 1550, 1650, 1600, 1750, 1850],
    "Nissan": [1150, 1250, 1200, 1300, 1400, 1450, 1375, 1500, 1600, 1550, 1700, 1800],
    "MG Motor": [1750, 1850, 1800, 1900, 1950, 2000, 1950, 2100, 2200, 2150, 2300, 2400],
    "Ford": [1000, 1050, 1100, 1150, 1200, 1300, 1250, 1400, 1500, 1450, 1600, 1750],
    "Mercedes": [900, 950, 1000, 1050, 1100, 1150, 1100, 1200, 1300, 1250, 1400, 1500],
    "BMW": [850, 900, 950, 1000, 1050, 1100, 1050, 1150, 1250, 1200, 1350, 1450],
    "Audi": [750, 800, 850, 900, 950, 1000, 950, 1050, 1150, 1100, 1250, 1350],
    "Jaguar": [600, 650, 700, 750, 800, 850, 800, 900, 1000, 950, 1050, 1150],
    "Land Rover": [500, 550, 600, 650, 700, 750, 700, 800, 900, 850, 950, 1050],
    "Porsche": [250, 300, 350, 400, 450, 500, 450, 550, 650, 600, 700, 800],
    "Ferrari": [150, 200, 250, 300, 350, 400, 350, 450, 550, 500, 600, 700],
    "Lamborghini": [180, 250, 300, 350, 400, 450, 400, 500, 600, 550, 650, 690],
    "Bentley": [250, 300, 320, 340, 360, 380, 400, 420, 450, 470, 490, 500],
    "Rolls Royce": [200, 180, 250, 270, 300, 350, 370, 390, 420, 450, 470, 500],
    "Maserati": [180, 200, 250, 270, 300, 320, 350, 370, 400, 420, 450, 500]
    },
    2024: {
    "Maruti Suzuki": [6200, 5400, 3600, 5800, 5900, 6200, 6300, 6500, 6700, 6900, 7100, 7400],
    "Hyundai": [3200, 3300, 3400, 3500, 3600, 3700, 3800, 3900, 4000, 4100, 4200, 4300],
    "Tata Motors": [2700, 2800, 2900, 3000, 3100, 3200, 3300, 3400, 3500, 3600, 3700, 3800],
    "Mahindra": [2200, 2300, 2400, 2500, 2600, 2700, 2800, 2900, 3000, 3100, 3200, 3300],
    "Toyota": [1200, 1300, 1400, 1500, 1600, 1700, 1800, 1900, 2000, 2100, 2200, 2300],
    "Kia": [1700, 1800, 1900, 2000, 2100, 2200, 2300, 2400, 2500, 2600, 2700, 2800],
    "Honda": [1100, 1200, 1300, 1400, 1500, 1600, 1700, 1800, 1900, 2000, 2100, 2200],
    "Volkswagen": [600, 700, 800, 900, 1000, 1100, 1200, 1300, 1400, 1500, 1600, 1700],
    "Renault": [800, 900, 1000, 1100, 1200, 1300, 1400, 1500, 1600, 1700, 1800, 1900],
    "Skoda": [500, 600, 700, 800, 900, 1000, 1100, 1200, 1300, 1400, 1500, 1600],
    "Nissan": [450, 550, 650, 750, 850, 950, 1050, 1150, 1250, 1350, 1450, 1550],
    "MG Motor": [700, 800, 900, 1000, 1100, 1200, 1300, 1400, 1500, 1600, 1700, 1800],
    "Ford": [300, 350, 400, 450, 500, 550, 600, 650, 700, 750, 800, 850],
    "Mercedes": [250, 300, 350, 400, 450, 500, 550, 600, 650, 700, 750, 800],
    "BMW": [220, 260, 300, 340, 380, 420, 460, 500, 540, 580, 620, 660],
    "Audi": [190, 230, 270, 310, 350, 390, 430, 470, 510, 550, 590, 630],
    "Jaguar": [160, 200, 240, 280, 320, 360, 400, 440, 480, 520, 560, 600],
    "Land Rover": [140, 180, 220, 260, 300, 340, 380, 420, 460, 500, 540, 580],
    "Porsche": [120, 160, 200, 240, 280, 320, 360, 400, 440, 480, 500, 500],  # Max 500
    "Ferrari": [100, 140, 180, 220, 260, 300, 340, 380, 420, 460, 500, 500],  # Max 500
    "Lamborghini": [90, 130, 170, 210, 250, 290, 310, 350, 390, 430, 470, 500],  # Max 500
    "Bentley": [70, 110, 150, 190, 230, 270, 310, 350, 390, 430, 470, 500],  # Max 500
    "Rolls Royce": [50, 90, 130, 170, 210, 250, 290, 330, 370, 400, 450, 500],  # Max 500
    "Maserati": [40, 80, 120, 160, 200, 240, 280, 320, 360, 400, 450, 500],  # Max 500
    }
    }.items()
}

# ✅ Generates Yearly Comparison Bar Chart (from Code 2)
def generate_yearly_graph(year):
    df = pd.DataFrame([
        {'Brand': brand, 'Sales': sum(monthly_sales_data[year].get(brand, [0]))} for brand in car_brands
    ])

    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=df['Brand'],
        y=df['Sales'],
        marker=dict(
            color=df['Sales'],
            colorscale='Purples',
            line=dict(width=1, color='black'),
        ),
        text=df['Sales'],
        textposition='outside',
        hoverinfo="text",
        name=f"Car Sales {year}",
    ))

    fig.update_layout(
        title=f"Car Sales Comparison - {year}",
        plot_bgcolor="white",
        xaxis=dict(title="Brand", showgrid=False, tickangle=-45),
        yaxis=dict(
            title="Total Sales",
            showgrid=True,
            range=[0, max(df['Sales']) + 2000],  # Expanding the y-axis even further
        ),
        height=800,# Reduce space between bars
        bargap=0.1,
        clickmode='event',
        dragmode=False
    )

    return fig.to_html(full_html=False, include_plotlyjs='cdn', config={'displayModeBar': False})

# ✅ Generates Brand-Specific Sales Graph for a Specific Year
def generate_brand_sales(year, brand):
    sales_data = monthly_sales_data.get(year, {}).get(brand, [])

    if len(sales_data) != 12:
        print(f"Error: {brand} in {year} has {len(sales_data)} months of data instead of 12.")
        return "Error: Data mismatch"

    df = pd.DataFrame({'Month': months[:12], 'Sales': sales_data})

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=df['Month'],
        y=df['Sales'],
        mode='lines+markers',
        line=dict(width=3, color="#FF5733"),
        marker=dict(size=8, color="#FF5733", line=dict(width=2, color="black")),
        name=f"{brand} Sales {year}"
    ))

    fig.update_layout(
        title=f"{brand} Monthly Sales ({year})",
        plot_bgcolor="white",
        xaxis=dict(title="Months", tickmode='array', tickvals=list(range(12)), ticktext=df['Month'], showgrid=False),
        yaxis=dict(title="Sales", showgrid=False),
        height=800,
        margin=dict(l=40, r=40, t=60, b=60),
        clickmode='event',
        dragmode=False
    )

    return fig.to_html(full_html=False, include_plotlyjs='cdn', config={'displayModeBar': False})

# 🔹 Home Route
@app.route('/')
def index():
    return render_template('index.html')

# 🔹 Register Route
@app.route("/signup", methods=["GET", "POST"])
def signup():
    if "user_id" in session:
        return redirect(url_for("index"))
    
    if request.method == "POST":
        username = request.form.get("name").strip()
        email = request.form.get("email").strip()
        password = request.form.get("password").strip()
        confirm_password = request.form.get("confirm_password").strip()
        
        if not username or not email or not password:
            flash("All fields are required!", "danger")
            return redirect(url_for("signup"))

        if password != confirm_password:
            flash("Passwords do not match!", "danger")
            return redirect(url_for("signup"))
        
        existing_user = User.query.filter_by(email=email).first()
        
        if existing_user:
            flash("Email already registered!", "danger")
            return redirect(url_for("signup"))

        new_user = User(name=username, email=email, password=password)
        db.session.add(new_user)
        db.session.commit()

        flash("Registration successful! You can now log in.", "success")
        return redirect(url_for("login"))

    return render_template("signup.html")

# 🔹 Login Route
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email").strip()
        password = request.form.get("password").strip()

        # Debugging: Print the email and password
        print("Attempting to log in with email:", email)
        
        user = User.query.filter_by(email=email).first()

        # Debugging: Print the user fetched from the database
        print("User  fetched from DB:", user)

        if not user:  
            flash("User  not registered! Please sign up first.", "warning")
            return redirect(url_for("signup"))

        # Check if the password matches
        if user and bcrypt.check_password_hash(user.password, password):
            login_user(user)  # Use Flask-Login's login_user
            session["user_id"] = user.id  # Store user_id in session
            session["useremail"]=user.email 
            session["username"] = user.name  # Store username for display
            session.permanent = True  # Make the session permanent
            flash("Logged in successfully!", "success")
            return redirect(url_for("index"))  # Redirect to profile

        # If password is incorrect
        flash("Invalid credentials. Please try again.", "danger")
        return redirect(url_for("login"))

    return render_template("login.html")  # Render login page for GET requests

# ✅ Add Username to Dropdown Menu
@app.context_processor
def inject_user():
    return dict(username=session.get("username"))

# 🔹 Logout Route
@app.route("/logout")
@login_required
def logout():
    logout_user()  # Use Flask-Login's logout_user
    session.clear()
    flash("Logged out successfully!", "info")
    return redirect(url_for("index"))

# 🔹 Change Password Route
@app.route('/changepassword', methods=['GET','POST'])
@login_required
def changepassword():
    if request.method == "POST":
        username = request.form.get("name").strip()
        old_password = request.form.get('oldpassword').strip()  
        new_password = request.form.get('newpassword').strip()
        confirm_password = request.form.get('confirmpassword').strip()

        if new_password != confirm_password:
            flash("New passwords do not match.", "danger")
            return redirect(url_for("changepassword"))
        
        user = User.query.get(current_user.id)

        if user and bcrypt.check_password_hash(username , user.password, old_password):
            user.password = bcrypt.generate_password_hash(new_password).decode("utf-8")
            db.session.commit()
            flash("Password changed successfully!", "success")
            return redirect(url_for("index"))
        else:
            flash("Incorrect old password.", "danger")
            return redirect(url_for("changepassword"))

    return render_template('changepassword.html')

@app.route('/username')
def get_username():
    if 'user_id' in session:
        return jsonify({'username': session['username']})
    else:
        return jsonify({'username': None})
    
# 🔹 Prevent Direct Login Attempts Without Registration
@app.route('/restricted')
def restricted():
    flash("You need to register before logging in!", "danger")
    return redirect(url_for("signup"))
    
# 🔹 Compare Page Route (Updated with Code 2's compare logic)
@app.route('/compare')
def compare():
    graphs_html = {year: generate_yearly_graph(year) for year in years}
    return render_template('compare.html', graphs_html=graphs_html, years=years)
    
# ✅ Routes for Viewing Sales of All Brands in a Specific Year
@app.route('/compare/brand-sales/<int:year>')
def all_brands_sales(year):
    if year not in years:
        return "Year not available!", 404

    graphs_html = {brand: generate_brand_sales(year, brand) for brand in car_brands}
    return render_template('brand_sales.html', graphs_html=graphs_html, year=year)

# ✅ Route for Viewing Monthly Sales of a Specific Brand in a Specific Year
@app.route('/compare/brands/<brand>/<int:year>')
def brand_sales(brand, year):
    if brand not in car_brands or year not in years:
        return "Invalid brand or year!", 404

    graph_html = generate_brand_sales(year, brand)
    return render_template('brands.html', brand_name=brand, year=year, graph_html=graph_html)    

# 🔹 Brand Page Route
@app.route('/carlogo')
def carlogo():
    return render_template('carlogo.html')

if __name__ == '__main__':
    app.run(debug=True) 