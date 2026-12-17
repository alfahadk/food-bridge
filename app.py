"""
Food Bridge — interactive prototype
"Don't waste food when someone is waiting for a meal."

Run:  streamlit run app.py
"""

import os
from datetime import datetime, timedelta

import altair as alt
import pandas as pd
import pymysql
import streamlit as st

# MySQL connection settings (override with environment variables)
DB_CONFIG = {
    "host": os.getenv("MYSQL_HOST", "localhost"),
    "port": int(os.getenv("MYSQL_PORT", "3306")),
    "user": os.getenv("MYSQL_USER", "foodbridge"),
    "password": os.getenv("MYSQL_PASSWORD", "foodbridge123"),
    "database": os.getenv("MYSQL_DATABASE", "foodbridge"),
    "charset": "utf8mb4",
    "autocommit": True,
}
# Cloud MySQL services (e.g. TiDB Cloud) need an encrypted connection: set MYSQL_SSL=true
if os.getenv("MYSQL_SSL", "false").lower() in ("1", "true", "yes"):
    import certifi
    DB_CONFIG.update(ssl_ca=certifi.where(), ssl_verify_cert=True, ssl_verify_identity=True)

ROLES = ["Donor", "Person / NGO in need", "Animal Feeder"]
ROLE_ICON = {"Donor": "🎁", "Person / NGO in need": "🤝", "Animal Feeder": "🐕"}
CATEGORIES = ["Cooked meal", "Packaged / Dry food", "Bakery", "Fruits & Vegetables",
              "Dairy", "Leftovers (animal-safe)"]
CAT_ICON = {"Cooked meal": "🍛", "Packaged / Dry food": "📦", "Bakery": "🍞",
            "Fruits & Vegetables": "🥕", "Dairy": "🥛", "Leftovers (animal-safe)": "🦴"}
UNITS = ["servings", "kg", "packets", "litres"]
SUITABLE = ["Humans", "Animals", "Both"]

# Major Coimbatore areas with approximate centre points for the map view
AREAS = {
    "Gandhipuram": (11.0168, 76.9665), "RS Puram": (11.0100, 76.9500),
    "Peelamedu": (11.0270, 77.0150), "Saibaba Colony": (11.0270, 76.9450),
    "Race Course": (11.0010, 76.9780), "Town Hall": (10.9940, 76.9610),
    "Ukkadam": (10.9880, 76.9610), "Singanallur": (10.9990, 77.0320),
    "Ramanathapuram": (11.0000, 76.9990), "Saravanampatti": (11.0790, 77.0000),
    "Ganapathy": (11.0390, 76.9800), "Vadavalli": (11.0240, 76.9020),
    "Kuniyamuthur": (10.9670, 76.9530), "Hope College": (11.0290, 77.0230),
}

DEMO_USERS = {
    "Donor": {"name": "Kovai Grand Hotel", "phone": "9876500001", "role": "Donor"},
    "Person / NGO in need": {"name": "Hope Shelter", "phone": "9000000010", "role": "Person / NGO in need"},
    "Animal Feeder": {"name": "Street Paws", "phone": "9000000020", "role": "Animal Feeder"},
}

TEMPLATES = {
    "🍛 Wedding meals": dict(food_name="Veg meals (rice, sambar, poriyal)", category="Cooked meal",
                             food_type="Veg", suitable_for="Humans", quantity=50.0, unit="servings", hours=4),
    "🍞 Bakery surplus": dict(food_name="Bread & buns", category="Bakery", food_type="Veg",
                              suitable_for="Both", quantity=20.0, unit="packets", hours=20),
    "🥕 Market produce": dict(food_name="Fresh vegetables", category="Fruits & Vegetables", food_type="Veg",
                              suitable_for="Humans", quantity=15.0, unit="kg", hours=24),
    "🦴 Food for strays": dict(food_name="Plain rice & meat trimmings", category="Leftovers (animal-safe)",
                               food_type="Non-veg", suitable_for="Animals", quantity=6.0, unit="kg", hours=6),
}

# --------------------------------------------------------------------------------------
# Look & feel
# --------------------------------------------------------------------------------------

CSS = """
<style>
.block-container {padding-top: 2rem; max-width: 1200px;}
.hero {background: linear-gradient(120deg, #1F3B2D 0%, #2C5240 70%, #3B6B52 100%);
       border-radius: 22px; padding: 30px 34px; margin-bottom: 18px; position: relative; overflow: hidden;}
.hero h1 {color: #FBF7EF !important; margin: 0; font-size: 2.5rem; padding: 0; position: relative; z-index: 1;}
.hero p {color: #C9D8CC; margin: 6px 0 0 0; font-size: 1.1rem; position: relative; z-index: 1; max-width: 72%;}
.hero .q {color: #E3B04B; font-style: italic; margin-top: 10px;}
.hero .blob {position: absolute; right: -40px; top: -40px; width: 200px; height: 200px;
             border-radius: 50%; background: #E07A2F; opacity: .9;}
.hero .blob2 {position: absolute; right: 150px; bottom: -85px; width: 120px; height: 120px;
              border-radius: 50%; background: #E3B04B; opacity: .8;}
.pagehead {font-size: 2rem; font-weight: 800; color: #1F3B2D; margin: 0 0 4px 0;}
.pagesub {color: #4A5A50; margin: 0 0 14px 0;}
.chip {display: inline-block; padding: 3px 11px; border-radius: 999px; font-size: .8rem;
       font-weight: 700; margin: 0 6px 6px 0;}
.veg {background: #DDF0E1; color: #1F5B32;}
.nonveg {background: #F9DCD3; color: #8A2E12;}
.for {background: #FBE3CF; color: #7A3A0E;}
.cat {background: #E8EEF7; color: #283E63;}
.ftitle {font-size: 1.25rem; font-weight: 800; color: #1F3B2D; margin: 2px 0 6px 0;}
.meta {color: #4A5A50; font-size: .9rem; margin: 2px 0;}
.urg {display: inline-block; font-weight: 800; font-size: .85rem; padding: 3px 10px; border-radius: 8px;}
.u-red {background: #FDE2DF; color: #A11D10;}
.u-amber {background: #FDEFD3; color: #8A5300;}
.u-green {background: #DDF0E1; color: #1F5B32;}
.stat {background: #FFFDF8; border-radius: 18px; padding: 18px 20px; border: 1px solid #EADFCB;}
.stat .n {font-size: 2rem; font-weight: 800; color: #1F3B2D; line-height: 1.1;}
.stat .l {color: #4A5A50; font-size: .9rem;}
.steps {display: flex; gap: 0; margin: 8px 0 4px 0;}
.st {flex: 1; text-align: center; font-size: .8rem; color: #8A8F86; position: relative;}
.st .d {width: 28px; height: 28px; border-radius: 50%; margin: 0 auto 4px auto; background: #E6E0D3;
        line-height: 28px; font-weight: 800; color: #6B6F68;}
.st.on .d {background: #E07A2F; color: #1A1F1A;}
.st.on {color: #1F3B2D; font-weight: 700;}
.st.bad .d {background: #A11D10; color: #fff;}
.rolecard {background: #FFFDF8; border: 1px solid #EADFCB; border-radius: 18px; padding: 18px; text-align: center;}
.rolecard .i {font-size: 2.4rem;}
.rolecard .t {font-weight: 800; color: #1F3B2D; margin-top: 4px;}
.rolecard .s {color: #4A5A50; font-size: .85rem;}
div[data-testid="stVerticalBlockBorderWrapper"] {border-radius: 18px;}
.stButton > button {border-radius: 999px; font-weight: 700;}
</style>
"""


# --------------------------------------------------------------------------------------
# Database
# --------------------------------------------------------------------------------------

@st.cache_resource(show_spinner=False)
def init_db():
    """Create the database and tables once per server start."""
    try:
        admin = pymysql.connect(**{k: v for k, v in DB_CONFIG.items() if k != "database"})
        with admin.cursor() as cur:
            cur.execute(f"CREATE DATABASE IF NOT EXISTS `{DB_CONFIG['database']}` CHARACTER SET utf8mb4")
        admin.close()
    except pymysql.MySQLError:
        pass  # the user may not be allowed to create databases; the one it uses may already exist
    with get_conn() as conn, conn.cursor() as cur:
        cur.execute("""
            CREATE TABLE IF NOT EXISTS listings (
                id            INT AUTO_INCREMENT PRIMARY KEY,
                donor_name    VARCHAR(120) NOT NULL,
                donor_phone   VARCHAR(20)  NOT NULL,
                food_name     VARCHAR(200) NOT NULL,
                category      VARCHAR(60),
                food_type     VARCHAR(20),
                suitable_for  VARCHAR(20),
                quantity      DOUBLE       NOT NULL,
                unit          VARCHAR(20),
                prepared_at   DATETIME,
                best_before   DATETIME     NOT NULL,
                area          VARCHAR(80),
                address       VARCHAR(255),
                notes         TEXT,
                status        VARCHAR(20)  NOT NULL DEFAULT 'Available',
                created_at    DATETIME     NOT NULL,
                INDEX idx_status_expiry (status, best_before),
                INDEX idx_donor (donor_phone)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4""")
        cur.execute("""
            CREATE TABLE IF NOT EXISTS requests (
                id              INT AUTO_INCREMENT PRIMARY KEY,
                listing_id      INT          NOT NULL,
                requester_name  VARCHAR(120),
                requester_phone VARCHAR(20),
                requester_role  VARCHAR(40),
                quantity        DOUBLE       NOT NULL,
                pickup_time     VARCHAR(20),
                message         TEXT,
                status          VARCHAR(20)  NOT NULL DEFAULT 'Pending',
                created_at      DATETIME     NOT NULL,
                INDEX idx_requester (requester_phone),
                CONSTRAINT fk_request_listing FOREIGN KEY (listing_id)
                    REFERENCES listings(id) ON DELETE CASCADE
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4""")
    return True


def get_conn():
    return pymysql.connect(**DB_CONFIG)


def q(sql, params=()):
    """Run a SELECT and return the rows as a DataFrame."""
    with get_conn() as conn, conn.cursor() as cur:
        cur.execute(sql.replace("?", "%s"), params)
        cols = [d[0] for d in cur.description]
        return pd.DataFrame(list(cur.fetchall()), columns=cols)


def run(sql, params=()):
    """Run an INSERT / UPDATE / DELETE and return the new row id."""
    with get_conn() as conn, conn.cursor() as cur:
        cur.execute(sql.replace("?", "%s"), params)
        return cur.lastrowid


def now():
    return datetime.now().replace(second=0, microsecond=0)


def iso(dt):
    """Values stored in DATETIME columns (kept to the minute)."""
    return dt.replace(second=0, microsecond=0)


def to_dt(value):
    if isinstance(value, pd.Timestamp):
        return value.to_pydatetime()
    if isinstance(value, str):
        return datetime.fromisoformat(value)
    return value


def fmt(ts):
    return to_dt(ts).strftime("%d %b, %I:%M %p")


def expire_old_listings():
    run("UPDATE listings SET status='Expired' WHERE status='Available' AND best_before < ?", (now(),))


def taken_qty(listing_id):
    return q("SELECT COALESCE(SUM(quantity),0) AS t FROM requests "
             "WHERE listing_id=? AND status IN ('Accepted','Collected')", (int(listing_id),))["t"][0]


def remaining_qty(listing_id, total):
    return max(total - taken_qty(listing_id), 0)


def insert_listing(d):
    return run("""INSERT INTO listings (donor_name, donor_phone, food_name, category, food_type, suitable_for,
                  quantity, unit, prepared_at, best_before, area, address, notes, status, created_at)
                  VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,'Available',?)""",
               (d["donor_name"], d["donor_phone"], d["food_name"], d["category"], d["food_type"],
                d["suitable_for"], d["quantity"], d["unit"], iso(d["prepared_at"]), iso(d["best_before"]),
                d["area"], d["address"], d["notes"], iso(now())))


def seed_demo_data():
    t = now()
    demo = [
        ("Kovai Grand Hotel", "9876500001", "Veg Biryani", "Cooked meal", "Veg", "Humans", 40, "servings",
         -1, 5, "Gandhipuram", "Cross Cut Road, near bus stand", "Packed in foil containers"),
        ("Sri Lakshmi Mahal", "9876500002", "Chapati & Dal", "Cooked meal", "Veg", "Both", 60, "servings",
         -2, 3, "RS Puram", "DB Road, Main Hall", "Bring your own containers"),
        ("FreshMart Store", "9876500003", "Bread loaves (1 day left)", "Bakery", "Veg", "Both", 25, "packets",
         0, 20, "Peelamedu", "Avinashi Road", "Sealed packets"),
        ("Green Chicken Centre", "9876500004", "Chicken trimmings (unseasoned)", "Leftovers (animal-safe)",
         "Non-veg", "Animals", 8, "kg", 0, 6, "Singanallur", "Trichy Road", "Plain, no spices — safe for dogs"),
        ("Campus Canteen", "9876500005", "Rice & Sambar", "Cooked meal", "Veg", "Humans", 30, "servings",
         -0.5, 1.5, "Saibaba Colony", "NSR Road, college gate 2", "Expiring soon — please collect quickly"),
        ("Kovai Grand Hotel", "9876500001", "Fruit salad cups", "Fruits & Vegetables", "Veg", "Humans", 15, "packets",
         -1, 8, "Gandhipuram", "Cross Cut Road, near bus stand", "Chilled"),
        ("Daily Dairy", "9876500006", "Curd packets", "Dairy", "Veg", "Humans", 12, "litres",
         0, 10, "Race Course", "Race Course Road", "Keep cool"),
    ]
    for d in demo:
        insert_listing(dict(donor_name=d[0], donor_phone=d[1], food_name=d[2], category=d[3], food_type=d[4],
                            suitable_for=d[5], quantity=d[6], unit=d[7], prepared_at=t + timedelta(hours=d[8]),
                            best_before=t + timedelta(hours=d[9]), area=d[10], address=d[11], notes=d[12]))
    # a little history so the impact page has something to show
    lid = q("SELECT id FROM listings WHERE food_name='Chapati & Dal'")["id"][0]
    for name, phone, role, qty, status in [("Hope Shelter", "9000000010", "Person / NGO in need", 20, "Collected"),
                                           ("Street Paws", "9000000020", "Animal Feeder", 10, "Collected"),
                                           ("Anbu Home", "9000000030", "Person / NGO in need", 15, "Accepted")]:
        run("""INSERT INTO requests (listing_id, requester_name, requester_phone, requester_role, quantity,
               pickup_time, message, status, created_at) VALUES (?,?,?,?,?,?,?,?,?)""",
            (int(lid), name, phone, role, qty, (t + timedelta(hours=1)).strftime("%I:%M %p"), "", status, iso(t)))
    lid2 = q("SELECT id FROM listings WHERE food_name='Veg Biryani'")["id"][0]
    run("""INSERT INTO requests (listing_id, requester_name, requester_phone, requester_role, quantity,
           pickup_time, message, status, created_at) VALUES (?,?,?,?,?,?,?,?,?)""",
        (int(lid2), "Anbu Home", "9000000030", "Person / NGO in need", 25,
         (t + timedelta(minutes=45)).strftime("%I:%M %p"), "For 25 children at our home", "Pending", iso(t)))


# --------------------------------------------------------------------------------------
# UI helpers
# --------------------------------------------------------------------------------------

def user():
    return st.session_state.get("user")


def sign_in(u):
    st.session_state.user = dict(u)
    st.session_state._goto = "find" if u["role"] != "Donor" else "donations"
    st.toast(f"Welcome, {u['name']}! {ROLE_ICON[u['role']]}")


def hours_left(best_before):
    return (to_dt(best_before) - datetime.now()).total_seconds() / 3600


def urgency_html(best_before):
    h = hours_left(best_before)
    if h <= 2:
        return f'<span class="urg u-red">⏰ {max(int(h * 60), 0)} min left</span>'
    if h <= 6:
        return f'<span class="urg u-amber">⏳ {h:.1f} h left</span>'
    return f'<span class="urg u-green">✅ Fresh · {h:.0f} h left</span>'


def chips_html(row):
    veg = '<span class="chip veg">🟢 Veg</span>' if row["food_type"] == "Veg" else '<span class="chip nonveg">🔴 Non-veg</span>'
    who = {"Humans": "🍽️ People", "Animals": "🐕 Animals", "Both": "🍽️🐕 People & animals"}[row["suitable_for"]]
    return f'{veg}<span class="chip for">{who}</span><span class="chip cat">{CAT_ICON.get(row["category"], "🍱")} {row["category"]}</span>'


def stat_box(col, number, label):
    col.markdown(f'<div class="stat"><div class="n">{number}</div><div class="l">{label}</div></div>',
                 unsafe_allow_html=True)


def timeline_html(status):
    steps = ["Requested", "Accepted", "Collected"]
    reached = {"Pending": 1, "Accepted": 2, "Collected": 3, "Declined": 1}[status]
    out = '<div class="steps">'
    for i, s in enumerate(steps, 1):
        cls = "st on" if i <= reached else "st"
        mark = "✓" if i <= reached else str(i)
        if status == "Declined" and i == 2:
            cls, mark, s = "st bad", "✕", "Declined"
        out += f'<div class="{cls}"><div class="d">{mark}</div>{s}</div>'
    return out + "</div>"


def page_header(title, sub):
    st.markdown(f'<p class="pagehead">{title}</p><p class="pagesub">{sub}</p>', unsafe_allow_html=True)


# --------------------------------------------------------------------------------------
# Pages
# --------------------------------------------------------------------------------------

def page_home():
    st.markdown("""<div class="hero"><div class="blob"></div><div class="blob2"></div>
        <h1>🍲 Food Bridge</h1>
        <p>Connecting surplus food with people, community kitchens and animal feeders.</p>
        <p class="q">“Don't waste food when someone is waiting for a meal.”</p></div>""",
                unsafe_allow_html=True)
    show_impact_metrics()
    st.write("")

    if not user():
        st.subheader("👋 Try it instantly")
        st.caption("Pick a role to explore the app with a demo account — no typing needed.")
        cols = st.columns(3)
        blurbs = {"Donor": "List surplus food and manage requests",
                  "Person / NGO in need": "Find nearby meals and request them",
                  "Animal Feeder": "Find animal-safe food for strays"}
        for col, role in zip(cols, ROLES):
            with col:
                st.markdown(f'<div class="rolecard"><div class="i">{ROLE_ICON[role]}</div>'
                            f'<div class="t">{role}</div><div class="s">{blurbs[role]}</div></div>',
                            unsafe_allow_html=True)
                label = {"Donor": "Try as donor", "Person / NGO in need": "Try as NGO",
                         "Animal Feeder": "Try as feeder"}[role]
                if st.button(label, key=f"demo_{role}", width="stretch", type="primary",
                             help=f"Signs in as the demo account {DEMO_USERS[role]['name']}"):
                    sign_in(DEMO_USERS[role])
                    st.rerun()
        st.caption("Or sign in with your own name and phone number from the sidebar.")

    st.divider()
    st.subheader("How it works")
    s = st.columns(4)
    for col, (icon, t, d) in zip(s, [("📝", "List", "Donor posts food, quantity, expiry and location."),
                                      ("🔎", "Find", "Recipients filter nearby food for people or animals."),
                                      ("🙋", "Request", "Recipient asks for a quantity; donor accepts."),
                                      ("📦", "Collect", "Food is picked up and impact numbers grow.")]):
        with col.container(border=True):
            st.markdown(f"### {icon}\n**{t}**\n\n{d}")


def show_impact_metrics():
    collected = q("SELECT r.quantity, l.unit FROM requests r JOIN listings l ON l.id=r.listing_id "
                  "WHERE r.status='Collected'")
    servings = int(collected[collected.unit == "servings"]["quantity"].sum())
    kg = collected[collected.unit == "kg"]["quantity"].sum()
    active = int(q("SELECT COUNT(*) n FROM listings WHERE status='Available'")["n"][0])
    donors = int(q("SELECT COUNT(DISTINCT donor_phone) n FROM listings")["n"][0])
    c = st.columns(4)
    stat_box(c[0], f"🍛 {servings}", "Meals delivered")
    stat_box(c[1], f"⚖️ {kg:.1f}", "Kg of food saved")
    stat_box(c[2], f"📦 {active}", "Live listings")
    stat_box(c[3], f"🙌 {donors}", "Donors")


def available_listings():
    df = q("SELECT * FROM listings WHERE status='Available' ORDER BY best_before ASC")
    if df.empty:
        return df
    df["left"] = [remaining_qty(r.id, r.quantity) for r in df.itertuples()]
    df["hours_left"] = df["best_before"].map(hours_left)
    return df[df["left"] > 0]


def page_find():
    page_header("🔎 Find Food", "Fresh surplus food near you, most urgent first.")
    df = available_listings()

    with st.container(border=True):
        role = user()["role"] if user() else None
        default_for = {"Animal Feeder": "🐕 Animals", "Person / NGO in need": "🍽️ People"}.get(role, "All")
        who = st.segmented_control("Food for", ["All", "🍽️ People", "🐕 Animals"], default=default_for,
                                   key="f_who")
        c1, c2, c3 = st.columns([2, 1, 1])
        cats = c1.pills("Category", CATEGORIES, selection_mode="multi", key="f_cat",
                        format_func=lambda c: f"{CAT_ICON[c]} {c}")
        areas = sorted(df["area"].unique().tolist()) if not df.empty else []
        area = c2.multiselect("Area", areas, key="f_area", placeholder="All areas")
        sort = c3.selectbox("Sort by", ["⏰ Expiring soonest", "📦 Most quantity", "🆕 Newest"], key="f_sort")
        c4, c5, c6 = st.columns([2, 1, 1])
        search = c4.text_input("Search", placeholder="biryani, bread, rice…", key="f_q")
        ftype = c5.segmented_control("Type", ["Veg", "Non-veg"], key="f_type")
        urgent = c6.toggle("Expiring in 6 h", key="f_urgent")

    if not df.empty:
        if who == "🍽️ People":
            df = df[df.suitable_for.isin(["Humans", "Both"])]
        elif who == "🐕 Animals":
            df = df[df.suitable_for.isin(["Animals", "Both"])]
        if cats:
            df = df[df.category.isin(cats)]
        if area:
            df = df[df.area.isin(area)]
        if ftype:
            df = df[df.food_type == ftype]
        if urgent:
            df = df[df.hours_left <= 6]
        if search:
            df = df[df.food_name.str.contains(search, case=False) | df.notes.str.contains(search, case=False)]
        if sort.startswith("📦"):
            df = df.sort_values("left", ascending=False)
        elif sort.startswith("🆕"):
            df = df.sort_values("created_at", ascending=False)

    v1, v2 = st.columns([1, 3])
    view = v1.segmented_control("View", ["🗂️ Cards", "🗺️ Map"], default="🗂️ Cards", key="f_view",
                                label_visibility="collapsed")
    v2.caption(f"**{len(df)}** listing(s) match · most urgent first")
    if not view or not view.startswith("🗺️"):
        if df.empty:
            st.info("No food matches these filters right now. Try clearing a filter.")
        else:
            rows = list(df.to_dict("records"))
            for i in range(0, len(rows), 3):
                cols = st.columns(3)
                for col, row in zip(cols, rows[i:i + 3]):
                    with col:
                        listing_card(row)
    else:
        pts = [{"lat": AREAS[r["area"]][0], "lon": AREAS[r["area"]][1], "food": r["food_name"],
                "size": 80 + 5 * r["left"],
                "color": "#C0392B" if r["hours_left"] <= 2 else ("#E07A2F" if r["hours_left"] <= 6 else "#2C8A4B")}
               for r in df.to_dict("records") if r["area"] in AREAS]
        if pts:
            st.map(pd.DataFrame(pts), latitude="lat", longitude="lon", size="size", color="color", zoom=12)
            st.caption("🔴 under 2 h · 🟠 under 6 h · 🟢 fresh — bigger dots mean more food.")
        else:
            st.info("No mappable listings for these filters.")


def listing_card(row):
    with st.container(border=True):
        st.markdown(urgency_html(row["best_before"]), unsafe_allow_html=True)
        st.markdown(f'<div class="ftitle">{row["food_name"]}</div>{chips_html(row)}', unsafe_allow_html=True)
        frac = row["left"] / row["quantity"] if row["quantity"] else 0
        st.progress(min(max(frac, 0.0), 1.0), text=f"**{row['left']:g} of {row['quantity']:g} {row['unit']}** left")
        st.markdown(f'<p class="meta">📍 <b>{row["area"]}</b> · by {row["donor_name"]}</p>'
                    f'<p class="meta">🕒 Best before {fmt(row["best_before"])}</p>'
                    + (f'<p class="meta">📝 {row["notes"]}</p>' if row["notes"] else ""),
                    unsafe_allow_html=True)
        u = user()
        if not u:
            if st.button("Sign in to request", key=f"si_{row['id']}", width="stretch"):
                st.session_state._goto = "home"
                st.rerun()
        elif u["role"] == "Donor":
            st.caption("Donors can't request food — switch role in the sidebar.")
        elif u["role"] == "Animal Feeder" and row["suitable_for"] == "Humans":
            st.caption("🍽️ Marked for people only.")
        elif u["role"] != "Animal Feeder" and row["suitable_for"] == "Animals":
            st.caption("🐕 For animals only — not safe for people.")
        else:
            if st.button("🙋 Request this food", key=f"rq_{row['id']}", type="primary", width="stretch"):
                request_dialog(int(row["id"]))


@st.dialog("🙋 Request food")
def request_dialog(listing_id):
    u = user()
    row = q("SELECT * FROM listings WHERE id=?", (listing_id,)).iloc[0]
    left = remaining_qty(listing_id, row.quantity)
    st.markdown(f"**{row.food_name}** · {row.area}")
    st.markdown(urgency_html(row.best_before), unsafe_allow_html=True)
    already = q("SELECT COUNT(*) n FROM requests WHERE listing_id=? AND requester_phone=? "
                "AND status IN ('Pending','Accepted')", (listing_id, u["phone"]))["n"][0]
    if already:
        st.info("You already have an open request for this item. Track it in **My Requests**.")
        return
    qty = st.slider(f"How many {row.unit}?", min_value=1, max_value=max(int(left), 1),
                    value=min(int(left), 10))
    pickup = st.time_input("Pickup time", value=(now() + timedelta(minutes=30)).time().replace(second=0, microsecond=0))
    msg = st.text_area("Message to donor", placeholder="e.g. For 20 children at our shelter")
    if st.button("Send request", type="primary", width="stretch"):
        run("""INSERT INTO requests (listing_id, requester_name, requester_phone, requester_role,
               quantity, pickup_time, message, status, created_at) VALUES (?,?,?,?,?,?,?,'Pending',?)""",
            (listing_id, u["name"], u["phone"], u["role"], qty, pickup.strftime("%I:%M %p"), msg.strip(), iso(now())))
        st.toast(f"Request sent for {qty} {row.unit} of {row.food_name} ✅")
        st.rerun()


def apply_template():
    choice = st.session_state.get("tpl")
    if choice and choice in TEMPLATES:
        t = TEMPLATES[choice]
        for k in ["food_name", "category", "food_type", "suitable_for", "quantity", "unit"]:
            st.session_state[f"d_{k}"] = t[k]
        st.session_state["d_hours"] = t["hours"]


def page_donate():
    u = user()
    page_header("🎁 Donate Surplus Food", "Fill in the details — the preview on the right updates as you type.")
    if not u or u["role"] != "Donor":
        st.warning("Sign in as a **Donor** to list food.")
        if st.button("🎁 Continue as demo donor (Kovai Grand Hotel)", type="primary"):
            sign_in(DEMO_USERS["Donor"])
            st.session_state._goto = "donate"
            st.rerun()
        return

    st.pills("⚡ Quick fill", list(TEMPLATES), key="tpl", on_change=apply_template)
    left, right = st.columns([3, 2], gap="large")
    with left:
        with st.container(border=True):
            food_name = st.text_input("Food name *", placeholder="e.g. Veg Pulao", key="d_food_name")
            a, b = st.columns(2)
            category = a.selectbox("Category", CATEGORIES, key="d_category",
                                   format_func=lambda c: f"{CAT_ICON[c]} {c}")
            food_type = b.segmented_control("Type", ["Veg", "Non-veg"], default="Veg", key="d_food_type")
            a, b = st.columns(2)
            quantity = a.number_input("Quantity *", min_value=1.0, step=1.0, value=10.0, key="d_quantity")
            unit = b.selectbox("Unit", UNITS, key="d_unit")
            suitable_for = st.segmented_control("Suitable for", SUITABLE, default="Humans", key="d_suitable_for",
                                                help="Mark 'Animals' for food not fit for people but safe for strays.")
            hours = st.slider("⏳ Safe to eat for the next… (hours)", 1, 48, 4, key="d_hours")
            a, b = st.columns([1, 2])
            area = a.selectbox("Area *", list(AREAS) + ["Other"], key="d_area")
            if area == "Other":
                area = a.text_input("Your area", key="d_area_other")
            address = b.text_input("Pickup address / landmark", key="d_address")
            notes = st.text_area("Notes for recipients", placeholder="Packaging, pickup instructions, allergens…",
                                 key="d_notes", height=80)
            st.markdown("**✅ Food safety checklist**")
            ok1 = st.checkbox("The food is fresh, hygienically stored and not spoiled.", key="d_ok1")
            ok2 = st.checkbox("The time above is accurate.", key="d_ok2")

    best_before = now() + timedelta(hours=hours)
    preview = dict(food_name=food_name or "Your food", food_type=food_type or "Veg",
                   suitable_for=suitable_for or "Humans", category=category, best_before=iso(best_before),
                   left=quantity, quantity=quantity, unit=unit, area=area or "—", donor_name=u["name"],
                   notes=notes)
    with right:
        st.markdown("**👀 Live preview**")
        with st.container(border=True):
            st.markdown(urgency_html(preview["best_before"]), unsafe_allow_html=True)
            st.markdown(f'<div class="ftitle">{preview["food_name"]}</div>{chips_html(preview)}',
                        unsafe_allow_html=True)
            st.progress(1.0, text=f"**{quantity:g} {unit}** available")
            st.markdown(f'<p class="meta">📍 <b>{preview["area"]}</b> · by {u["name"]}</p>'
                        f'<p class="meta">🕒 Best before {best_before.strftime("%d %b, %I:%M %p")}</p>'
                        + (f'<p class="meta">📝 {notes}</p>' if notes else ""), unsafe_allow_html=True)
        missing = [m for m, bad in [("food name", not food_name.strip()), ("area", not (area or "").strip()),
                                    ("safety checklist", not (ok1 and ok2)), ("type", not food_type),
                                    ("suitable for", not suitable_for)] if bad]
        if missing:
            st.caption("Still needed: " + ", ".join(missing))
        if st.button("📢 Publish listing", type="primary", width="stretch", disabled=bool(missing)):
            insert_listing(dict(donor_name=u["name"], donor_phone=u["phone"], food_name=food_name.strip(),
                                category=category, food_type=food_type, suitable_for=suitable_for,
                                quantity=quantity, unit=unit, prepared_at=now(), best_before=best_before,
                                area=area.strip(), address=address.strip(), notes=notes.strip()))
            for k in list(st.session_state):
                if k.startswith("d_") or k == "tpl":
                    del st.session_state[k]
            st.toast(f"‘{food_name}’ is live! 🎉")
            st.balloons()
            st.session_state._goto = "donations"
            st.rerun()


def page_my_donations():
    u = user()
    page_header("📋 My Donations", "Accept requests, then mark food as collected.")
    listings = q("SELECT * FROM listings WHERE donor_phone=? ORDER BY created_at DESC", (u["phone"],))
    if listings.empty:
        st.info("You haven't listed any food yet.")
        if st.button("🎁 List food now", type="primary"):
            st.session_state._goto = "donate"
            st.rerun()
        return

    pending = q("SELECT COUNT(*) n FROM requests r JOIN listings l ON l.id=r.listing_id "
                "WHERE l.donor_phone=? AND r.status='Pending'", (u["phone"],))["n"][0]
    c = st.columns(3)
    stat_box(c[0], f"🔔 {pending}", "Requests waiting for you")
    stat_box(c[1], f"📦 {int((listings.status == 'Available').sum())}", "Active listings")
    served = q("SELECT COALESCE(SUM(r.quantity),0) s FROM requests r JOIN listings l ON l.id=r.listing_id "
               "WHERE l.donor_phone=? AND r.status='Collected'", (u["phone"],))["s"][0]
    stat_box(c[2], f"🍛 {served:g}", "Units collected from you")
    st.write("")

    active, history = st.tabs(["🟢 Active", "🗂️ History"])
    for tab, subset in [(active, listings[listings.status == "Available"]),
                        (history, listings[listings.status != "Available"])]:
        with tab:
            if subset.empty:
                st.caption("Nothing here yet.")
            for l in subset.to_dict("records"):
                donor_listing(l)


def donor_listing(l):
    left = remaining_qty(l["id"], l["quantity"])
    with st.container(border=True):
        h1, h2 = st.columns([3, 1])
        h1.markdown(f'<div class="ftitle">{CAT_ICON.get(l["category"], "🍱")} {l["food_name"]}</div>'
                    f'<p class="meta">📍 {l["area"]} · best before {fmt(l["best_before"])} · <b>{l["status"]}</b></p>',
                    unsafe_allow_html=True)
        if l["status"] == "Available":
            h2.markdown(urgency_html(l["best_before"]), unsafe_allow_html=True)
        st.progress(min(left / l["quantity"], 1.0) if l["quantity"] else 0,
                    text=f"{left:g} of {l['quantity']:g} {l['unit']} still available")
        reqs = q("SELECT * FROM requests WHERE listing_id=? ORDER BY created_at", (int(l["id"]),))
        for r in reqs.to_dict("records"):
            c1, c2, c3 = st.columns([4, 1.2, 1.2])
            icon = "🐕" if r["requester_role"] == "Animal Feeder" else "🤝"
            c1.markdown(f"{icon} **{r['requester_name']}** · 📞 {r['requester_phone']}  \n"
                        f"Wants **{r['quantity']:g} {l['unit']}** at {r['pickup_time']}"
                        + (f" · _“{r['message']}”_" if r["message"] else ""))
            if r["status"] == "Pending":
                if c2.button("✅ Accept", key=f"acc{r['id']}", disabled=r["quantity"] > left, width="stretch"):
                    run("UPDATE requests SET status='Accepted' WHERE id=?", (r["id"],))
                    st.toast(f"Accepted {r['requester_name']}'s request")
                    st.rerun()
                if c3.button("✕ Decline", key=f"rej{r['id']}", width="stretch"):
                    run("UPDATE requests SET status='Declined' WHERE id=?", (r["id"],))
                    st.toast("Request declined")
                    st.rerun()
            elif r["status"] == "Accepted":
                c2.markdown("🟠 **Accepted**")
                if c3.button("📦 Collected", key=f"col{r['id']}", width="stretch"):
                    run("UPDATE requests SET status='Collected' WHERE id=?", (r["id"],))
                    if remaining_qty(l["id"], l["quantity"]) <= 0 and not q(
                            "SELECT 1 FROM requests WHERE listing_id=? AND status IN ('Pending','Accepted')",
                            (int(l["id"]),)).shape[0]:
                        run("UPDATE listings SET status='Collected' WHERE id=?", (int(l["id"]),))
                    st.toast("Marked as collected — thank you! 🙏")
                    st.balloons()
                    st.rerun()
            else:
                c2.markdown({"Collected": "✅ **Collected**", "Declined": "✕ Declined"}.get(r["status"], r["status"]))
        if not len(reqs):
            st.caption("No requests yet — it's visible to everyone in Find Food.")
        if l["status"] == "Available" and st.button("Close listing", key=f"close{l['id']}", type="tertiary"):
            run("UPDATE listings SET status='Closed' WHERE id=?", (int(l["id"]),))
            run("UPDATE requests SET status='Declined' WHERE listing_id=? AND status='Pending'", (int(l["id"]),))
            st.toast("Listing closed")
            st.rerun()


def page_my_requests():
    u = user()
    page_header("🧾 My Requests", "Track every request from sent to collected.")
    df = q("""SELECT r.*, l.food_name, l.unit, l.area, l.address, l.donor_name, l.donor_phone, l.category
              FROM requests r JOIN listings l ON l.id=r.listing_id
              WHERE r.requester_phone=? ORDER BY r.created_at DESC""", (u["phone"],))
    if df.empty:
        st.info("No requests yet.")
        if st.button("🔎 Find food", type="primary"):
            st.session_state._goto = "find"
            st.rerun()
        return
    for r in df.to_dict("records"):
        with st.container(border=True):
            a, b = st.columns([3, 2])
            a.markdown(f'<div class="ftitle">{CAT_ICON.get(r["category"], "🍱")} {r["food_name"]}</div>'
                       f'<p class="meta">{r["quantity"]:g} {r["unit"]} · pickup {r["pickup_time"]} · {r["area"]}</p>',
                       unsafe_allow_html=True)
            b.markdown(timeline_html(r["status"]), unsafe_allow_html=True)
            if r["status"] == "Accepted":
                st.success(f"📍 Pick up at **{r['address'] or r['area']}** ({r['area']}) by {r['pickup_time']}  \n"
                           f"Donor: {r['donor_name']} · 📞 {r['donor_phone']}")
            elif r["status"] == "Pending":
                c1, c2 = st.columns([3, 1])
                c1.caption("⏳ Waiting for the donor to respond.")
                if c2.button("Cancel", key=f"cancel{r['id']}", type="tertiary"):
                    run("DELETE FROM requests WHERE id=?", (r["id"],))
                    st.toast("Request cancelled")
                    st.rerun()
            elif r["status"] == "Collected":
                st.caption("🙏 Collected. Thank you for making sure this food was not wasted.")
                st.feedback("stars", key=f"fb{r['id']}")


def page_impact():
    page_header("📊 Impact Dashboard", "Every collected request is food that didn't go to waste.")
    show_impact_metrics()
    st.write("")

    collected = q("""SELECT r.quantity, r.requester_role, l.category, l.unit, l.area, l.donor_name
                     FROM requests r JOIN listings l ON l.id=r.listing_id WHERE r.status='Collected'""")
    listings = q("SELECT status, category FROM listings")
    palette = ["#E07A2F", "#1F3B2D", "#E3B04B", "#6A9C78", "#A14A14", "#8FB3C8"]

    c1, c2 = st.columns(2)
    with c1.container(border=True):
        st.markdown("**Who received the food**")
        if collected.empty:
            st.caption("No collections yet.")
        else:
            d = collected.groupby("requester_role", as_index=False)["quantity"].sum()
            st.altair_chart(alt.Chart(d).mark_arc(innerRadius=60).encode(
                theta="quantity:Q",
                color=alt.Color("requester_role:N", title="Recipient", scale=alt.Scale(range=palette)),
                tooltip=["requester_role", "quantity"]).properties(height=280))
    with c2.container(border=True):
        st.markdown("**What happened to listings**")
        if listings.empty:
            st.caption("No listings yet.")
        else:
            d = listings["status"].value_counts().rename_axis("status").reset_index(name="count")
            st.altair_chart(alt.Chart(d).mark_bar(cornerRadiusEnd=6).encode(
                x=alt.X("count:Q", title="Listings"), y=alt.Y("status:N", sort="-x", title=None),
                color=alt.Color("status:N", legend=None, scale=alt.Scale(range=palette)),
                tooltip=["status", "count"]).properties(height=280))

    c3, c4 = st.columns(2)
    with c3.container(border=True):
        st.markdown("**Food listed by category**")
        if not listings.empty:
            d = listings["category"].value_counts().rename_axis("category").reset_index(name="count")
            st.altair_chart(alt.Chart(d).mark_bar(cornerRadiusEnd=6, color="#E07A2F").encode(
                x=alt.X("count:Q", title="Listings"), y=alt.Y("category:N", sort="-x", title=None),
                tooltip=["category", "count"]).properties(height=260))
    with c4.container(border=True):
        st.markdown("**🏆 Top donors (units collected)**")
        if collected.empty:
            st.caption("No collections yet.")
        else:
            d = collected.groupby("donor_name", as_index=False)["quantity"].sum().sort_values("quantity", ascending=False)
            st.dataframe(d.rename(columns={"donor_name": "Donor", "quantity": "Units"}), hide_index=True,
                         width="stretch", column_config={"Units": st.column_config.ProgressColumn(
                             "Units", format="%d", min_value=0, max_value=float(d["quantity"].max()))})

    expired = int((listings.status == "Expired").sum()) if not listings.empty else 0
    if expired:
        st.warning(f"⌛ {expired} listing(s) expired before pickup — faster coordination could save these.")


# --------------------------------------------------------------------------------------
# App shell
# --------------------------------------------------------------------------------------

def sidebar():
    u = user()
    st.sidebar.markdown("## 🍲 Food Bridge")
    if u:
        with st.sidebar.container(border=True):
            st.markdown(f"**{ROLE_ICON[u['role']]} {u['name']}**  \n{u['role']}")
            new_role = st.selectbox("Switch demo role", ROLES, index=ROLES.index(u["role"]), key="role_switch")
            if new_role != u["role"]:
                sign_in(DEMO_USERS[new_role])
                st.rerun()
            if st.button("Sign out", type="tertiary"):
                del st.session_state["user"]
                st.session_state._goto = "home"
                st.rerun()
    else:
        with st.sidebar.expander("🔑 Sign in with your details", expanded=False):
            with st.form("login"):
                name = st.text_input("Name / Organisation")
                phone = st.text_input("Phone number")
                role = st.selectbox("I am a…", ROLES)
                if st.form_submit_button("Continue", type="primary"):
                    if name.strip() and phone.strip().isdigit() and len(phone.strip()) >= 10:
                        sign_in({"name": name.strip(), "phone": phone.strip(), "role": role})
                        st.rerun()
                    else:
                        st.error("Enter a name and a valid 10-digit phone number.")

    pages = {"home": "🏠 Home", "find": "🔎 Find Food"}
    if u and u["role"] == "Donor":
        pending = q("SELECT COUNT(*) n FROM requests r JOIN listings l ON l.id=r.listing_id "
                    "WHERE l.donor_phone=? AND r.status='Pending'", (u["phone"],))["n"][0]
        pages["donate"] = "🎁 Donate Food"
        pages["donations"] = "📋 My Donations" + (f"  🔔 {pending}" if pending else "")
    elif u:
        open_n = q("SELECT COUNT(*) n FROM requests WHERE requester_phone=? AND status IN ('Pending','Accepted')",
                   (u["phone"],))["n"][0]
        pages["requests"] = "🧾 My Requests" + (f"  ({open_n})" if open_n else "")
    else:
        pages["donate"] = "🎁 Donate Food"
    pages["impact"] = "📊 Impact"

    if "_goto" in st.session_state:
        st.session_state.page = st.session_state.pop("_goto")
    if st.session_state.get("page") not in pages:
        st.session_state.page = "home"
    st.sidebar.radio("Navigate", list(pages), format_func=pages.get, key="page", label_visibility="collapsed")

    st.sidebar.divider()
    if q("SELECT COUNT(*) n FROM listings")["n"][0] == 0:
        if st.sidebar.button("➕ Load demo data", type="primary"):
            seed_demo_data()
            st.toast("Demo data loaded")
            st.rerun()
    st.sidebar.caption("🛡️ Recipients should check food before eating it. "
                       "Listings disappear automatically at their best-before time.")
    return {"home": page_home, "find": page_find, "donate": page_donate, "donations": page_my_donations,
            "requests": page_my_requests, "impact": page_impact}[st.session_state.page]


def main():
    st.set_page_config(page_title="Food Bridge", page_icon="🍲", layout="wide")
    st.markdown(CSS, unsafe_allow_html=True)
    try:
        init_db()
    except pymysql.MySQLError as e:
        st.error(f"Can't connect to the MySQL database ({e.args[-1]}).")
        st.info("Start MySQL and check the MYSQL_HOST, MYSQL_USER, MYSQL_PASSWORD and MYSQL_DATABASE settings. "
                "See README.md for setup steps.")
        st.stop()
    expire_old_listings()
    page = sidebar()
    page()


if __name__ == "__main__":
    main()
