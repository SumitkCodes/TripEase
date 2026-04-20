import json
import sqlite3
import urllib.parse
from http.server import HTTPServer, SimpleHTTPRequestHandler
import os
import datetime
import random

PORT = int(os.environ.get('PORT', 8000))
DB_PATH = 'travel.db'

def query_db(query, args=(), one=False):
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    try:
        cur.execute(query, args)
        rv = [dict(row) for row in cur.fetchall()]
        conn.commit()
    except Exception as e:
        conn.close()
        raise e
    conn.close()
    return (rv[0] if rv else None) if one else rv

class APIHandler(SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        SimpleHTTPRequestHandler.end_headers(self)

    def do_GET(self):
        parsed_path = urllib.parse.urlparse(self.path)
        path = parsed_path.path
        query_params = urllib.parse.parse_qs(parsed_path.query)

        # Helper to get search query
        search_q = query_params.get('q', [''])[0].lower()

        if path.startswith('/api/'):
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            
            try:
                if path == '/api/flights':
                    source = query_params.get('source', [''])[0].lower()
                    dest = query_params.get('dest', [''])[0].lower()
                    date = query_params.get('date', [''])[0]
                    max_price = query_params.get('max_price', [''])[0]
                    min_seats = query_params.get('min_seats', [''])[0]
                    query = "SELECT * FROM Flight WHERE 1=1"
                    params = []
                    if search_q:
                        query += " AND (LOWER(Dest_City) LIKE ? OR LOWER(Source_City) LIKE ? OR LOWER(Airline) LIKE ?)"
                        params.extend([f"%{search_q}%", f"%{search_q}%", f"%{search_q}%"])
                    if source:
                        query += " AND LOWER(Source_City) LIKE ?"
                        params.append(f"%{source}%")
                    if dest:
                        query += " AND LOWER(Dest_City) LIKE ?"
                        params.append(f"%{dest}%")
                    if date:
                        query += " AND Dep_Date = ?"
                        params.append(date)
                    if max_price:
                        query += " AND Price <= ?"
                        params.append(float(max_price))
                    if min_seats:
                        query += " AND Seats_Available >= ?"
                        params.append(int(min_seats))
                    data = query_db(query, tuple(params))
                    self.wfile.write(json.dumps(data).encode())
                
                elif path == '/api/hotels':
                    location = query_params.get('location', [''])[0].lower()
                    max_price = query_params.get('max_price', [''])[0]
                    min_rooms = query_params.get('min_rooms', [''])[0]
                    query = "SELECT * FROM Hotel WHERE 1=1"
                    params = []
                    if search_q:
                        query += " AND (LOWER(City) LIKE ? OR LOWER(Hotel_Name) LIKE ?)"
                        params.extend([f"%{search_q}%", f"%{search_q}%"])
                    if location:
                        query += " AND LOWER(City) LIKE ?"
                        params.append(f"%{location}%")
                    if max_price:
                        query += " AND Price <= ?"
                        params.append(float(max_price))
                    if min_rooms:
                        query += " AND Rooms_Available >= ?"
                        params.append(int(min_rooms))
                    data = query_db(query, tuple(params))
                    self.wfile.write(json.dumps(data).encode())
                
                elif path == '/api/cars':
                    car_type = query_params.get('type', [''])[0].lower()
                    max_price = query_params.get('max_price', [''])[0]
                    query = "SELECT * FROM Car WHERE Is_Available = 'Yes'"
                    params = []
                    if search_q:
                        query += " AND (LOWER(City) LIKE ? OR LOWER(Model) LIKE ?)"
                        params.extend([f"%{search_q}%", f"%{search_q}%"])
                    if car_type:
                        query += " AND LOWER(Car_Type) LIKE ?"
                        params.append(f"%{car_type}%")
                    if max_price:
                        query += " AND Price_Per_Day <= ?"
                        params.append(float(max_price))
                    data = query_db(query, tuple(params))
                    self.wfile.write(json.dumps(data).encode())
                    
                elif path == '/api/experiences':
                    if search_q:
                        data = query_db("SELECT * FROM Experience WHERE LOWER(City) LIKE ? OR LOWER(Name) LIKE ?", 
                                        (f"%{search_q}%", f"%{search_q}%"))
                    else:
                        data = query_db("SELECT * FROM Experience")
                    self.wfile.write(json.dumps(data).encode())
                    
                elif path == '/api/mybookings':
                    cust_id = query_params.get('cust_id', [None])[0]
                    if cust_id:
                        query = """
                        SELECT c.Name AS Customer_Name, b.Booking_ID, b.Service_Type, b.Book_Date, b.Total_Cost
                        FROM Customer c 
                        JOIN Booking b ON c.Cust_ID = b.Cust_ID 
                        WHERE c.Cust_ID = ? ORDER BY b.Booking_ID DESC
                        """
                        data = query_db(query, (cust_id,))
                    else:
                        data = []
                    self.wfile.write(json.dumps(data).encode())
                    
                else:
                    self.wfile.write(json.dumps({'error': 'Not found'}).encode())
            except Exception as e:
                self.wfile.write(json.dumps({'error': str(e)}).encode())
            return
            
        # Static files fallback
        if self.path == '/':
            self.path = '/public/index.html'
        else:
            self.path = '/public' + self.path
            
        return SimpleHTTPRequestHandler.do_GET(self)

    def do_POST(self):
        parsed_path = urllib.parse.urlparse(self.path)
        path = parsed_path.path
        
        content_length = int(self.headers.get('Content-Length', 0))
        post_data = self.rfile.read(content_length)
        if post_data:
            data = json.loads(post_data.decode('utf-8'))
        else:
            data = {}

        if path == '/api/auth':
            email = data.get('email', '').strip().lower()
            name = data.get('name', '').strip()
            city = data.get('city', 'Unknown')
            
            try:
                conn = sqlite3.connect(DB_PATH)
                conn.row_factory = sqlite3.Row
                cur = conn.cursor()
                
                cur.execute("SELECT * FROM Customer WHERE Email = ?", (email,))
                user = cur.fetchone()
                
                if user:
                    user_data = dict(user)
                    msg = "Logged in successfully based on email."
                else:
                    phone = f"99999{random.randint(1000,9999)}"
                    cur.execute("INSERT INTO Customer (Name, Email, Phone, City, Trip_Points) VALUES (?, ?, ?, ?, ?)", (name, email, phone, city, 0))
                    conn.commit()
                    user_data = {
                        'Cust_ID': cur.lastrowid,
                        'Name': name,
                        'Email': email,
                        'City': city,
                        'Trip_Points': 0
                    }
                    msg = "Profile created successfully."
                    
                conn.close()
                self.send_response(200)
                self.send_header('Content-type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({'status': 'success', 'message': msg, 'user': user_data}).encode())
            except Exception as e:
                self.send_response(400)
                self.send_header('Content-type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({'status': 'error', 'message': str(e)}).encode())
            return

        if path == '/api/book':
            cust_id = data.get('cust_id')
            service_type = data.get('type')
            service_id = data.get('id')
            price = data.get('price')
            
            if not cust_id:
                self.send_response(400)
                self.send_header('Content-type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({'status': 'error', 'message': "Missing cust_id"}).encode())
                return
            
            book_date = datetime.date.today().isoformat()
            
            try:
                conn = sqlite3.connect(DB_PATH)
                cur = conn.cursor()
                cur.execute("BEGIN TRANSACTION")
                
                if service_type == 'Car':
                    cur.execute("SELECT Is_Available FROM Car WHERE Car_ID=?", (service_id,))
                    status = cur.fetchone()
                    if status and status[0] == 'No':
                        raise Exception("Car is already booked!")
                
                cur.execute("INSERT INTO Booking (Cust_ID, Service_Type, Service_ID, Book_Date, Total_Cost) VALUES (?, ?, ?, ?, ?)",
                            (cust_id, service_type, service_id, book_date, price))
                booking_id = cur.lastrowid
                
                cur.execute("INSERT INTO Payment (Booking_ID, Amount_Paid, Pay_Mode) VALUES (?, ?, ?)",
                            (booking_id, price, 'Credit Card'))
                
                points_earned = int(float(price) * 0.1)
                cur.execute("UPDATE Customer SET Trip_Points = Trip_Points + ? WHERE Cust_ID = ?", (points_earned, cust_id))
                
                cur.execute("COMMIT")
                conn.close()
                
                self.send_response(200)
                self.send_header('Content-type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({'status': 'success', 'booking_id': booking_id, 'points_earned': points_earned}).encode())
            except Exception as e:
                if 'cur' in locals():
                    try: cur.execute("ROLLBACK")
                    except: pass
                if 'conn' in locals(): conn.close()
                self.send_response(400)
                self.send_header('Content-type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({'status': 'error', 'message': str(e)}).encode())
            return

def run(server_class=HTTPServer, handler_class=APIHandler):
    server_address = ('', PORT)
    httpd = server_class(server_address, handler_class)
    print(f"Starting Travel Backend Server on http://localhost:{PORT}")
    httpd.serve_forever()

if __name__ == '__main__':
    if not os.path.exists('public'):
        os.makedirs('public')
    run()
