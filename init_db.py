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
            Cust_ID INTEGER PRIMARY KEY,
            Name TEXT NOT NULL,
            Email TEXT UNIQUE,
            Phone TEXT,
            City TEXT
        )
    ''')

    cursor.execute('''
        CREATE TABLE Flight (
            Flight_ID INTEGER PRIMARY KEY,
            Airline TEXT,
            Source_City TEXT,
            Dest_City TEXT,
            Dep_Date TEXT,
            Price REAL
        )
    ''')

    cursor.execute('''
        CREATE TABLE Hotel (
            Hotel_ID INTEGER PRIMARY KEY,
            Hotel_Name TEXT,
            City TEXT,
            Room_Type TEXT,
            Price REAL
        )
    ''')

    cursor.execute('''
        CREATE TABLE Car (
            Car_ID INTEGER PRIMARY KEY,
            Model TEXT,
            City TEXT,
            Price_Per_Day REAL,
            Is_Available TEXT CHECK(Is_Available IN ('Yes', 'No'))
        )
    ''')

    cursor.execute('''
        CREATE TABLE Booking (
            Booking_ID INTEGER PRIMARY KEY AUTOINCREMENT,
            Cust_ID INTEGER,
            Service_Type TEXT,
            Service_ID INTEGER,
            Book_Date TEXT,
            Total_Cost REAL,
            FOREIGN KEY (Cust_ID) REFERENCES Customer(Cust_ID)
        )
    ''')

    cursor.execute('''
        CREATE TABLE Payment (
            Payment_ID INTEGER PRIMARY KEY AUTOINCREMENT,
            Booking_ID INTEGER,
            Amount_Paid REAL,
            Pay_Mode TEXT,
            FOREIGN KEY (Booking_ID) REFERENCES Booking(Booking_ID) ON DELETE CASCADE
        )
    ''')

    # Insert Data
    customers = [
        (101, 'Rahul Sharma', 'rahul@mail.com', '9876543210', 'Delhi'),
        (102, 'Priya Singh', 'priya@mail.com', '8765432109', 'Mumbai'),
        (103, 'Amit Verma', 'amit@mail.com', '7654321098', 'Bangalore'),
        (104, 'Sneha Roy', 'sneha@mail.com', '6543210987', 'Kolkata'),
        (105, 'John Doe', 'john@mail.com', '5432109876', 'Goa')
    ]
    cursor.executemany("INSERT INTO Customer VALUES (?, ?, ?, ?, ?)", customers)

    flights = [
        (201, 'IndiGo', 'Delhi', 'Goa', '2023-12-10', 5000.00),
        (202, 'Air India', 'Mumbai', 'Delhi', '2023-12-11', 4500.00),
        (203, 'SpiceJet', 'Bangalore', 'Mumbai', '2023-12-12', 3000.00),
        (204, 'Vistara', 'Delhi', 'Bangalore', '2023-12-15', 6000.00),
        (205, 'GoFirst', 'Kolkata', 'Delhi', '2023-12-20', 4000.00)
    ]
    cursor.executemany("INSERT INTO Flight VALUES (?, ?, ?, ?, ?, ?)", flights)

    hotels = [
        (301, 'Taj Palace', 'Mumbai', 'Deluxe', 8000.00),
        (302, 'Radisson Blu', 'Delhi', 'Standard', 5000.00),
        (303, 'ITC Royal', 'Kolkata', 'Suite', 10000.00),
        (304, 'Hyatt', 'Goa', 'Deluxe', 7000.00),
        (305, 'Leela', 'Bangalore', 'Standard', 6000.00)
    ]
    cursor.executemany("INSERT INTO Hotel VALUES (?, ?, ?, ?, ?)", hotels)

    cars = [
        (401, 'Honda City', 'Delhi', 1500.00, 'Yes'),
        (402, 'Toyota Innova', 'Mumbai', 2000.00, 'No'),
        (403, 'Hyundai Creta', 'Goa', 1800.00, 'Yes'),
        (404, 'Maruti Swift', 'Bangalore', 1000.00, 'Yes'),
        (405, 'Mahindra Thar', 'Delhi', 2500.00, 'Yes')
    ]
    cursor.executemany("INSERT INTO Car VALUES (?, ?, ?, ?, ?)", cars)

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
        CREATE TRIGGER UpdateCarStatus
        AFTER INSERT ON Booking
        FOR EACH ROW
        WHEN NEW.Service_Type = 'Car'
        BEGIN
            UPDATE Car SET Is_Available = 'No' WHERE Car_ID = NEW.Service_ID;
        END;
    ''')

    conn.commit()
    conn.close()
    print("Database initialized successfully at", DB_PATH)

if __name__ == '__main__':
    init_db()
