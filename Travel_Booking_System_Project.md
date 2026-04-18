# DBMS Project: Aura Travel Booking System

**Submitted by:** Rahul Sharma (or your name here)
**Course:** Database Management Systems

---

## Acknowledgement
I would like to express my special thanks to our professor and the IT department for their guidance and support in completing this database project. Working on this "Travel Booking System" helped me understand real-world SQL applications and normalization a lot better.

---

## 1. System Overview

**What does this system do?**
This project is basically an Airline, Hotel, and Car Rental database. It acts like the backend backend system for an online travel agency (like MakeMyTrip) where users can book flights, rooms, and cars from one dashboard. 

**Objectives:**
- Store user details securely.
- Keep track of exactly what flights, hotels, and rental cars are available.
- Make sure bookings are handled without data duplicating or getting lost.
- Give simple reports on revenue.

**Types of Users:**
- **Customer:** Searches for things to book, makes reservations, and pays.
- **Admin:** Manages the database, like adding new flights when they open up or changing the status of a rental car.

---

## 2. Requirements Analysis

**Functional Requirements:**
- We need to capture customer info when they use the system.
- Customers can book services and the system will calculate the cost.
- Crucially, if a car is marked as 'No' for available, the system shouldn't let you book it.

**Non-Functional Requirements:**
- **Performance:** System needs to find available cars/flights quickly using simple SQL queries.
- **Reliability:** Data shouldn't be lost. We need constraints to protect data integrity.

---

## 3. ER Model

**Main Entities & Attributes:**
1. **Customer:** Cust_ID (PK), Name, Email, Phone, City
2. **Flight:** Flight_ID (PK), Airline, Source_City, Dest_City, Dep_Date, Price
3. **Hotel:** Hotel_ID (PK), Hotel_Name, City, Room_Type, Price
4. **Car:** Car_ID (PK), Model, City, Price_Per_Day, Is_Available
5. **Booking:** Booking_ID (PK), Cust_ID (FK), Service_Type, Service_ID, Book_Date, Total_Cost
6. **Payment:** Payment_ID (PK), Booking_ID (FK), Amount_Paid, Pay_Mode

**Relationships Explained:**
- **Customer -> Booking:** It's 1:M. One customer can make many bookings over time, but one booking ID belongs to exactly one customer. 
- **Booking -> Payment:** 1:1. Each confirmed booking gets one final payment record.

*(Sir/Ma'am Note: To keep the project scope manageable, we assume 1 Booking ID handles 1 type of service. So if someone books a flight and a hotel, they technically get two Booking IDs. This avoids having to create dynamic polymorphic junction tables).*

---

## 4. ER Diagram (Explanation)

In the design, the **Customer** table is at the edge and connects via a one-to-many link to the **Booking** table. The Booking table is sort of the bridge. Since a booking could be for a flight, car, or hotel, we use `Service_Type` and `Service_ID` inside the Booking table to point to the correct inventory table. Finally, the **Payment** table just grabs the `Booking_ID` as a foreign key to generate the final receipt.

---

## 5. Relational Schema

Here is how the tables actually look in the database:

- **Customer** (<u>Cust_ID</u>, Name, Email, Phone, City)
- **Flight** (<u>Flight_ID</u>, Airline, Source_City, Dest_City, Dep_Date, Price)
- **Hotel** (<u>Hotel_ID</u>, Hotel_Name, City, Room_Type, Price)
- **Car** (<u>Car_ID</u>, Model, City, Price_Per_Day, Is_Available)
- **Booking** (<u>Booking_ID</u>, *Cust_ID*, Service_Type, Service_ID, Book_Date, Total_Cost)
- **Payment** (<u>Payment_ID</u>, *Booking_ID*, Amount_Paid, Pay_Mode)

---

## 6. Normalization

I normalized the tables to 3NF so we don't have anomalies when updating/deleting data.
- **1NF:** I made sure all columns hold just one value. Like forcing the user to give one primary `Phone` number.
- **2NF:** Every table has a solid primary key (like `Cust_ID`), and all other columns depend wholly on that key. 
- **3NF:** I removed transitive dependencies. Meaning I didn't store extra unnecessary info in the Customer table (like "City details") that doesn't actually depend directly on the Customer themselves.

---

## 7. SQL Implementation (Creating & Inserting Data)

```sql
-- Creating the tables
CREATE TABLE Customer (
    Cust_ID INTEGER PRIMARY KEY,
    Name TEXT NOT NULL,
    Email TEXT UNIQUE,
    Phone TEXT,
    City TEXT
);

CREATE TABLE Flight (
    Flight_ID INTEGER PRIMARY KEY,
    Airline TEXT,
    Source_City TEXT,
    Dest_City TEXT,
    Dep_Date TEXT,
    Price DECIMAL(10,2)
);

CREATE TABLE Hotel (
    Hotel_ID INTEGER PRIMARY KEY,
    Hotel_Name TEXT,
    City TEXT,
    Room_Type TEXT,
    Price DECIMAL(10,2)
);

CREATE TABLE Car (
    Car_ID INTEGER PRIMARY KEY,
    Model TEXT,
    City TEXT,
    Price_Per_Day DECIMAL(10,2),
    Is_Available TEXT CHECK(Is_Available IN ('Yes', 'No'))
);

CREATE TABLE Booking (
    Booking_ID INTEGER PRIMARY KEY AUTOINCREMENT,
    Cust_ID INTEGER,
    Service_Type TEXT,
    Service_ID INTEGER,
    Book_Date TEXT,
    Total_Cost DECIMAL(10,2),
    FOREIGN KEY (Cust_ID) REFERENCES Customer(Cust_ID)
);

CREATE TABLE Payment (
    Payment_ID INTEGER PRIMARY KEY AUTOINCREMENT,
    Booking_ID INTEGER,
    Amount_Paid DECIMAL(10,2),
    Pay_Mode TEXT,
    FOREIGN KEY (Booking_ID) REFERENCES Booking(Booking_ID) ON DELETE CASCADE
);
```

```sql
-- Inserting test data (using SQLite/MySQL style)

INSERT INTO Customer VALUES (101, 'Rahul Sharma', 'rahul@mail.com', '9876543210', 'Delhi');
INSERT INTO Customer VALUES (102, 'Priya Singh', 'priya@mail.com', '8765432109', 'Mumbai');
INSERT INTO Customer VALUES (103, 'Amit Verma', 'amit@mail.com', '7654321098', 'Bangalore');
INSERT INTO Customer VALUES (104, 'Sneha Roy', 'sneha@mail.com', '6543210987', 'Kolkata');
INSERT INTO Customer VALUES (105, 'John Doe', 'john@mail.com', '5432109876', 'Goa');

INSERT INTO Flight VALUES (201, 'IndiGo', 'Delhi', 'Goa', '2023-12-10', 5000.00);
INSERT INTO Flight VALUES (202, 'Air India', 'Mumbai', 'Delhi', '2023-12-11', 4500.00);

INSERT INTO Hotel VALUES (301, 'Taj Palace', 'Mumbai', 'Deluxe', 8000.00);
INSERT INTO Hotel VALUES (302, 'Radisson Blu', 'Delhi', 'Standard', 5000.00);

INSERT INTO Car VALUES (401, 'Honda City', 'Delhi', 1500.00, 'Yes');
INSERT INTO Car VALUES (402, 'Toyota Innova', 'Mumbai', 2000.00, 'No');
INSERT INTO Car VALUES (403, 'Hyundai Creta', 'Goa', 1800.00, 'Yes');

INSERT INTO Booking (Booking_ID, Cust_ID, Service_Type, Service_ID, Book_Date, Total_Cost) 
VALUES (501, 101, 'Flight', 201, '2023-11-25', 5000.00);
INSERT INTO Booking (Booking_ID, Cust_ID, Service_Type, Service_ID, Book_Date, Total_Cost) 
VALUES (502, 102, 'Hotel', 301, '2023-11-26', 8000.00);

INSERT INTO Payment (Payment_ID, Booking_ID, Amount_Paid, Pay_Mode) VALUES (601, 501, 5000.00, 'Credit Card');
INSERT INTO Payment (Payment_ID, Booking_ID, Amount_Paid, Pay_Mode) VALUES (602, 502, 8000.00, 'UPI');
```

```sql
-- Simple Queries
-- SELECT: Show me all cars available in Delhi
SELECT Model, Price_Per_Day FROM Car WHERE City = 'Delhi' AND Is_Available = 'Yes';

-- JOIN: Find out who booked what flight
SELECT c.Name, b.Book_Date, b.Total_Cost
FROM Customer c
JOIN Booking b ON c.Cust_ID = b.Cust_ID
WHERE b.Service_Type = 'Flight';

-- UPDATE: Changing the availability of a car manually
UPDATE Car SET Is_Available = 'No' WHERE Car_ID = 401;

-- DELETE: Canceling a flight booking
DELETE FROM Booking WHERE Booking_ID = 502; 
-- Note: Because we use ON DELETE CASCADE, Payment 602 gets deleted too!
```

---

## 8. Group By & Advanced Queries

**1. Revenue per Service Category**
```sql
SELECT Service_Type, SUM(Total_Cost) AS Overall_Revenue, COUNT(Booking_ID) AS Total_Sales
FROM Booking
GROUP BY Service_Type;
```

**2. Customers who spent more than ₹5000 (Using HAVING)**
```sql
SELECT c.Name, SUM(b.Total_Cost) as Total_Spent
FROM Customer c
JOIN Booking b ON c.Cust_ID = b.Cust_ID
GROUP BY c.Name
HAVING SUM(b.Total_Cost) > 5000;
```

---

## 9. Creating Views & Indexes

**Views**
Views make it easier to query complex data without writing a huge JOIN statement every single time.
```sql
CREATE VIEW Customer_Booking_History AS
SELECT c.Name AS Customer_Name, b.Booking_ID, b.Service_Type, b.Book_Date, b.Total_Cost
FROM Customer c
JOIN Booking b ON c.Cust_ID = b.Cust_ID;

-- Now I can just do: SELECT * FROM Customer_Booking_History;
```

**Indexes**
```sql
CREATE INDEX idx_flight_dest ON Flight(Dest_City);
```
I put an index on `Dest_City` because people usually search for "Flights to [City]". The database will now look it up much faster.

---

## 10. Sample Reports & Outputs

If my admin wants a report on what payment methods are popular:
```sql
SELECT Pay_Mode, COUNT(Payment_ID) AS Number_of_Payments 
FROM Payment 
GROUP BY Pay_Mode;
```
**Output Table:**

| Pay_Mode | Number_of_Payments |
| :--- | :--- |
| UPI | 1 |
| Credit Card | 1 |

---

## 11. Advanced Features (Trigger & Stored Procedure)

**Trigger**
This trigger fires automatically. When someone inserts a new booking for a 'Car', it jumps to the Car table and marks `Is_Available = 'No'` so no one else accidentally books the same car.
```sql
CREATE TRIGGER UpdateCarStatus
AFTER INSERT ON Booking
FOR EACH ROW
WHEN NEW.Service_Type = 'Car'
BEGIN
    UPDATE Car SET Is_Available = 'No' WHERE Car_ID = NEW.Service_ID;
END;
```

**Stored Procedure**
Instead of typing the whole query, the admin can just call this procedure by passing the Customer ID.
```sql
CREATE PROCEDURE GetCustomerDetails(IN input_id INT)
BEGIN
    SELECT Name, Email, City 
    FROM Customer 
    WHERE Cust_ID = input_id;
END;
```

---

## 12. Viva Questions & Expected Answers

1. **Q: Why use Foreign Keys?**
   *A:* To link two tables together and enforce "Referential Integrity". My `Booking` table needs to know exactly which customer made the booking.

2. **Q: What normalization form is your table?**
   *A:* It's in 3NF. No partial dependencies and no transitive dependencies. So data isn't repeated anywhere it doesn't belong.

3. **Q: How does `ON DELETE CASCADE` help you?**
   *A:* If an admin deletes a booking, the related payment record is also deleted automatically. We don't want payment receipts sitting in the DB for bookings that don't exist anymore.

4. **Q: Why didn't you put Flight and Hotel together in one huge table?**
   *A:* Because a flight has an Airline, but a hotel has a Room_Type. Mixing them leaves tons of empty `NULL` values and breaks normalization rules. 

5. **Q: What is the benefit of the View you created?**
   *A:* The `Customer_Booking_History` view acts like a fake table. It saves me from writing a complex `JOIN` every time I just want simple booking data for the UI dashboard.

---

## 13. Conclusion
This project successfully transitions a manual travel booking process onto an efficient relational database. Using constraints ensures the data won't get messed up, and the simple backend query structure handles search and payments easily. 

**Future additions:**
I would eventually like to add authentication so customers can actually log in with a password and see only their own data.
