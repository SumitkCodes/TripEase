// Configuration
const API_URL = window.location.origin.includes('localhost') ? 'http://localhost:8000/api' : '/api';
let currentUser = null;

// Initialization
document.addEventListener('DOMContentLoaded', () => {
    checkAuth();
    
    document.getElementById('auth-form').addEventListener('submit', async (e) => {
        e.preventDefault();
        const name = document.getElementById('auth-name').value;
        const email = document.getElementById('auth-email').value;
        const city = document.getElementById('auth-city').value;
        
        await handleAuth(name, email, city);
    });
});

function checkAuth() {
    const savedUser = localStorage.getItem('wanderlust_user');
    if (savedUser) {
        currentUser = JSON.parse(savedUser);
        document.getElementById('auth-modal').classList.add('hidden');
        updateUserProfile(currentUser.Name, currentUser.Trip_Points);
        // By default, load dashboard
    } else {
        document.getElementById('auth-modal').classList.remove('hidden');
    }
}

async function handleAuth(name, email, city) {
    showLoader();
    try {
        const response = await fetch(`${API_URL}/auth`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ name, email, city })
        });
        const result = await response.json();
        hideLoader();
        
        if (result.status === 'success') {
            currentUser = result.user;
            localStorage.setItem('wanderlust_user', JSON.stringify(currentUser));
            document.getElementById('auth-modal').classList.add('hidden');
            updateUserProfile(currentUser.Name, currentUser.Trip_Points);
            showToast(result.message, 'success');
        } else {
            showToast(result.message || 'Error occurred', 'error');
        }
    } catch (err) {
        hideLoader();
        showToast('System Error', 'error');
    }
}

function updateUserProfile(name, points) {
    document.getElementById('profile-name').textContent = name;
    document.getElementById('profile-points').textContent = `⭐ ${points || 0} TripEase Points`;
    
    // Create initials
    const initials = name.split(' ').map(n => n[0]).join('').substring(0, 2).toUpperCase();
    document.querySelector('.avatar').textContent = initials;
}

function logout() {
    localStorage.removeItem('wanderlust_user');
    currentUser = null;
    document.getElementById('auth-modal').classList.remove('hidden');
}


// Loading System
const loader = document.getElementById('loader');
function showLoader() { loader.classList.remove('hidden'); }
function hideLoader() { loader.classList.add('hidden'); }

// Tab System
function switchTab(tabId) {
    // 1. Switch Navigation UI
    document.querySelectorAll('.nav-item').forEach(item => item.classList.remove('active'));
    event.currentTarget.classList.add('active');

    // 2. Switch View UI
    document.querySelectorAll('.view').forEach(view => {
        view.classList.remove('active-view');
        void view.offsetWidth; 
    });
    document.getElementById(tabId).classList.add('active-view');

    // 3. Fetch Data dynamically
    fetchCurrentTab(tabId);
}

function fetchCurrentTab(tabId) {
    let queryParams = [];
    const getVal = (id) => { const el = document.getElementById(id); return el ? el.value : ''; };

    if (tabId === 'flights') {
        const source = getVal('search-flights-source');
        if (source) queryParams.push(`source=${encodeURIComponent(source)}`);
        const dest = getVal('search-flights-dest');
        if (dest) queryParams.push(`dest=${encodeURIComponent(dest)}`);
        const date = getVal('search-flights-date');
        if (date) queryParams.push(`date=${encodeURIComponent(date)}`);
        const maxPrice = getVal('search-flights-max-price');
        if (maxPrice) queryParams.push(`max_price=${maxPrice}`);
        const minSeats = getVal('search-flights-min-seats');
        if (minSeats) queryParams.push(`min_seats=${minSeats}`);
        const search = getVal('search-flights');
        if (search) queryParams.push(`q=${encodeURIComponent(search)}`);
        const qString = queryParams.length ? '?' + queryParams.join('&') : '';
        loadData(`flights${qString}`, renderFlights);
    } 
    else if (tabId === 'hotels') {
        const loc = getVal('search-hotels-location');
        if (loc) queryParams.push(`location=${encodeURIComponent(loc)}`);
        const maxPrice = getVal('search-hotels-max-price');
        if (maxPrice) queryParams.push(`max_price=${maxPrice}`);
        const minRooms = getVal('search-hotels-min-rooms');
        if (minRooms) queryParams.push(`min_rooms=${minRooms}`);
        const search = getVal('search-hotels');
        if (search) queryParams.push(`q=${encodeURIComponent(search)}`);
        const qString = queryParams.length ? '?' + queryParams.join('&') : '';
        loadData(`hotels${qString}`, renderHotels);
    }
    else if (tabId === 'cars') {
        const type = getVal('search-cars-type');
        if (type) queryParams.push(`type=${encodeURIComponent(type)}`);
        const maxPrice = getVal('search-cars-max-price');
        if (maxPrice) queryParams.push(`max_price=${maxPrice}`);
        const search = getVal('search-cars');
        if (search) queryParams.push(`q=${encodeURIComponent(search)}`);
        const qString = queryParams.length ? '?' + queryParams.join('&') : '';
        loadData(`cars${qString}`, renderCars);
    }
    else if (tabId === 'experiences') {
        const search = getVal('search-experiences');
        loadData(`experiences${search ? '?q='+encodeURIComponent(search) : ''}`, renderExperiences);
    }
    else if (tabId === 'bookings') {
        loadData(`mybookings?cust_id=${currentUser.Cust_ID}`, renderBookings);
    }
}

// Debounce logic for search
let searchTimeout;
function debounceSearch(tabId) {
    clearTimeout(searchTimeout);
    searchTimeout = setTimeout(() => {
        fetchCurrentTab(tabId);
    }, 500); // 500ms delay to prevent spamming the backend
}

// Generic Data Loader
async function loadData(endpoint, renderCallback) {
    showLoader();
    let url = `${API_URL}/${endpoint}`;

    try {
        const response = await fetch(url);
        const data = await response.json();
        
        setTimeout(() => {
            renderCallback(data);
            hideLoader();
        }, 300); 
    } catch (error) {
        hideLoader();
        showToast('Failed to connect to the server.', 'error');
    }
}

// Renderers
function renderFlights(data) {
    const tbody = document.getElementById('flights-body');
    if(data.length === 0){
        tbody.innerHTML = `<tr><td colspan="7" style="text-align:center; padding: 40px; color:var(--text-muted)">No flights match your search.</td></tr>`;
        return;
    }
    tbody.innerHTML = data.map(f => `
        <tr>
            <td><span style="color:var(--text-muted)">FL-</span>${f.Flight_ID}</td>
            <td style="font-weight:500">
                ${f.Airline} <br>
                <span style="color: gold; font-size: 0.8rem">★</span><span style="font-size:0.8rem; color:var(--text-muted)"> ${f.Rating} (${f.Reviews_Count})</span>
            </td>
            <td>${f.Source_City}</td>
            <td>${f.Dest_City}</td>
            <td>${f.Dep_Date}</td>
            <td><span style="background:rgba(255,255,255,0.1); padding:4px 10px; border-radius:6px; font-size:0.8rem">${f.Seats_Available} left</span></td>
            <td style="color:var(--success); font-weight:600">₹${f.Price.toLocaleString('en-IN')}</td>
            <td><button class="btn-action" onclick="handleBooking('Flight', ${f.Flight_ID}, ${f.Price})">Book Now</button></td>
        </tr>
    `).join('');
}

function renderHotels(data) {
    const tbody = document.getElementById('hotels-body');
    if(data.length === 0){
        tbody.innerHTML = `<tr><td colspan="6" style="text-align:center; padding: 40px; color:var(--text-muted)">No hotels match your search.</td></tr>`;
        return;
    }
    tbody.innerHTML = data.map(h => `
        <tr>
            <td><span style="color:var(--text-muted)">HT-</span>${h.Hotel_ID}</td>
            <td style="font-weight:500">
                ${h.Hotel_Name} <br>
                <span style="color: gold; font-size: 0.8rem">★</span><span style="font-size:0.8rem; color:var(--text-muted)"> ${h.Rating} (${h.Reviews_Count})</span>
            </td>
            <td>${h.City}</td>
            <td><span style="background:rgba(255,255,255,0.1); padding:4px 10px; border-radius:6px; font-size:0.8rem">${h.Room_Type}</span></td>
            <td><span style="background:rgba(255,255,255,0.1); padding:4px 10px; border-radius:6px; font-size:0.8rem; color:var(--text-muted)">${h.Rooms_Available} avail</span></td>
            <td style="color:var(--success); font-weight:600">₹${h.Price.toLocaleString('en-IN')}</td>
            <td><button class="btn-action" onclick="handleBooking('Hotel', ${h.Hotel_ID}, ${h.Price})">Reserve</button></td>
        </tr>
    `).join('');
}

function renderCars(data) {
    const tbody = document.getElementById('cars-body');
    if(data.length === 0){
        tbody.innerHTML = `<tr><td colspan="5" style="text-align:center; padding: 40px; color:var(--text-muted)">No vehicles match your search.</td></tr>`;
        return;
    }
    tbody.innerHTML = data.map(c => `
        <tr>
            <td><span style="color:var(--text-muted)">CR-</span>${c.Car_ID}</td>
            <td style="font-weight:500">${c.Model}</td>
            <td><span style="background:rgba(255,255,255,0.1); padding:4px 10px; border-radius:6px; font-size:0.8rem">${c.Car_Type}</span></td>
            <td>${c.City}</td>
            <td style="color:var(--success); font-weight:600">₹${c.Price_Per_Day.toLocaleString('en-IN')}</td>
            <td><button class="btn-action" onclick="handleBooking('Car', ${c.Car_ID}, ${c.Price_Per_Day})">Rent</button></td>
        </tr>
    `).join('');
}

function renderExperiences(data) {
    const tbody = document.getElementById('experiences-body');
    if(data.length === 0){
        tbody.innerHTML = `<tr><td colspan="6" style="text-align:center; padding: 40px; color:var(--text-muted)">No activities match your search.</td></tr>`;
        return;
    }
    tbody.innerHTML = data.map(e => `
        <tr>
            <td><span style="color:var(--text-muted)">EXP-</span>${e.Exp_ID}</td>
            <td style="font-weight:500">
                ${e.Name} <br>
                <span style="color: gold; font-size: 0.8rem">★</span><span style="font-size:0.8rem; color:var(--text-muted)"> ${e.Rating} (${e.Reviews_Count})</span>
            </td>
            <td>${e.City}</td>
            <td><span style="background:rgba(255,255,255,0.1); padding:4px 10px; border-radius:6px; font-size:0.8rem">${e.Duration}</span></td>
            <td style="color:var(--success); font-weight:600">₹${e.Price.toLocaleString('en-IN')}</td>
            <td><button class="btn-action" onclick="handleBooking('Experience', ${e.Exp_ID}, ${e.Price})">Book</button></td>
        </tr>
    `).join('');
}

function renderBookings(data) {
    const tbody = document.getElementById('bookings-body');
    if(data.length === 0){
        tbody.innerHTML = `<tr><td colspan="4" style="text-align:center; padding: 40px; color:var(--text-muted)">You have no booking history yet. Go explore!</td></tr>`;
        return;
    }
    tbody.innerHTML = data.map(b => `
        <tr>
            <td style="font-family:monospace; font-size:1.1rem">BK-${b.Booking_ID}</td>
            <td>
                 <span style="background:var(--primary-glow); color:var(--primary); padding:4px 10px; border-radius:6px; font-weight:600; font-size:0.8rem">
                    ${b.Service_Type.toUpperCase()}
                 </span>
            </td>
            <td style="font-weight:600">₹${b.Total_Cost.toLocaleString('en-IN')}</td>
            <td style="color:var(--text-muted)">${b.Book_Date}</td>
        </tr>
    `).join('');
}

// Booking Logic
async function handleBooking(type, id, price) {
    if (!currentUser) return showToast('Please log in first', 'error');
    if (!confirm(`Confirm your booking for ${type}? (Total amount: ₹${price.toLocaleString('en-IN')})`)) return;

    showLoader();
    try {
        const response = await fetch(`${API_URL}/book`, {
            method: 'POST',
            body: JSON.stringify({ cust_id: currentUser.Cust_ID, type, id, price }),
            headers: { 'Content-Type': 'application/json' }
        });
        const result = await response.json();
        
        hideLoader();
        
        if (result.status === 'success') {
            if (result.points_earned) {
                currentUser.Trip_Points = (currentUser.Trip_Points || 0) + result.points_earned;
                localStorage.setItem('wanderlust_user', JSON.stringify(currentUser));
                updateUserProfile(currentUser.Name, currentUser.Trip_Points);
                showToast(`Payment successful! Earned ${result.points_earned} TripEase Points. Ref: BK-${result.booking_id}`, 'success');
            } else {
                showToast(`Payment successful! Reference ID: BK-${result.booking_id}`, 'success');
            }
            // Navigate to bookings view
            document.querySelector('.nav-item:last-child').click();
        } else {
            showToast(result.message || 'Transaction failed', 'error');
        }
    } catch (error) {
        hideLoader();
        showToast('System Error processing transaction.', 'error');
    }
}

// Toast Notification System
let toastTimeout;
function showToast(message, type = 'success') {
    const toast = document.getElementById('toast');
    const msgEl = document.getElementById('toast-message');
    
    const icon = type === 'success' 
        ? `<svg style="width:20px; color:var(--success)" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7"></path></svg>`
        : `<svg style="width:20px; color:var(--danger)" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"></path></svg>`;

    msgEl.innerHTML = `${icon} <span>${message}</span>`;
    toast.className = `toast ${type}`;
    
    clearTimeout(toastTimeout);
    toastTimeout = setTimeout(() => {
        toast.classList.add('hidden');
    }, 4000);
}
