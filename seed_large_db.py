import sqlite3
import random
from datetime import datetime, timedelta

DB_PATH = 'travel.db'

def seed_database():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    print("Clearing existing data...")
    # Clear existing data to prevent duplicates or ID conflicts
    cursor.execute("DELETE FROM Payment")
    cursor.execute("DELETE FROM Booking")
    cursor.execute("DELETE FROM Flight")
    cursor.execute("DELETE FROM Hotel")
    cursor.execute("DELETE FROM Car")
    cursor.execute("DELETE FROM Experience")
    cursor.execute("DELETE FROM Customer")

    print("Generating large realistic dataset...")

    # 1. Customers
    first_names = ['Rahul', 'Priya', 'Amit', 'Sneha', 'Rishabh', 'Neha', 'Vikram', 'Pooja', 'Arjun', 'Anjali', 'Karan', 'Simran', 'Rohan', 'Divya', 'Aman', 'Kavya']
    last_names = ['Sharma', 'Singh', 'Verma', 'Roy', 'Patel', 'Gupta', 'Kumar', 'Das', 'Jain', 'Mehta', 'Reddy', 'Nair']
    cities = ['Delhi', 'Mumbai', 'Bangalore', 'Kolkata', 'Chennai', 'Hyderabad', 'Pune', 'Goa', 'Jaipur', 'Ahmedabad', 'Kochi']

    customers = []
    for i in range(101, 300): # ~200 customers
        name = f"{random.choice(first_names)} {random.choice(last_names)}"
        email = f"{name.lower().replace(' ', '.')}{i}@mail.com"
        phone = f"9{random.randint(100000000, 999999999)}"
        city = random.choice(cities)
        trip_points = random.randint(0, 5000)
        customers.append((i, name, email, phone, city, trip_points))
    
    cursor.executemany("INSERT INTO Customer (Cust_ID, Name, Email, Phone, City, Trip_Points) VALUES (?, ?, ?, ?, ?, ?)", customers)

    # 2. Flights
    airlines = ['IndiGo', 'Air India', 'Vistara', 'SpiceJet', 'Emirates', 'British Airways', 'Singapore Airlines', 'Qatar Airways', 'Lufthansa']
    flights = []
    flight_id = 2001
    
    # Generate dates next 30 days
    base_date = datetime.today()
    
    for _ in range(800): # 800 flights
        airline = random.choice(airlines)
        source = random.choice(cities)
        dest = random.choice(cities)
        while dest == source:
            dest = random.choice(cities)
        
        days_ahead = random.randint(1, 30)
        dep_date = (base_date + timedelta(days=days_ahead)).strftime('%Y-%m-%d')
        
        # Price depends on airline (Premium vs budget)
        base_price = random.randint(30, 150) * 100
        if airline in ['Emirates', 'British Airways', 'Lufthansa', 'Vistara']:
            base_price += 4000
            
        rating = round(random.uniform(3.8, 5.0), 1)
        reviews_count = random.randint(20, 800)
        seats = random.randint(0, 150)
        flights.append((flight_id, airline, source, dest, dep_date, float(base_price), rating, reviews_count, seats))
        flight_id += 1
        
    cursor.executemany("INSERT INTO Flight (Flight_ID, Airline, Source_City, Dest_City, Dep_Date, Price, Rating, Reviews_Count, Seats_Available) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)", flights)

    # 3. Hotels
    hotel_brands = ['Taj', 'Radisson Blu', 'ITC', 'Hyatt', 'The Leela', 'JW Marriott', 'Novotel', 'Hilton', 'Holiday Inn', 'Ritz-Carlton', 'Oberoi', 'Trident']
    room_types = ['Standard', 'Deluxe', 'Premium', 'Suite', 'Presidential']
    hotels = []
    hotel_id = 3001
    
    for _ in range(500): # 500 hotels
        brand = random.choice(hotel_brands)
        suffix = random.choice(['Palace', 'Resort & Spa', 'Grand', 'Express', 'City Centre', 'Downtown'])
        hotel_name = f"{brand} {suffix}"
        city = random.choice(cities)
        room = random.choice(room_types)
        
        price = 0
        if room == 'Standard': price = random.randint(2, 4) * 1000
        elif room == 'Deluxe': price = random.randint(5, 8) * 1000
        elif room == 'Premium': price = random.randint(9, 15) * 1000
        elif room == 'Suite': price = random.randint(16, 25) * 1000
        else: price = random.randint(30, 50) * 1000
            
        rating = round(random.uniform(3.5, 5.0), 1)
        reviews_count = random.randint(10, 1000)
        rooms = random.randint(0, 30)
        hotels.append((hotel_id, hotel_name, city, room, float(price), rating, reviews_count, rooms))
        hotel_id += 1
        
    cursor.executemany("INSERT INTO Hotel (Hotel_ID, Hotel_Name, City, Room_Type, Price, Rating, Reviews_Count, Rooms_Available) VALUES (?, ?, ?, ?, ?, ?, ?, ?)", hotels)

    # 4. Cars
    car_models = [('Honda City', 'Sedan'), ('Toyota Innova', 'SUV'), ('Hyundai Creta', 'SUV'), ('Maruti Swift', 'Hatchback'), ('Mahindra Thar', 'SUV'), ('Ford Endeavour', 'SUV'), ('Tata Nexon', 'SUV'), ('Kia Seltos', 'SUV'), ('BMW 3 Series', 'Sedan'), ('Mercedes C-Class', 'Sedan'), ('Audi A4', 'Sedan'), ('Jeep Compass', 'SUV'), ('MG Hector', 'SUV')]
    cars = []
    car_id = 4001
    
    for _ in range(400): # 400 cars
        car_choice = random.choice(car_models)
        model = car_choice[0]
        c_type = car_choice[1]
        city = random.choice(cities)
        avail = random.choice(['Yes', 'Yes', 'Yes', 'No']) # 75% available
        
        price = random.randint(10, 40) * 100
        if model in ['BMW 3 Series', 'Mercedes C-Class', 'Audi A4']:
            price += 5000
            
        cars.append((car_id, model, c_type, city, float(price), avail))
        car_id += 1

    cursor.executemany("INSERT INTO Car (Car_ID, Model, Car_Type, City, Price_Per_Day, Is_Available) VALUES (?, ?, ?, ?, ?, ?)", cars)

    # 4.5 Experiences
    exp_names = ['City Heritage Tour', 'Scuba Diving Adventure', 'Desert Safari', 'Mountain Trekking', 'Museum Pass', 'Culinary Food Walk', 'Sunset Cruise', 'Helicopter Ride']
    durations = ['2 Hours', '4 Hours', 'Half Day', 'Full Day', '3 Days', '1 Hour']
    experiences = []
    exp_id = 8001
    
    for _ in range(200): # 200 experiences
        name = random.choice(exp_names)
        city = random.choice(cities)
        duration = random.choice(durations)
        price = random.randint(10, 50) * 100
        rating = round(random.uniform(4.0, 5.0), 1)
        reviews_count = random.randint(5, 500)
        
        experiences.append((exp_id, name, city, duration, float(price), rating, reviews_count))
        exp_id += 1
        
    cursor.executemany("INSERT INTO Experience (Exp_ID, Name, City, Duration, Price, Rating, Reviews_Count) VALUES (?, ?, ?, ?, ?, ?, ?)", experiences)

    # 5. Seed some past bookings to make dashboard look alive
    bookings = []
    payments = []
    booking_id = 5001
    payment_id = 6001
    
    services = ['Flight', 'Hotel', 'Car']
    
    for _ in range(50):
        c_id = random.choice(customers)[0] # Grab random customer
        s_type = random.choice(services)
        
        cost = 0
        s_id = 0
        if s_type == 'Flight':
            f = random.choice(flights)
            s_id = f[0]; cost = f[5]
        elif s_type == 'Hotel':
            h = random.choice(hotels)
            s_id = h[0]; cost = h[4]
        else:
            c = random.choice(cars)
            s_id = c[0]; cost = c[3]
            
        past_date = (base_date - timedelta(days=random.randint(1, 60))).strftime('%Y-%m-%d')
        
        bookings.append((booking_id, c_id, s_type, s_id, past_date, cost))
        payments.append((payment_id, booking_id, cost, random.choice(['Credit Card', 'UPI', 'Debit Card', 'Net Banking'])))
        
        booking_id += 1
        payment_id += 1
        
    cursor.executemany("INSERT INTO Booking (Booking_ID, Cust_ID, Service_Type, Service_ID, Book_Date, Total_Cost) VALUES (?, ?, ?, ?, ?, ?)", bookings)
    cursor.executemany("INSERT INTO Payment (Payment_ID, Booking_ID, Amount_Paid, Pay_Mode) VALUES (?, ?, ?, ?)", payments)

    conn.commit()
    conn.close()
    print("Successfully imported realistic big dataset! Added 800 Flights, 500 Hotels, 400 Cars, and 200 Customers.")

if __name__ == '__main__':
    seed_database()
