# TripEase - Comprehensive Database Management System Project

**Project Name**: TripEase (Premium Travel Booking System)
**Topic**: Database Management System Implementation

This document serves as the academic project report for the **TripEase** DBMS project. It outlines the schema architecture, entity relationships, normal forms compliance, and all advanced SQL operations implemented within the system.

---

## 1. Database Design & Schemas

The database is built on a relation architecture resolving entities for Customers, transport systems (Flights, Cars), accommodations (Hotels), activities (Experiences), and overarching transaction records (Bookings, Payments).

### Table Structures & Constraints

- **Customer**
  - `Cust_ID` (INTEGER, **PRIMARY KEY**, AUTOINCREMENT)
  - `Name` (TEXT, **NOT NULL**)
  - `Email` (TEXT, **UNIQUE**, **NOT NULL**)
  - `Phone` (TEXT)
  - `City` (TEXT)
  - `Trip_Points` (INTEGER, DEFAULT 0)

- **Flight**
  - `Flight_ID` (INTEGER, **PRIMARY KEY**, AUTOINCREMENT)
  - `Airline` (TEXT, **NOT NULL**)
  - `Source_City` (TEXT, **NOT NULL**)
  - `Dest_City` (TEXT, **NOT NULL**)
  - `Dep_Date` (TEXT, **NOT NULL**)
  - `Price` (REAL, **NOT NULL**)
  - `Seats_Available` (INTEGER, DEFAULT 60)

- **Hotel**
  - `Hotel_ID` (INTEGER, **PRIMARY KEY**, AUTOINCREMENT)
  - `Hotel_Name` (TEXT, **NOT NULL**)
  - `City` (TEXT, **NOT NULL**)
  - `Room_Type` (TEXT, **NOT NULL**)
  - `Price` (REAL, **NOT NULL**)
  - `Rooms_Available` (INTEGER, DEFAULT 10)

- **Car**
  - `Car_ID` (INTEGER, **PRIMARY KEY**, AUTOINCREMENT)
  - `Model` (TEXT, **NOT NULL**)
  - `Car_Type` (TEXT, **NOT NULL**)
  - `City` (TEXT, **NOT NULL**)
  - `Price_Per_Day` (REAL, **NOT NULL**)
  - `Is_Available` (TEXT, **CHECK**(Is_Available IN ('Yes', 'No')), DEFAULT 'Yes')

- **Booking**
  - `Booking_ID` (INTEGER, **PRIMARY KEY**, AUTOINCREMENT)
  - `Cust_ID` (INTEGER, **NOT NULL**, **FOREIGN KEY** REFERENCES Customer(Cust_ID) **ON DELETE CASCADE**)
  - `Service_Type` (TEXT, **NOT NULL**)
  - `Service_ID` (INTEGER, **NOT NULL**)
  - `Book_Date` (TEXT, **NOT NULL**)
  - `Total_Cost` (REAL, **NOT NULL**)

- **Payment**
  - `Payment_ID` (INTEGER, **PRIMARY KEY**, AUTOINCREMENT)
  - `Booking_ID` (INTEGER, **NOT NULL**, **FOREIGN KEY** REFERENCES Booking(Booking_ID) **ON DELETE CASCADE**)
  - `Amount_Paid` (REAL, **NOT NULL**)
  - `Pay_Mode` (TEXT, **NOT NULL**)

---

## 2. Normalization Strategy

To ensure data integrity and eliminate redundancy, TripEase's database complies with the Third Normal Form (3NF).

### First Normal Form (1NF)
**Rule**: All attributes must contain atomic (indivisible) values.
- *Before 1NF*: A hypothetical Customer table might hold multiple phone numbers in one column: `Phone: "9876543210, 9123456789"`.
- *After 1NF*: Our design ensures atomic values. Each customer record holds exactly one phone number per row.

### Second Normal Form (2NF)
**Rule**: Must be in 1NF and all non-key attributes must be fully functionally dependent on the entire Primary Key.
- *Before 2NF*: Imagine a table `Customer_Bookings(Cust_ID, Service_ID, Cust_Name)`. Here, `Cust_Name` depends only on `Cust_ID`, not on the entire composite key.
- *After 2NF*: We split this. `Cust_Name` exclusively lives in `Customer`, strictly tied to the `Cust_ID` primary key.

### Third Normal Form (3NF)
**Rule**: Must be in 2NF and have no transitive dependencies (non-key attributes depending on other non-key attributes).
- *Before 3NF*: A `Booking` table might have `Total_Cost` and `Tax_Amount` (where Tax is exactly 10% of Cost). `Tax_Amount` depends on `Total_Cost`, creating a transitive dependency.
- *After 3NF*: TripEase removes determinable columns. We store exactly what is needed (e.g. `Total_Cost`) and compute any transitive modifiers at application query-time.

---

## 3. Entity-Relationship (ER) Diagram

```mermaid
erDiagram
    CUSTOMER {
        int Cust_ID PK
        string Name
        string Email
        string Phone
        string City
        int Trip_Points
    }

    BOOKING {
        int Booking_ID PK
        int Cust_ID FK
        string Service_Type
        int Service_ID
        string Book_Date
        float Total_Cost
    }

    PAYMENT {
        int Payment_ID PK
        int Booking_ID FK
        float Amount_Paid
        string Pay_Mode
    }

    FLIGHT {
        int Flight_ID PK
        string Airline
        string Source_City
        int Seats_Available
    }

    HOTEL {
        int Hotel_ID PK
        string Hotel_Name
        string City
        int Rooms_Available
    }

    CAR {
        int Car_ID PK
        string Model
        string Car_Type
        string Is_Available
    }

    CUSTOMER ||--o{ BOOKING : "places"
    BOOKING ||--|| PAYMENT : "generates"
    BOOKING }|..|{ FLIGHT : "books service"
    BOOKING }|..|{ HOTEL : "books service"
    BOOKING }|..|{ CAR : "books service"
```

---

## 4. SQL Views

Views provide a virtual table abstractions to cleanly retrieve summarized data without heavy query repetition.

### `revenue_by_service`
Summarizes financial breakdown.
```sql
CREATE VIEW revenue_by_service AS
SELECT Service_Type, SUM(Total_Cost) as Total_Revenue
FROM Booking
GROUP BY Service_Type;
```

---

## 5. Procedures (Data Access Layer)

*Implementation Note: Because the standard SQLite engine used in standard Python packages does not natively compile embedded `CREATE PROCEDURE` SQL blocks like Oracle or SQL Server, we enforce procedure-like encapsulation via parameterized Python Application Layer functions. The principles remain identical.*

**Pseudo-Procedure: `BookService(cust_id, service_type, service_id, price, date)`**
```python
def BookService(cust_id, service_type, service_id, price, book_date):
    cur.execute("INSERT INTO Booking (Cust_ID, Service_Type, Service_ID, Book_Date, Total_Cost) VALUES (?, ?, ?, ?, ?)", (cust_id, service_type, service_id, book_date, price))
    booking_id = cur.lastrowid
    
    cur.execute("INSERT INTO Payment (Booking_ID, Amount_Paid, Pay_Mode) VALUES (?, ?, ?)", (booking_id, price, 'Credit Card'))
    
    # Calculate Loyalty Points
    cur.execute("UPDATE Customer SET Trip_Points = Trip_Points + ? WHERE Cust_ID = ?", (price * 0.1, cust_id))
    
    cur.execute("COMMIT")
```

---

## 6. Triggers

Triggers are invoked automatically on table `INSERT` allowing our database to self-manage availability constraints without direct application calls.

### Automatically Reduce Flight Seats
```sql
CREATE TRIGGER UpdateFlightSeats
AFTER INSERT ON Booking
FOR EACH ROW
WHEN NEW.Service_Type = 'Flight'
BEGIN
    UPDATE Flight 
    SET Seats_Available = Seats_Available - 1 
    WHERE Flight_ID = NEW.Service_ID AND Seats_Available > 0;
END;
```

---

## 7. Indexing

Database indexes map metadata to increase `SELECT` retrieval speeds logarithmically over large tables.

```sql
CREATE INDEX idx_booking_cust ON Booking(Cust_ID);
CREATE INDEX idx_booking_service ON Booking(Service_ID);
```

**Performance Benefit**: As the `Booking` junction table grows into the millions of rows, querying sequential access for a user's booking history would take $O(N)$ time. By creating B-Tree `idx_booking_cust` indexes, the lookup complexity drops to $O(\log N)$, vastly improving UI response times.

---

## 8. ACID Transactions

Booking a multi-stage financial object spans several tables (`Booking` inserts, `Payment` inserts, `Customer` updates). To guarantee Atomicity and Consistency, all endpoints wrap operations in explicit Transaction clauses.

```sql
BEGIN TRANSACTION;

-- [Query 1] Check Availability & Insert Booking
INSERT INTO Booking...;

-- [Query 2] Generate Invoice Record
INSERT INTO Payment...;

-- [Query 3] Update Loyalty Points
UPDATE Customer SET Trip_Points = ...;

COMMIT; 
-- If an exception occurs, the system utilizes 'ROLLBACK' restoring state
```

---

## 9. Complex Queries Analysis

The backend leverages Data Manipulation Language (DML) executing deep multi-table aggregates.

### Example 1: Most Booked Service Sub-Query (Aggegations & Grouping)
```sql
SELECT Service_Type, COUNT(Booking_ID) AS Total_Hits
FROM Booking 
GROUP BY Service_Type 
ORDER BY Total_Hits DESC
LIMIT 1;
```

### Example 2: Top Paying Customer Array (JOIN & Modifiers)
Retrieve the user who spent the absolute most inside TripEase.
```sql
SELECT c.Name, SUM(b.Total_Cost) as Lifetime_Value
FROM Customer c
JOIN Booking b ON c.Cust_ID = b.Cust_ID
GROUP BY c.Cust_ID
ORDER BY Lifetime_Value DESC
LIMIT 1;
```
