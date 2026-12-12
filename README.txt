RAILWAY RESERVATION SYSTEM - WEB VERSION  (Python + Flask + HTML + CSS + JSON)
==============================================================================

HOW TO RUN IN VS CODE
1. Unzip the folder and open it in VS Code (File > Open Folder).
2. Open the Terminal (Ctrl + `) and install Flask ONE TIME:
       pip install flask
3. Start the program:
       python app.py
4. Open this link in your browser:
       http://127.0.0.1:5000
5. Press Ctrl + C in the terminal to stop the program.

ADMIN LOGIN (demo)
   Username: admin
   Password: Admin@123
   (Open the "Admin" button at the top right of the website.)

FOLDER STRUCTURE
   app.py              Web pages (routes). Start the program with this file.
   trains.py           Train data, JSON load/save, seats, search
   booking.py          Create / cancel bookings, find tickets
   payments.py         Cash and Card (demo) payments, payment records
   users.py            Checking form input (name, CNIC, phone, date ...)
   admin.py            Admin logic (update, add, delete trains)
   railway_data.json   Saved data (trains, bookings, payments, counters)
   templates/          HTML files (one file per page)
   static/style.css    CSS file (all colors and design)

WHERE TO CHANGE THINGS
   Colors / design ........ static/style.css  (colors are at the top in :root)
   Page layout / text ..... templates/*.html
   Default trains ......... trains.py -> default_data()  (delete railway_data.json after changing)
   Admin username/password  admin.py (top of the file)
   "Paid (Demo)" label .... payments.py -> PAID_TEXT  (one place only)

RULES (same as the console version)
   - Card payment is only a SIMULATION. No real money is used.
   - Booking IDs look like 11028_0001 and 104_0001 (separate counter per train).
     Cancelled IDs are never reused.
   - One seat can be booked only once per train + date + class.
   - Cancelled tickets are hidden from "All Reservations" but stay in the JSON.
   - Chennai Express (11028) cannot be deleted. Trains with confirmed
     reservations cannot be deleted.
   - Seat capacity cannot go below the highest seat with an active booking.

TO RESET ALL DATA
   Delete railway_data.json and run the program again.
