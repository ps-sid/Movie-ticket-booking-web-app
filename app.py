"""SID Cinemas web app. Run: streamlit run app.py"""
import html
import re
from pathlib import Path

import streamlit as st

import movie_booking as mb  # reuse the logic from the terminal program

# movie -> (icon, colours, details shown on the movie page)
MOVIES = {
    "Athimanoharam": ("🎭", "#7c2d12,#d97706", "Malayalam | UA16+ | 2h 59m"),
    "Dune 3": ("🏜️", "#78350f,#f59e0b", "Sci-Fi"),
    "Avengers Doomsday": ("⚡", "#14532d,#111827", "Action"),
    "Mayan": ("🌙", "#111827,#a16207", "Malayalam | UA16+"),
    "Hail Mary": ("🚆", "#7f1d1d,#64748b", "Malayalam | UA16+"),
    "King": ("👑", "#1e1b4b,#be123c", "Action"),
}
SNACKS = {"Popcorn": 120, "Cold drink": 80, "Nachos": 150}

st.set_page_config(page_title="SID Cinemas", page_icon="🎬", layout="wide")
st.markdown("""<style>
.hero,.poster,.ticket{color:#fff;border-radius:16px;text-align:center}
.hero{background:linear-gradient(120deg,#7f1d1d,#e11d48);padding:22px;margin-bottom:18px}
.poster{padding:28px 8px;min-height:210px;box-shadow:0 6px 18px #0004}
.poster div{font-size:64px}
.screen{border-top:6px solid #e11d48;border-radius:50%;text-align:center;
        padding:8px 0 20px;letter-spacing:6px;color:gray}
.ticket{background:linear-gradient(135deg,#111827,#7f1d1d);padding:24px;
        border:2px dashed #fbbf24;margin-bottom:12px}
.stButton button{border-radius:10px;width:100%;padding-left:2px;padding-right:2px}
.stButton button p{font-size:13px}
.block-container{max-width:1050px}
</style><div class="hero"><h2 style="color:#fff;margin:0">🎬 SID Cinemas</h2>
Pick a movie, choose your seats, enjoy the show</div>""", unsafe_allow_html=True)

ss = st.session_state
ss.setdefault("movie", None)
ss.setdefault("show", None)
ss.setdefault("seats", set())
ss.setdefault("ticket", None)
bookings = mb.load()


def open_show(show):
    ss.show, ss.seats, ss.ticket = show, set(), None


def toggle(seat):
    ss.seats ^= {seat}  # add if missing, remove if present


def open_movie(movie):
    ss.movie = movie
    open_show(None)


def shows_of(movie):
    return [(k, v[1], v[2]) for k, v in mb.SHOWS.items() if v[0] == movie]


def poster(movie):
    number = list(MOVIES).index(movie) + 1
    image = Path(f"posters/{number}.jpg")  # optional: add your own poster images
    if image.exists():
        st.image(str(image))
        return
    icon, shade = MOVIES[movie][:2]
    st.markdown(f'<div class="poster" style="background:linear-gradient(160deg,{shade})">'
                f'<div>{icon}</div><h3 style="color:#fff">{movie}</h3></div>',
                unsafe_allow_html=True)


def home():
    st.subheader("Now showing")
    movies = list(MOVIES)
    for start in (0, 3):  # two rows of three cards
        for col, movie in zip(st.columns(3), movies[start:start + 3]):
            with col:
                poster(movie)
                st.caption(MOVIES[movie][2])
                st.button("Book tickets", key=f"m{movie}", on_click=open_movie,
                          args=(movie,))


def movie_page(movie):
    st.button("← All movies", on_click=open_movie, args=(None,))
    left, right = st.columns([2, 1])
    with left:
        st.title(movie)
        st.write(MOVIES[movie][2])
        st.subheader("Today's shows: choose a time")
        times = shows_of(movie)
        for col, (key, time, price) in zip(st.columns(len(times)), times):
            col.button(time, key=f"go{key}", on_click=open_show, args=(key,))
            col.caption(f"from Rs.{price - 50}")
    with right:
        poster(movie)


def seat_page(show):
    movie, time, price = mb.SHOWS[show]
    st.button("← Back to movie", on_click=open_show, args=(None,))
    st.subheader(movie)
    st.caption(f"SID Cinemas · {time}")
    times = shows_of(movie)
    for col, (key, label, _) in zip(st.columns(len(times)), times):
        col.button(label, key=f"t{key}", on_click=open_show, args=(key,),
                   type="primary" if key == show else "secondary")
    taken = mb.booked_seats(bookings, show)
    ss.seats -= taken
    heads = {"H": f"RECLINER · Rs.{price + mb.PremiumTicket.extra}",
             "G": f"CLASSIC · Rs.{price}",
             "B": f"FRONT · Rs.{price + mb.FrontTicket.extra}"}
    for row in reversed(mb.ROWS):
        if row in heads:
            st.markdown(f"<p style='text-align:center'><b>{heads[row]}</b></p>",
                        unsafe_allow_html=True)
        cols = st.columns([1] * 3 + [0.6] + [1] * 6 + [0.6] + [1] * 3)  # aisles
        del cols[10], cols[3]
        for n, col in enumerate(cols, 1):
            seat = f"{row}{n}"
            col.button("✖" if seat in taken else seat, key=f"{show}{seat}",
                       disabled=seat in taken, on_click=toggle, args=(seat,),
                       type="primary" if seat in ss.seats else "secondary")
    st.markdown('<div class="screen">SCREEN THIS WAY</div>', unsafe_allow_html=True)
    st.caption("⬜ Available    🟥 Selected    ✖ Occupied")

    st.subheader("🍿 Add snacks")
    snacks = {}
    for col, (item, cost) in zip(st.columns(len(SNACKS)), SNACKS.items()):
        qty = col.number_input(f"{item} (Rs.{cost})", 0, 10, key=f"sn{item}")
        if qty:
            snacks[item] = qty
    tickets = sum(mb.make_ticket(show, s).price() for s in ss.seats)
    food = sum(SNACKS[i] * q for i, q in snacks.items())

    st.subheader("Booking summary")
    st.write(f"Seats: **{', '.join(sorted(ss.seats)) or 'none'}**")
    for col, label, value in zip(st.columns(3), ("Tickets", "Snacks", "Total"),
                                 (tickets, food, tickets + food)):
        col.metric(label, f"Rs.{value}")
    name = st.text_input("Your name").strip()
    email = st.text_input("Email").strip()
    st.caption("Demo project: no real payment is taken.")
    if st.button("Confirm booking", type="primary"):
        if not ss.seats:
            st.error("Select at least one seat.")
        elif not name:
            st.error("Name is required.")
        elif not re.fullmatch(r"[\w.+-]+@[\w-]+(\.[\w-]+)+", email):
            st.error("Invalid email address.")
        else:
            booking_id = str(max(map(int, bookings), default=100) + 1)
            bookings[booking_id] = {"name": name, "email": email, "show": show,
                                    "seats": sorted(ss.seats), "snacks": snacks,
                                    "total": tickets + food}
            mb.save(bookings)
            ss.ticket, ss.seats = booking_id, set()
            st.rerun()


def ticket_page(booking_id):
    b = bookings[booking_id]
    movie, time, _ = mb.SHOWS[b["show"]]
    st.success("Booking confirmed!")
    st.markdown(f'<div class="ticket"><h3 style="color:#fff">🎟️ {movie}</h3>SID Cinemas · {time}<br>'
                f'<h2 style="color:#fbbf24">{", ".join(b["seats"])}</h2>'
                f'{html.escape(b["name"])} · Booking ID {booking_id}<br>'
                f'<b>Total Rs.{b["total"]}</b></div>', unsafe_allow_html=True)
    st.download_button("Download ticket", mb.describe(booking_id, b),
                       f"ticket_{booking_id}.txt")
    st.button("Book another", on_click=open_movie, args=(None,))


def my_bookings():
    if not bookings:
        st.info("No bookings yet.")
        return
    for i, b in list(bookings.items()):
        with st.container(border=True):
            st.text(mb.describe(i, b))
            if st.button("Cancel booking", key=f"del{i}"):
                del bookings[i]
                mb.save(bookings)
                ss.ticket = None
                st.rerun()
    st.metric("Total collection", f"Rs.{sum(b['total'] for b in bookings.values())}")
    mb.export_csv(bookings)
    with open(mb.CSV_FILE, "rb") as f:
        st.download_button("Download CSV", f.read(), mb.CSV_FILE, "text/csv")


page = st.sidebar.radio("Menu", ["Movies", "My bookings"])
if page == "My bookings":
    my_bookings()
elif ss.ticket in bookings:
    ticket_page(ss.ticket)
elif ss.show:
    seat_page(ss.show)
elif ss.movie:
    movie_page(ss.movie)
else:
    home()
