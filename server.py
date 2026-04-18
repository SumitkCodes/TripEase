import json
import sqlite3
import urllib.parse
from http.server import HTTPServer, SimpleHTTPRequestHandler
import os
import datetime

PORT = 8000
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
                    if search_q:
                        data = query_db("SELECT * FROM Flight WHERE LOWER(Dest_City) LIKE ? OR LOWER(Source_City) LIKE ? OR LOWER(Airline) LIKE ?", 
                                        (f"%{search_q}%", f"%{search_q}%", f"%{search_q}%"))
                    else:
                        data = query_db("SELECT * FROM Flight")
                    self.wfile.write(json.dumps(data).encode())
                
                elif path == '/api/hotels':
                    if search_q:
                        data = query_db("SELECT * FROM Hotel WHERE LOWER(City) LIKE ? OR LOWER(Hotel_Name) LIKE ?", 
                                        (f"%{search_q}%", f"%{search_q}%"))
                    else:
                        data = query_db("SELECT * FROM Hotel")
                    self.wfile.write(json.dumps(data).encode())
                
                elif path == '/api/cars':
                    if search_q:
                        data = query_db("SELECT * FROM Available_Cars WHERE LOWER(City) LIKE ? OR LOWER(Car_Model) LIKE ?", 
                                        (f"%{search_q}%", f"%{search_q}%"))
                    else:
                        data = query_db("SELECT * FROM Available_Cars")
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
                    phone = f"99999{random.randint(1000,9999)}" if 'random' in globals() else "9999999999"
                    cur.execute("INSERT INTO Customer (Name, Email, Phone, City) VALUES (?, ?, ?, ?)", (name, email, phone, city))
                    conn.commit()
                    user_data = {
                        'Cust_ID': cur.lastrowid,
                        'Name': name,
                        'Email': email,
                        'City': city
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
                
                conn.commit()
                conn.close()
                
                self.send_response(200)
                self.send_header('Content-type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({'status': 'success', 'booking_id': booking_id}).encode())
            except Exception as e:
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
