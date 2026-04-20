<div align="center">
  <img src="public/tripease_logo.png" alt="TripEase Logo" width="120" style="margin-top: 20px;">
  
  <h1>TripEase - Premium Travel Booking System</h1>
  <p><strong>A comprehensive, stateful Database Management System (DBMS) academic project.</strong></p>

  [![Python](https://img.shields.io/badge/Python-3.10-blue.svg)](https://www.python.org/)
  [![SQLite](https://img.shields.io/badge/SQLite-Database-lightgrey.svg)](https://www.sqlite.org/)
  [![Live Demo](https://img.shields.io/badge/Render-Live_Demo-success.svg)](https://tripease-4voz.onrender.com)
</div>

<br>

<div align="center">
  <h3>🌍 <a href="https://tripease-4voz.onrender.com">Live Demo: tripease-4voz.onrender.com</a> 🌍</h3>
</div>

---

## 📌 Project Overview
**TripEase** is a fully functional web-based travel booking platform built to demonstrate advanced **Database Management System (DBMS)** principles. It features a responsive frontend UI seamlessly integrated with a pure Python Backend and a native SQLite database. 

The architecture simulates a premium real-world travel agency where users can search, filter, and book **Flights**, **Hotels**, **Rental Cars**, and **Experiences**, while earning loyalty points.

## 🧠 Academic DBMS Features
This repository heavily prioritizes strict database rules, data integrity, and normalization:
- **3NF Normalization**: Completely atomic architecture with zero transitive dependencies.
- **Relational Constraints**: Uses strict `PRIMARY KEY`, `NOT NULL`, `CHECK`, and multi-table `FOREIGN KEY ON DELETE CASCADE` definitions.
- **ACID Transactions**: Financial operations (deducting seats, logging payments, updating user loyalty points) are strictly wrapped in atomic `BEGIN`, `COMMIT`, and `ROLLBACK` blocks.
- **SQL Triggers**: The database autonomously manages item availability (e.g., flight seats logically decrement `AFTER INSERT ON Booking`).
- **B-Tree Indexing**: Performance extraction for high-volume junction tables to guarantee $O(\log n)$ retrieval complexity.
- **Complex Aggregations**: Generates financial metrics via built-in analytical `VIEWS`.

*(For the complete technical breakdown and Entity-Relationship Diagram, please view the [`Travel_Booking_System_Project.md`](./Travel_Booking_System_Project.md) document).*

---

## 🚀 Features
- **Smart Filtering Mechanism**: Live debounced URL querying for sorting by price, slots, dates, and vehicle types.
- **Dynamic Profile Management**: Automatic persistence of user identities across booking sessions.
- **Robust Inventory**: Hundreds of procedurally seeded realistic airlines, hotels, and vehicles.
- **Automated Deployments**: Infrastructure-as-Code natively configured to build seamlessly via Render (`render.yaml`).

---

## 🛠️ Local Installation & Development

No external libraries (like Flask or Django) are required! The system runs on Python's built-in standard libraries.

1. **Clone the repository:**
   ```bash
   git clone https://github.com/SumitkCodes/TripEase.git
   cd TripEase
   ```

2. **Initialize the Database & Seed Data:**
   *(This creates the schema and injects thousands of simulated data nodes)*
   ```bash
   python3 init_db.py
   python3 seed_large_db.py
   ```

3. **Start the local backend server:**
   ```bash
   python3 server.py
   ```

4. **Access the application:**
   Open your browser and navigate to: `http://localhost:8000`

---
*Developed for academic purposes to demonstrate Database Design, Implementation, and Web Interactions.*
