import sqlite3
import os

DB_PATH = 'travel.db'

def init_db():
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
        
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Create Tables
    cursor.execute('''
        CREATE TABLE Customer (
            Cust_ID INTEGER PRIMARY KEY AUTOINCREMENT,
            Name TEXT NOT NULL,
            Email TEXT UNIQUE NOT NULL,
            Phone TEXT,
            City TEXT,
            Trip_Points INTEGER DEFAULT 0
        )
    ''')

    cursor.execute('''
        CREATE TABLE Flight (
            Flight_ID INTEGER PRIMARY KEY AUTOINCREMENT,
            Airline TEXT NOT NULL,
            Source_City TEXT NOT NULL,
            Dest_City TEXT NOT NULL,
            Dep_Date TEXT NOT NULL,
            Price REAL NOT NULL,
            Rating REAL DEFAULT 4.5,
            Reviews_Count INTEGER DEFAULT 120,
            Seats_Available INTEGER DEFAULT 60
        )
    ''')

    cursor.execute('''
        CREATE TABLE Hotel (
            Hotel_ID INTEGER PRIMARY KEY AUTOINCREMENT,
            Hotel_Name TEXT NOT NULL,
            City TEXT NOT NULL,
            Room_Type TEXT NOT NULL,
            Price REAL NOT NULL,
            Rating REAL DEFAULT 4.5,
            Reviews_Count INTEGER DEFAULT 80,
            Rooms_Available INTEGER DEFAULT 10
        )
    ''')

    cursor.execute('''
        CREATE TABLE Experience (
            Exp_ID INTEGER PRIMARY KEY AUTOINCREMENT,
            Name TEXT NOT NULL,
            City TEXT NOT NULL,
            Duration TEXT,
            Price REAL NOT NULL,
            Rating REAL DEFAULT 4.8,
            Reviews_Count INTEGER DEFAULT 50
        )
    ''')

    cursor.execute('''
        CREATE TABLE Car (
            Car_ID INTEGER PRIMARY KEY AUTOINCREMENT,
            Model TEXT NOT NULL,
            Car_Type TEXT NOT NULL,
            City TEXT NOT NULL,
            Price_Per_Day REAL NOT NULL,
            Is_Available TEXT CHECK(Is_Available IN ('Yes', 'No')) DEFAULT 'Yes'
        )
    ''')

    cursor.execute('''
        CREATE TABLE Booking (
            Booking_ID INTEGER PRIMARY KEY AUTOINCREMENT,
            Cust_ID INTEGER NOT NULL,
            Service_Type TEXT NOT NULL,
            Service_ID INTEGER NOT NULL,
            Book_Date TEXT NOT NULL,
            Total_Cost REAL NOT NULL,
            FOREIGN KEY (Cust_ID) REFERENCES Customer(Cust_ID) ON DELETE CASCADE
        )
    ''')

    cursor.execute('''
        CREATE TABLE Payment (
            Payment_ID INTEGER PRIMARY KEY AUTOINCREMENT,
            Booking_ID INTEGER NOT NULL,
            Amount_Paid REAL NOT NULL,
            Pay_Mode TEXT NOT NULL,
            FOREIGN KEY (Booking_ID) REFERENCES Booking(Booking_ID) ON DELETE CASCADE
        )
    ''')

    cursor.execute('CREATE INDEX idx_booking_cust ON Booking(Cust_ID)')
    cursor.execute('CREATE INDEX idx_booking_service ON Booking(Service_ID)')

    # Insert Data
    customers = [
        (101, 'Rahul Sharma', 'rahul@mail.com', '9876543210', 'Delhi'),
        (102, 'Priya Singh', 'priya@mail.com', '8765432109', 'Mumbai'),
        (103, 'Amit Verma', 'amit@mail.com', '7654321098', 'Bangalore'),
        (104, 'Sneha Roy', 'sneha@mail.com', '6543210987', 'Kolkata'),
        (105, 'John Doe', 'john@mail.com', '5432109876', 'Goa')
    ]
    cursor.executemany("INSERT INTO Customer (Cust_ID, Name, Email, Phone, City) VALUES (?, ?, ?, ?, ?)", customers)

    flights = [
        (201, 'IndiGo', 'Delhi', 'Goa', '2023-12-10', 5000.00),
        (202, 'Air India', 'Mumbai', 'Delhi', '2023-12-11', 4500.00),
        (203, 'SpiceJet', 'Bangalore', 'Mumbai', '2023-12-12', 3000.00),
        (204, 'Vistara', 'Delhi', 'Bangalore', '2023-12-15', 6000.00),
        (205, 'GoFirst', 'Kolkata', 'Delhi', '2023-12-20', 4000.00)
    ]
    cursor.executemany("INSERT INTO Flight (Flight_ID, Airline, Source_City, Dest_City, Dep_Date, Price) VALUES (?, ?, ?, ?, ?, ?)", flights)

    hotels = [
        (301, 'Taj Palace', 'Mumbai', 'Deluxe', 8000.00),
        (302, 'Radisson Blu', 'Delhi', 'Standard', 5000.00),
        (303, 'ITC Royal', 'Kolkata', 'Suite', 10000.00),
        (304, 'Hyatt', 'Goa', 'Deluxe', 7000.00),
        (305, 'Leela', 'Bangalore', 'Standard', 6000.00)
    ]
    cursor.executemany("INSERT INTO Hotel (Hotel_ID, Hotel_Name, City, Room_Type, Price) VALUES (?, ?, ?, ?, ?)", hotels)

    cars = [
        (401, 'Honda City', 'Sedan', 'Delhi', 1500.00, 'Yes'),
        (402, 'Toyota Innova', 'SUV', 'Mumbai', 2000.00, 'No'),
        (403, 'Hyundai Creta', 'SUV', 'Goa', 1800.00, 'Yes'),
        (404, 'Maruti Swift', 'Hatchback', 'Bangalore', 1000.00, 'Yes'),
        (405, 'Mahindra Thar', 'SUV', 'Delhi', 2500.00, 'Yes')
    ]
    cursor.executemany("INSERT INTO Car (Car_ID, Model, Car_Type, City, Price_Per_Day, Is_Available) VALUES (?, ?, ?, ?, ?, ?)", cars)

    experiences = [
        (801, 'Eiffel Tower Tour', 'Paris', '3 Hours', 2500.00),
        (802, 'Scuba Diving', 'Goa', '4 Hours', 3000.00),
        (803, 'City Heritage Walk', 'Delhi', '2 Hours', 500.00),
        (804, 'Desert Safari', 'Dubai', '6 Hours', 6000.00),
        (805, 'Bollywood Studio Tour', 'Mumbai', 'Half Day', 2000.00)
    ]
    cursor.executemany("INSERT INTO Experience (Exp_ID, Name, City, Duration, Price) VALUES (?, ?, ?, ?, ?)", experiences)

    bookings = [
        (501, 101, 'Flight', 201, '2023-11-25', 5000.00),
        (502, 102, 'Hotel', 301, '2023-11-26', 8000.00),
        (503, 105, 'Car', 403, '2023-11-27', 3600.00),
        (504, 103, 'Flight', 204, '2023-11-28', 6000.00),
        (505, 101, 'Hotel', 304, '2023-11-29', 7000.00)
    ]
    # Use explicit columns for booking since Booking_ID is autoincrement but we are providing it for historical data
    cursor.executemany("INSERT INTO Booking (Booking_ID, Cust_ID, Service_Type, Service_ID, Book_Date, Total_Cost) VALUES (?, ?, ?, ?, ?, ?)", bookings)

    payments = [
        (601, 501, 5000.00, 'Credit Card'),
        (602, 502, 8000.00, 'UPI'),
        (603, 503, 3600.00, 'Debit Card'),
        (604, 504, 6000.00, 'Net Banking'),
        (605, 505, 7000.00, 'UPI')
    ]
    cursor.executemany("INSERT INTO Payment (Payment_ID, Booking_ID, Amount_Paid, Pay_Mode) VALUES (?, ?, ?, ?)", payments)

    # Create Views
    cursor.execute('''
        CREATE VIEW Customer_Booking_History AS
        SELECT c.Name AS Customer_Name, b.Booking_ID, b.Service_Type, b.Book_Date, b.Total_Cost
        FROM Customer c
        JOIN Booking b ON c.Cust_ID = b.Cust_ID
    ''')

    cursor.execute('''
        CREATE VIEW Available_Cars AS
        SELECT Car_ID, Model AS Car_Model, City, Price_Per_Day 
        FROM Car 
        WHERE Is_Available = 'Yes'
    ''')

    # Create Trigger logic using Python function since standard SQLite triggers don't easily do cross-table updates conditionally out of the box in this python version without PRAGMA foreign_keys=on, wait they do!
    cursor.execute('''
        CREATE VIEW revenue_by_service AS
        SELECT Service_Type, SUM(Total_Cost) as Total_Revenue
        FROM Booking
        GROUP BY Service_Type
    ''')

    cursor.execute('''
        CREATE TRIGGER UpdateCarStatus
        AFTER INSERT ON Booking
        FOR EACH ROW
        WHEN NEW.Service_Type = 'Car'
        BEGIN
            UPDATE Car SET Is_Available = 'No' WHERE Car_ID = NEW.Service_ID;
        END;
    ''')

    cursor.execute('''
        CREATE TRIGGER UpdateFlightSeats
        AFTER INSERT ON Booking
        FOR EACH ROW
        WHEN NEW.Service_Type = 'Flight'
        BEGIN
            UPDATE Flight SET Seats_Available = Seats_Available - 1 WHERE Flight_ID = NEW.Service_ID AND Seats_Available > 0;
        END;
    ''')

    cursor.execute('''
        CREATE TRIGGER UpdateHotelRooms
        AFTER INSERT ON Booking
        FOR EACH ROW
        WHEN NEW.Service_Type = 'Hotel'
        BEGIN
            UPDATE Hotel SET Rooms_Available = Rooms_Available - 1 WHERE Hotel_ID = NEW.Service_ID AND Rooms_Available > 0;
        END;
    ''')

    conn.commit()
    conn.close()
    print("Database initialized successfully at", DB_PATH)

if __name__ == '__main__':
    init_db()
