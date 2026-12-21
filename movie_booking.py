"""Movie Ticket Booking System (menu-driven, bookings saved in bookings.json)."""
import csv
import json
import re

DATA_FILE = "bookings.json"
CSV_FILE = "bookings.csv"
ROWS = ("A", "B", "C", "D", "E", "F", "G", "H")  # A is nearest the screen
SEATS_PER_ROW = 12

# movie -> base ticket price
PRICES = {"Athimanoharam": 180, "Dune 3": 220, "Avengers Doomsday": 250,
          "Mayan": 170, "Hail Mary": 160, "King": 200}
TIMES = ("09:00 AM", "12:30 PM", "04:00 PM", "07:30 PM")  # same day

# dictionary: show number -> (movie, time, base price); evening shows cost more
SHOWS = {str(number): (movie, time, price + (20 if time == TIMES[-1] else 0))
         for number, (movie, price, time) in enumerate(
             ((m, p, t) for m, p in PRICES.items() for t in TIMES), 1)}


class Ticket:  # base class
    extra = 0

    def __init__(self, show, seat):
        self.show = show
        self.seat = seat

    def price(self):
        return SHOWS[self.show][2] + self.extra


class RegularTicket(Ticket):
    pass


class PremiumTicket(Ticket):
    extra = 80  # overrides the base value


class FrontTicket(Ticket):
    extra = -50  # front rows are cheaper


def make_ticket(show, seat):
    if seat[0] in ROWS[:2]:
        cls = FrontTicket
    else:
        cls = PremiumTicket if seat[0] == ROWS[-1] else RegularTicket
    return cls(show, seat)


def all_seats():
    return {f"{r}{n}" for r in ROWS for n in range(1, SEATS_PER_ROW + 1)}  # set


def load():
    try:
        with open(DATA_FILE, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return {}
    except json.JSONDecodeError:
        raise SystemExit(f"{DATA_FILE} is damaged. Fix or rename it.")


def save(bookings):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(bookings, f, indent=4)


def booked_seats(bookings, show):
    return {s for b in bookings.values() if b["show"] == show for s in b["seats"]}


def ask(prompt):
    return input(prompt).strip()


def ask_show():
    for number, (movie, time, price) in SHOWS.items():
        print(f"{number}. {movie} | {time} | Rs.{price}")
    show = ask("Show number: ")
    if show not in SHOWS:
        raise ValueError("Invalid show number.")
    return show


def show_seats(bookings, show):
    taken = booked_seats(bookings, show)
    print("\n      SCREEN THIS WAY")
    for r in ROWS:
        seats = [f"{r}{n}" for n in range(1, SEATS_PER_ROW + 1)]
        print(" ".join("XX" if s in taken else s for s in seats))
    print(f"XX = booked. Row {ROWS[-1]} is premium (+Rs.{PremiumTicket.extra})")


def book(bookings):
    show = ask_show()
    show_seats(bookings, show)
    name = ask("Your name: ")
    email = ask("Email: ")
    if not name:
        raise ValueError("Name is required.")
    if not re.fullmatch(r"[\w.+-]+@[\w-]+(\.[\w-]+)+", email):
        raise ValueError("Invalid email address.")
    seats = set(ask("Seats (example: A1 A2): ").upper().split())
    if not seats or not seats <= all_seats():
        raise ValueError("Enter valid seat numbers.")
    if seats & booked_seats(bookings, show):
        raise ValueError("Some seats are already booked.")
    booking_id = str(max(map(int, bookings), default=100) + 1)
    total = sum(make_ticket(show, s).price() for s in seats)
    bookings[booking_id] = {"name": name, "email": email, "show": show,
                            "seats": sorted(seats), "total": total}
    save(bookings)
    print(f"Booked! Booking ID: {booking_id}  Total: Rs.{total}")


def describe(booking_id, b):
    movie, time, _ = SHOWS[b["show"]]
    return (f"{booking_id} | {b['name']} | {movie} {time} | "
            f"{', '.join(b['seats'])} | Rs.{b['total']}")


def export_csv(bookings):
    with open(CSV_FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["id", "name", "email", "movie", "seats", "total"])
        for i, b in bookings.items():
            writer.writerow([i, b["name"], b["email"], SHOWS[b["show"]][0],
                             " ".join(b["seats"]), b["total"]])


def main():
    bookings = load()
    while True:
        print("\n1.Seats  2.Book  3.Cancel  4.Bookings  5.Export CSV  6.Exit")
        choice = ask("Enter choice: ")
        try:
            if choice == "1":
                show_seats(bookings, ask_show())
            elif choice == "2":
                book(bookings)
            elif choice == "3":
                if bookings.pop(ask("Booking ID: "), None) is None:
                    raise ValueError("Booking not found.")
                save(bookings)
                print("Booking cancelled.")
            elif choice == "4":
                for i, b in sorted(bookings.items(), key=lambda x: x[1]["show"]):
                    print(describe(i, b))
                print("Total collection: Rs.", sum(b["total"] for b in bookings.values()))
            elif choice == "5":
                export_csv(bookings)
                print("Saved to", CSV_FILE)
            elif choice == "6":
                break
            else:
                print("Invalid choice.")
        except ValueError as error:
            print("Error:", error)


if __name__ == "__main__":
    main()
