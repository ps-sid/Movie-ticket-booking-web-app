# 🎬 Movie Ticket Booking Web Application

A Python and Streamlit application for booking cinema tickets at **SID Cinemas**. Users choose a movie and show, pick seats on a seat map, add snacks and receive an e-ticket. A terminal version of the booking system is also included.

This is an academic project. No real payment is taken.

## Features
- Six movies, each with four shows on the same day
- Clickable 96-seat map with front, classic and recliner sections
- Booked seats are disabled to prevent double booking
- Snack add-ons with a live total
- Name and email validation
- Downloadable e-ticket
- View and cancel bookings, see total collection and export CSV

## Movies and base prices
| Movie | Base price |
|---|---|
| Athimanoharam | Rs.180 |
| Dune 3 | Rs.220 |
| Avengers Doomsday | Rs.250 |
| Mayan | Rs.170 |
| Hail Mary | Rs.160 |
| King | Rs.200 |

Show timings: 9:00 AM, 12:30 PM, 4:00 PM and 7:30 PM. The 7:30 PM show costs Rs.20 more. Prices and timings are sample values.

## Seat pricing
| Section | Rows | Price |
|---|---|---|
| Front | A, B | Base price - Rs.50 |
| Classic | C to G | Base price |
| Recliner | H | Base price + Rs.80 |

Snacks: Popcorn Rs.120, Cold drink Rs.80, Nachos Rs.150.

## Technologies
- Python 3
- Streamlit
- Standard modules: `json`, `csv`, `re`, `html`, `pathlib`

## Project structure
```
├── app.py              # Web interface
├── movie_booking.py    # Booking logic and terminal version
├── requirements.txt    # Dependencies
├── README.md
└── posters/            # Optional: 1.jpg to 6.jpg
```

`bookings.json` and `bookings.csv` are created while the application is used.

## Installation and running
1. Clone or download this repository.
2. Open the project folder in a terminal.
3. Install the dependency:
   ```
   python -m pip install -r requirements.txt
   ```
4. Start the web application:
   ```
   python -m streamlit run app.py
   ```
5. To use the terminal version instead:
   ```
   python movie_booking.py
   ```

## How to use
1. Select a movie and click **Book tickets**.
2. Choose a show time.
3. Select seats and add snacks if needed.
4. Enter your name and email, then click **Confirm booking**.
5. Download the ticket, or open **My bookings** in the sidebar to manage bookings.

## Python concepts used
- **Dictionaries, tuples and sets** for movies, shows and seats
- **Classes and inheritance:** `Ticket` is the base class of `FrontTicket`, `RegularTicket` and `PremiumTicket`
- **Functions, lambda and comprehensions**
- **Regular expressions** to check email addresses
- **Exception handling** for invalid input and damaged files
- **File handling** with JSON and CSV
- **Session state** to remember the selected movie, show and seats

## Limitations
- Runs locally and stores data in a file, not a database
- No login or online payment
- Shows for a single day only
- Simultaneous bookings are not handled safely

## Future improvements
- Date selection and multiple theatres
- SQLite database
- User login and online payment
- Admin page for movies and prices
- Online deployment

## Author
**PS Sidharth**, MCA (AI & ML), Jain University, Kochi
