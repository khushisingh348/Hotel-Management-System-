"""
╔══════════════════════════════════════════════════════════════════════╗
║        HOTEL STAYENZA — Multi-Window Role-Based System              ║
║        Admin Window · Manager Window · Customer Window              ║
║        Dark-Gold Luxury Theme · Full OOP Architecture               ║
╚══════════════════════════════════════════════════════════════════════╝
ROLE ACCESS:
  Admin    — Full control: rooms, staff, reports, revenue dashboard
  Manager  — Operations: check-in/out, reservations, billing, food
  Customer — Self-service: view bookings, order food, bill view
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import random, datetime, os, json, hashlib, csv

# ══════════════════════════════════════════════════════════════
#  PERSISTENT DATA STORAGE
# ══════════════════════════════════════════════════════════════
DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hotel_data")
os.makedirs(DATA_DIR, exist_ok=True)

_F_GUESTS  = os.path.join(DATA_DIR, "guests.json")
_F_ROOMS   = os.path.join(DATA_DIR, "room_status.json")
_F_USERS   = os.path.join(DATA_DIR, "users.json")
_F_REPORTS = os.path.join(DATA_DIR, "reports.json")

def _read_json(path, default):
    try:
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
    except (json.JSONDecodeError, IOError):
        pass
    return default

def _write_json(path, data):
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        return True
    except IOError:
        return False

# ══════════════════════════════════════════════════════════════
#  USER MANAGEMENT
# ══════════════════════════════════════════════════════════════
def _hash_pw(pw):
    return hashlib.sha256(pw.encode()).hexdigest()

def _init_users():
    if not os.path.exists(_F_USERS):
        _write_json(_F_USERS, {
            "admin":   {"hash": _hash_pw("123098"),      "role": "admin"},
            "manager": {"hash": _hash_pw("stayenza098"), "role": "manager"},
        })

def load_users():
    _init_users()
    return _read_json(_F_USERS, {})

def verify_staff_login(username, password):
    users = load_users()
    rec   = users.get(username)
    if rec and rec["hash"] == _hash_pw(password):
        return rec["role"]
    return None

def save_user(username, password, role):
    users = load_users()
    users[username] = {"hash": _hash_pw(password), "role": role, "plain": password}
    _write_json(_F_USERS, users)

def delete_user(username):
    users = load_users()
    if username in ("admin", "manager"):
        return False
    users.pop(username, None)
    _write_json(_F_USERS, users)
    return True

# ══════════════════════════════════════════════════════════════
#  ROOM PERSISTENCE
# ══════════════════════════════════════════════════════════════
def save_room_status(room_catalog):
    _write_json(_F_ROOMS, room_catalog)

def load_room_status():
    data = _read_json(_F_ROOMS, None)
    if data is None:
        return None
    return {int(k): v for k, v in data.items()}

# ══════════════════════════════════════════════════════════════
#  GUEST PERSISTENCE
# ══════════════════════════════════════════════════════════════
def save_guests(guests_list):
    _write_json(_F_GUESTS, guests_list)

def load_guests():
    return _read_json(_F_GUESTS, [])

def get_customer_history(phone):
    return [g for g in guests if g.get("phone") == phone]

# ══════════════════════════════════════════════════════════════
#  REPORTS
# ══════════════════════════════════════════════════════════════
def _report_key(kind="daily"):
    if kind == "daily":
        return datetime.date.today().isoformat()
    return datetime.date.today().strftime("%Y-%m")

def append_report_event(guests_list):
    reports = _read_json(_F_REPORTS, {"daily": {}, "monthly": {}})
    def _summarise(entries):
        paid   = [g for g in entries if g.get("paid")]
        active = [g for g in entries if not g.get("paid")]
        return {
            "total_bookings": len(entries),
            "checked_out":    len(paid),
            "active_stays":   len(active),
            "revenue":        sum(g.get("total", 0) for g in paid),
            "food_revenue":   sum(g.get("rest_bill", 0) for g in entries),
            "grand_total":    sum(g.get("total", 0) for g in paid) + sum(g.get("rest_bill", 0) for g in entries),
            "timestamp":      datetime.datetime.now().isoformat(),
        }
    reports["daily"][_report_key("daily")]     = _summarise(guests_list)
    reports["monthly"][_report_key("monthly")] = _summarise(guests_list)
    _write_json(_F_REPORTS, reports)

def generate_text_report(kind="daily"):
    reports = _read_json(_F_REPORTS, {"daily": {}, "monthly": {}})
    data    = reports.get(kind, {})
    if not data:
        return f"No {kind} report data available yet."
    sep   = "=" * 55
    lines = [sep, f"  HOTEL STAYENZA — {kind.upper()} REPORT",
             f"  Generated: {datetime.datetime.now().strftime('%d %b %Y  %I:%M %p')}", sep]
    for period, snap in sorted(data.items(), reverse=True)[:12]:
        lines += [f"\n  Period     : {period}",
                  f"  Bookings   : {snap['total_bookings']}",
                  f"  Checked-Out: {snap['checked_out']}",
                  f"  Active     : {snap['active_stays']}",
                  f"  Room Rev.  : ₹{snap['revenue']:,}",
                  f"  Food Rev.  : ₹{snap['food_revenue']:,}",
                  f"  TOTAL REV. : ₹{snap['grand_total']:,}",
                  "  " + "-"*48]
    lines.append(sep)
    return "\n".join(lines)

# ══════════════════════════════════════════════════════════════
#  COLOUR PALETTE
# ══════════════════════════════════════════════════════════════
BG, PANEL, CARD         = "#0F0E0A", "#1C1A12", "#26231A"
GOLD, GOLD_LT, GOLD_DK  = "#C9A84C", "#F0D080", "#6B510D"
CREAM, MUTED, WHITE     = "#FAF7F0", "#8A7A5A", "#FFFFFF"
GREEN, GREEN_BG         = "#5DBD7A", "#0E2B18"
RED,   RED_BG           = "#E07070", "#2B0E0E"
BLUE,  BLUE_BG          = "#5B9BD5", "#0E1E2B"
TEAL, PURPLE            = "#4DBDBD", "#9B7ED4"
ORANGE                  = "#E8973A"

# ══════════════════════════════════════════════════════════════
#  HOTEL DATA CONSTANTS
# ══════════════════════════════════════════════════════════════
ROOM_TYPES = {
    "Standard Non-AC": {"price": 3500, "icon": "🌀", "beds": "Double Bed", "ac": False},
    "Standard AC":     {"price": 4000, "icon": "❄️",  "beds": "Double Bed", "ac": True},
    "Deluxe Non-AC":   {"price": 4500, "icon": "🛏️",  "beds": "3 Beds",     "ac": False},
    "Deluxe AC":       {"price": 5000, "icon": "🌟",  "beds": "3 Beds",     "ac": True},
}
RTYPE_PREFIX = {"Standard Non-AC": 1, "Standard AC": 2, "Deluxe Non-AC": 3, "Deluxe AC": 4}
ROOM_CATALOG = {
    pf * 100 + n: {"type": rt, "occupied": False, "guest": None}
    for rt, pf in RTYPE_PREFIX.items() for n in range(1, 11)
}
MENU = [
    ("🥞","Masala Dosa",130), ("🫓","Butter Naan",20),  ("🧆","Paneer Tikka",180),
    ("🍕","Veg Pizza",220),   ("💧","Water Bottle",30), ("🍜","Veg Noodles",120),
    ("🫖","Masala Chai",30),  ("☕","Coffee",60),        ("🥤","Fresh Juice",80),
    ("🍦","Ice Cream",90),
]
PAY_METHODS = {"card": "Credit / Debit Card", "upi": "UPI", "cash": "Cash"}

# ══════════════════════════════════════════════════════════════
#  LIVE DATA STORE
# ══════════════════════════════════════════════════════════════
guests, cust_ids = [], set()

def _bootstrap():
    global guests, cust_ids, ROOM_CATALOG
    saved_guests = load_guests()
    guests.extend(saved_guests)
    cust_ids.update(g["custid"] for g in saved_guests)
    saved_rooms = load_room_status()
    if saved_rooms:
        ROOM_CATALOG.update(saved_rooms)

_bootstrap()

# ══════════════════════════════════════════════════════════════
#  HELPER FUNCTIONS
# ══════════════════════════════════════════════════════════════
def fmt_date(d):
    try:    return datetime.datetime.strptime(d, "%Y-%m-%d").strftime("%d %b %Y")
    except: return d

def unique_cid():
    while True:
        v = random.randint(1000, 9999)
        if v not in cust_ids: return v

def assign_room(rtype):
    pf = RTYPE_PREFIX[rtype]
    return next((pf*100+n for n in range(1,11) if not ROOM_CATALOG[pf*100+n]["occupied"]), None)

def available_count(rtype):
    pf = RTYPE_PREFIX[rtype]
    return sum(1 for n in range(1,11) if not ROOM_CATALOG[pf*100+n]["occupied"])

# ══════════════════════════════════════════════════════════════
#  SHARED WIDGET HELPERS
# ══════════════════════════════════════════════════════════════
def gold_btn(parent, text, cmd, width=18, bg=GOLD, fg=BG, pady=7):
    btn = tk.Button(parent, text=text, command=cmd, width=width, bg=bg, fg=fg,
                    font=("Segoe UI", 9, "bold"), relief="flat", cursor="hand2",
                    activebackground=GOLD_LT, activeforeground=BG, pady=pady, padx=12)
    btn.bind("<Enter>", lambda e, b=btn, ob=bg: b.config(bg=GOLD_LT if ob==GOLD else "#3A3020"))
    btn.bind("<Leave>", lambda e, b=btn, ob=bg: b.config(bg=ob))
    return btn

def styled_entry(parent, var, width=22, show=""):
    return tk.Entry(parent, textvariable=var, width=width, bg=PANEL, fg=CREAM,
                    insertbackground=GOLD, relief="flat", font=("Segoe UI", 10),
                    highlightthickness=1, highlightbackground=GOLD_DK,
                    highlightcolor=GOLD, show=show)

def popup(parent, msg, kind="info"):
    cfg = {"info":(BLUE_BG,BLUE,"ℹ️"), "success":(GREEN_BG,GREEN,"✅"),
           "error":(RED_BG,RED,"❌"), "warning":("#2B2210",GOLD,"⚠️")}
    bg_c, fg_c, icon = cfg.get(kind, cfg["info"])
    win = tk.Toplevel(parent)
    win.title(""); win.configure(bg=bg_c); win.resizable(False,False); win.grab_set()
    tk.Label(win, text=f"{icon}  {msg}", bg=bg_c, fg=fg_c,
             font=("Segoe UI", 10), wraplength=360, padx=28, pady=22).pack()
    gold_btn(win, "  OK  ", win.destroy, width=8).pack(pady=(0,16))
    win.update_idletasks()
    x = parent.winfo_rootx() + (parent.winfo_width()  - win.winfo_width())  // 2
    y = parent.winfo_rooty() + (parent.winfo_height() - win.winfo_height()) // 2
    win.geometry(f"+{x}+{y}")

def card_frame(parent, title="", pady=10, padx=14):
    outer = tk.Frame(parent, bg=CARD, bd=0, highlightthickness=1, highlightbackground=GOLD_DK)
    outer.pack(fill="x", padx=16, pady=(8, 0))
    if title:
        tk.Label(outer, text=title.upper(), bg=CARD, fg=GOLD,
                 font=("Segoe UI", 8, "bold"), anchor="w", padx=padx, pady=6).pack(fill="x")
        tk.Frame(outer, bg=GOLD_DK, height=1).pack(fill="x", padx=padx)
    inner = tk.Frame(outer, bg=CARD, padx=padx, pady=pady)
    inner.pack(fill="x")
    return inner

def section_title(parent, text, subtitle=""):
    tk.Label(parent, text=text, bg=BG, fg=GOLD_LT,
             font=("Georgia", 16, "bold"), pady=10).pack(anchor="w", padx=20)
    if subtitle:
        tk.Label(parent, text=subtitle, bg=BG, fg=MUTED,
                 font=("Segoe UI", 9)).pack(anchor="w", padx=20)

def lbl_entry(parent, label, row, col=0, width=24, show=None):
    tk.Label(parent, text=label, bg=CARD, fg=MUTED,
             font=("Segoe UI", 8, "bold")).grid(row=row, column=col*2, sticky="w", padx=(0,8), pady=4)
    var = tk.StringVar()
    tk.Entry(parent, textvariable=var, width=width, bg=PANEL, fg=CREAM,
             insertbackground=GOLD, relief="flat", font=("Segoe UI", 10),
             highlightthickness=1, highlightbackground=GOLD_DK,
             highlightcolor=GOLD, show=show or "").grid(row=row, column=col*2+1, sticky="ew", pady=4)
    return var

def detail_rows(frame, rows, lbl_w=16):
    for i, (lbl, val) in enumerate(rows):
        tk.Label(frame, text=lbl, bg=CARD, fg=MUTED,
                 font=("Segoe UI", 9), width=lbl_w, anchor="w").grid(row=i, column=0, sticky="w", pady=2)
        tk.Label(frame, text=str(val), bg=CARD, fg=CREAM,
                 font=("Segoe UI", 9)).grid(row=i, column=1, sticky="w", pady=2)
    return len(rows)

def phone_lookup_bar(parent, var, cmd, card_title):
    lf = card_frame(parent, card_title); lf.columnconfigure(1, weight=1)
    tk.Label(lf, text="Phone No.", bg=CARD, fg=MUTED,
             font=("Segoe UI", 8, "bold")).grid(row=0, column=0, sticky="w", padx=(0,8))
    styled_entry(lf, var).grid(row=0, column=1, sticky="w")
    gold_btn(lf, "Search", cmd, 10).grid(row=0, column=2, padx=(12,0))

def make_scrollable(parent):
    """Returns (outer_frame, scrollable_inner_frame) with mousewheel support."""
    sc = tk.Frame(parent, bg=BG); sc.pack(fill="both", expand=True)
    canvas = tk.Canvas(sc, bg=BG, highlightthickness=0)
    vsb = ttk.Scrollbar(sc, orient="vertical", command=canvas.yview)
    canvas.configure(yscrollcommand=vsb.set)
    vsb.pack(side="right", fill="y"); canvas.pack(side="left", fill="both", expand=True)
    inner = tk.Frame(canvas, bg=BG)
    cwin  = canvas.create_window((0,0), window=inner, anchor="nw")
    inner.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
    canvas.bind("<Configure>", lambda e: canvas.itemconfig(cwin, width=e.width))
    canvas.bind_all("<MouseWheel>", lambda e: canvas.yview_scroll(int(-1*(e.delta/120)), "units"))
    return sc, inner

# ══════════════════════════════════════════════════════════════
#  BASE WINDOW — shared scaffold for all three role windows
# ══════════════════════════════════════════════════════════════
class BaseRoleWindow(tk.Tk):
    """
    Shared scaffold: sidebar + header + scrollable content area.
    Subclasses define _NAV_ITEMS, _ROLE_LABEL, _ROLE_COLOR, _ROLE_ICON
    and implement build_<page_key>() methods.
    """
    _NAV_ITEMS  = []        # [(icon, label, key), ...]
    _ROLE_LABEL = ""
    _ROLE_COLOR = GOLD_LT
    _ROLE_ICON  = "✦"

    def __init__(self, current_user="", **kwargs):
        super().__init__()
        self.current_user = current_user
        self._current_page = None
        self._extra_init(**kwargs)
        self.title(f"✦ Hotel Stayenza — {self._ROLE_LABEL}")
        self.configure(bg=BG)
        self.geometry("1150x720"); self.minsize(980, 640)
        self.after(0, lambda: self.state("zoomed"))
        self._pages = {}
        self._build_ui()
        first_key = self._NAV_ITEMS[0][2] if self._NAV_ITEMS else None
        if first_key:
            self.show_page(first_key)

    def _extra_init(self, **kwargs):
        """Subclasses override to capture extra constructor params."""
        pass

    # ── SCAFFOLD ─────────────────────────────────────────────
    def _build_ui(self):
        self._build_sidebar()
        self._build_content_area()

    def _build_sidebar(self):
        sb = tk.Frame(self, bg=PANEL, width=210)
        sb.pack(side="left", fill="y"); sb.pack_propagate(False)
        # Gold top bar
        tk.Frame(sb, bg=GOLD, height=4).pack(fill="x")
        # Logo
        tk.Label(sb, text="✦", bg=PANEL, fg=GOLD_LT, font=("Georgia", 26)).pack(pady=(16,2))
        tk.Label(sb, text="HOTEL  STAYENZA", bg=PANEL, fg=GOLD_LT,
                 font=("Segoe UI", 8, "bold")).pack()
        tk.Label(sb, text="Management System", bg=PANEL, fg=MUTED, font=("Segoe UI", 7)).pack(pady=(0,6))
        # Role badge
        badge_bg = {"Admin": PURPLE+"33", "Manager": TEAL+"33", "Customer": GOLD_DK}.get(self._ROLE_LABEL, GOLD_DK)
        badge_fg = {"Admin": PURPLE, "Manager": TEAL, "Customer": GOLD_LT}.get(self._ROLE_LABEL, GOLD_LT)
        bf = tk.Frame(sb, bg=PANEL, padx=12, pady=4); bf.pack(fill="x")
        tk.Label(bf, text=f"{self._ROLE_ICON}  {self._ROLE_LABEL}", bg=PANEL, fg=badge_fg,
                 font=("Segoe UI", 8, "bold")).pack(side="left")
        uname = (self.current_user[:13]+"…") if len(self.current_user)>14 else self.current_user
        tk.Label(bf, text=f"  {uname}", bg=PANEL, fg=CREAM, font=("Segoe UI", 8)).pack(side="left")
        tk.Frame(sb, bg=GOLD_DK, height=1).pack(fill="x", padx=14, pady=(4,6))
        # Nav buttons
        self._nav_btns = {}
        for icon, lbl, key in self._NAV_ITEMS:
            btn = tk.Button(sb, text=f"  {icon}  {lbl}", command=lambda k=key: self.show_page(k),
                            bg=PANEL, fg=CREAM, activebackground=CARD, activeforeground=GOLD_LT,
                            font=("Segoe UI", 10), relief="flat", anchor="w",
                            padx=10, pady=9, cursor="hand2", bd=0)
            btn.pack(fill="x", padx=6, pady=1)
            btn.bind("<Enter>", lambda e, b=btn: b.config(bg=CARD) if b.cget("bg")==PANEL else None)
            btn.bind("<Leave>", lambda e, b=btn:
                     b.config(bg=PANEL) if b.cget("bg")==CARD and self._nav_btns.get(self._current_page)!=b else None)
            self._nav_btns[key] = btn
        # Sidebar stats (live counters)
        tk.Frame(sb, bg=GOLD_DK, height=1).pack(fill="x", padx=14, pady=8)
        self._sidebar_stats_frame = tk.Frame(sb, bg=PANEL)
        self._sidebar_stats_frame.pack(fill="x", padx=8)
        self._build_sidebar_stats()
        # Extra sidebar content (subclass override)
        self._build_sidebar_extra(sb)
        # Logout
        tk.Frame(sb, bg=GOLD_DK, height=1).pack(fill="x", padx=14, pady=(10,6))
        tk.Button(sb, text="  🔒  Logout", command=self._logout,
                  bg=RED_BG, fg=RED, relief="flat", font=("Segoe UI", 10),
                  anchor="w", padx=10, pady=9, cursor="hand2").pack(fill="x", padx=6, pady=(0,10))
        tk.Frame(sb, bg=GOLD, height=4).pack(side="bottom", fill="x")

    def _build_sidebar_stats(self):
        self._stat_vars = {}
        for key, lbl, clr in self._get_sidebar_stat_defs():
            f = tk.Frame(self._sidebar_stats_frame, bg=CARD); f.pack(fill="x", padx=2, pady=2)
            var = tk.StringVar(value="—"); self._stat_vars[key] = var
            tk.Label(f, textvariable=var, bg=CARD, fg=clr, font=("Georgia",13,"bold")).pack(side="left",padx=8,pady=5)
            tk.Label(f, text=lbl, bg=CARD, fg=MUTED, font=("Segoe UI",7)).pack(side="left")

    def _get_sidebar_stat_defs(self):
        return [
            ("guests",  "Total Guests",   GOLD_LT),
            ("active",  "Active Stays",   GREEN),
            ("revenue", "Revenue",        TEAL),
        ]

    def _refresh_sidebar_stats(self):
        active  = sum(1 for g in guests if not g["paid"])
        revenue = sum(g.get("total",0) for g in guests if g["paid"])
        if "guests"  in self._stat_vars: self._stat_vars["guests"].set(str(len(guests)))
        if "active"  in self._stat_vars: self._stat_vars["active"].set(str(active))
        if "revenue" in self._stat_vars: self._stat_vars["revenue"].set(f"₹{revenue:,}")
        if "avail"   in self._stat_vars:
            self._stat_vars["avail"].set(str(sum(1 for r in ROOM_CATALOG.values() if not r["occupied"])))

    def _build_sidebar_extra(self, sb):
        """Subclasses override to add role-specific sidebar elements."""
        pass

    def _build_content_area(self):
        self.content_area = tk.Frame(self, bg=BG)
        self.content_area.pack(side="left", fill="both", expand=True)
        # Header strip
        hdr = tk.Frame(self.content_area, bg=PANEL, height=52)
        hdr.pack(fill="x"); hdr.pack_propagate(False)
        tk.Label(hdr, text=f"{self._ROLE_ICON}  Hotel Stayenza", bg=PANEL, fg=GOLD_LT,
                 font=("Georgia", 13, "bold"), padx=20).pack(side="left", fill="y")
        tk.Label(hdr, text=f"{self._ROLE_LABEL} Portal  ·  Luxury · Comfort · Excellence",
                 bg=PANEL, fg=MUTED, font=("Segoe UI", 8)).pack(side="left", fill="y")
        self._page_title_lbl = tk.Label(hdr, text="", bg=PANEL, fg=GOLD,
                                        font=("Segoe UI", 9, "bold"), padx=20)
        self._page_title_lbl.pack(side="right", fill="y")
        tk.Frame(self.content_area, bg=GOLD_DK, height=1).pack(fill="x")
        # Scrollable page area
        self._page_host = tk.Frame(self.content_area, bg=BG)
        self._page_host.pack(fill="both", expand=True)
        # Build all pages
        for _, _, key in self._NAV_ITEMS:
            frame = tk.Frame(self._page_host, bg=BG)
            self._pages[key] = frame
            builder = getattr(self, f"build_{key}", None)
            if builder:
                # Each page gets its own scrollable canvas
                _, inner = make_scrollable(frame)
                self._pages[key+"_inner"] = inner
                builder(inner)

    def show_page(self, key):
        self._current_page = key
        for f in self._pages.values():
            if isinstance(f, tk.Frame): f.pack_forget()
        self._pages[key].pack(fill="both", expand=True)
        titles = {key: f"{icon}  {lbl}" for icon, lbl, key in self._NAV_ITEMS}
        self._page_title_lbl.configure(text=titles.get(key, ""))
        for k, b in self._nav_btns.items():
            b.configure(bg=CARD if k==key else PANEL,
                        fg=GOLD_LT if k==key else CREAM)
        # Call refresh hook if defined
        refresh = getattr(self, f"refresh_{key}", None)
        if refresh: refresh()
        self._refresh_sidebar_stats()

    def _logout(self):
        if messagebox.askyesno("Logout", "Are you sure you want to logout?", parent=self):
            self.destroy(); LoginWindow().mainloop()

    # ── SHARED BOOKING LOGIC (used by Admin & Manager) ────────
    def _submit_booking(self, name, phone, addr, email, persons, ci, co, rtype):
        """Core booking logic. Returns (success, message, guest_dict)."""
        if not all([name, phone, addr, email, persons]):
            return False, "All fields are required!", None
        if not phone.isdigit() or len(phone) != 10:
            return False, "Phone number must be exactly 10 digits!", None
        if not persons.isdigit():
            return False, "No. of Persons must be a number!", None
        if int(persons) < 1 or int(persons) > 5:
            return False, "No. of Persons must be 1–5 (max 5 per room).", None
        try:
            d1 = datetime.datetime.strptime(ci, "%Y-%m-%d")
            d2 = datetime.datetime.strptime(co, "%Y-%m-%d")
        except ValueError:
            return False, "Date format must be YYYY-MM-DD", None
        today = datetime.date.today()
        if d1.date() < today:
            return False, f"Check-in date cannot be in the past!\nToday is {today.strftime('%d %b %Y')}.", None
        if d2 <= d1:
            return False, "Check-Out must be after Check-In!", None
        rno = assign_room(rtype)
        if rno is None:
            return False, f"No available rooms for {rtype}!", None
        days, price, custid = (d2-d1).days, ROOM_TYPES[rtype]["price"], unique_cid()
        cust_ids.add(custid)
        ROOM_CATALOG[rno]["occupied"] = True; ROOM_CATALOG[rno]["guest"] = custid
        g = {"name":name,"phone":phone,"addr":addr,"email":email,"persons":persons,
             "checkin":ci,"checkout":co,"room":rtype,"price":price,"days":days,
             "roomno":rno,"custid":custid,"rest_bill":0,"rest_orders":[],"paid":False,"total":0}
        guests.append(g)
        save_guests(guests); save_room_status(ROOM_CATALOG); append_report_event(guests)
        return True, "Booking confirmed!", g

    def _show_booking_confirm_popup(self, g):
        days = g["days"]; price = g["price"]
        win = tk.Toplevel(self); win.title("Booking Confirmed!")
        win.configure(bg=GREEN_BG); win.geometry("440x400"); win.grab_set(); win.resizable(False,False)
        tk.Label(win, text="🎉", bg=GREEN_BG, font=("Segoe UI",44)).pack(pady=(20,4))
        tk.Label(win, text="Booking Confirmed!", bg=GREEN_BG, fg=GREEN,
                 font=("Georgia",16,"bold")).pack()
        tk.Label(win, text=f"Welcome, {g['name']}!", bg=GREEN_BG, fg=MUTED,
                 font=("Segoe UI",10)).pack(pady=(2,14))
        inf = tk.Frame(win, bg=CARD, padx=20, pady=14); inf.pack(fill="x", padx=24)
        for lbl, val in [("Room No.",g["roomno"]),("Customer ID",g["custid"]),
                          ("Room Type",g["room"]),("Persons",g["persons"]),
                          ("Email",g["email"]),("Duration",f"{days} night(s)"),
                          ("Rate/Night",f"₹{price:,}"),("Total",f"₹{price*days:,}")]:
            row = tk.Frame(inf, bg=CARD); row.pack(fill="x", pady=3)
            tk.Label(row, text=lbl, bg=CARD, fg=MUTED, font=("Segoe UI",9),
                     width=14, anchor="w").pack(side="left")
            tk.Label(row, text=str(val), bg=CARD, fg=GOLD_LT,
                     font=("Segoe UI",9,"bold")).pack(side="left")
        tk.Label(win, text="⚠  Save your Customer ID for Food & Payment!",
                 bg=GREEN_BG, fg=GOLD, font=("Segoe UI",8), wraplength=340).pack(pady=10)
        gold_btn(win, "Done", win.destroy, 12).pack(pady=(0,16))

    # ── SHARED PRINT RECEIPT ──────────────────────────────────
    def _print_receipt(self, g):
        rc = g["price"]*g["days"]; total = rc+g["rest_bill"]
        now_str = datetime.datetime.now().strftime("%d %b %Y  %I:%M %p")
        win = tk.Toplevel(self); win.title("Payment Receipt")
        win.configure(bg=WHITE); win.geometry("460x640"); win.resizable(False,False)
        tk.Frame(win, bg=GOLD, height=6).pack(fill="x")
        hdr = tk.Frame(win, bg=WHITE, pady=10); hdr.pack(fill="x")
        tk.Label(hdr, text="✦  Hotel Stayenza", bg=WHITE, fg=GOLD_DK, font=("Georgia",16,"bold")).pack()
        tk.Label(hdr, text="PAYMENT RECEIPT", bg=WHITE, fg="#333", font=("Segoe UI",10,"bold")).pack()
        tk.Label(hdr, text=f"Printed: {now_str}", bg=WHITE, fg="#777", font=("Segoe UI",8)).pack()
        tk.Frame(win, bg=GOLD_DK, height=1).pack(fill="x", padx=20, pady=4)
        body = tk.Frame(win, bg=WHITE, padx=30, pady=6); body.pack(fill="x")
        def rrow(lbl, val, bold=False, clr="#222"):
            r = tk.Frame(body, bg=WHITE); r.pack(fill="x", pady=2)
            tk.Label(r, text=lbl, bg=WHITE, fg="#555", font=("Segoe UI",9),
                     width=18, anchor="w").pack(side="left")
            tk.Label(r, text=str(val), bg=WHITE, fg=clr,
                     font=("Segoe UI",9,"bold" if bold else "normal")).pack(side="left")
        for lbl, val in [("Receipt No.",f"STZ-{g['custid']}"),("Guest Name",g["name"]),
                          ("Phone",g["phone"]),("Email",g.get("email","—")),("Address",g["addr"]),
                          ("No. of Persons",g["persons"])]:
            rrow(lbl, val)
        tk.Frame(body, bg="#ddd", height=1).pack(fill="x", pady=4)
        for lbl, val in [("Room Type",g["room"]),("Room No.",g["roomno"]),
                          ("Check-In",fmt_date(g["checkin"])),("Check-Out",fmt_date(g["checkout"])),
                          ("Duration",f"{g['days']} night(s)"),("Rate/Night",f"₹{g['price']:,}")]:
            rrow(lbl, val)
        tk.Frame(body, bg="#ddd", height=1).pack(fill="x", pady=4)
        rrow("Room Charges", f"₹{rc:,}"); rrow("Food Charges", f"₹{g['rest_bill']:,}")
        if g.get("rest_orders"):
            for fname, qty, fprice in g["rest_orders"]:
                tk.Label(body, text=f"   • {fname} × {qty}  =  ₹{qty*fprice:,}",
                         bg=WHITE, fg="#666", font=("Segoe UI",8), anchor="w").pack(fill="x")
        tk.Frame(body, bg=GOLD_DK, height=2).pack(fill="x", pady=6)
        rrow("TOTAL PAID", f"₹{total:,}", bold=True, clr=GOLD_DK)
        rrow("Payment Method", PAY_METHODS.get(g.get("pay_method",""),"—"))
        rrow("Status", "✅  PAID", bold=True, clr="#2a7a2a")
        tk.Frame(body, bg=GOLD_DK, height=2).pack(fill="x", pady=6)
        tk.Label(win, text="Thank you for choosing Hotel Stayenza!",
                 bg=WHITE, fg=GOLD_DK, font=("Georgia",10,"italic")).pack(pady=4)
        tk.Frame(win, bg=GOLD, height=6).pack(side="bottom", fill="x")
        br = tk.Frame(win, bg=WHITE); br.pack(pady=(0,10))
        gold_btn(br, "Close", win.destroy, 10, bg=CARD, fg=GOLD).pack(side="left", padx=6)


# ══════════════════════════════════════════════════════════════
#  ADMIN WINDOW
# ══════════════════════════════════════════════════════════════
class AdminWindow(BaseRoleWindow):
    """
    Admin Dashboard
    ├── Dashboard (overview + stats)
    ├── Manage Rooms
    ├── Manage Staff (add/remove staff)
    ├── All Bookings (treeview)
    ├── Revenue Dashboard
    └── Reports (daily/monthly)
    """
    _NAV_ITEMS = [
        ("🏠", "Dashboard",    "dashboard"),
        ("🛏️", "Manage Rooms", "rooms"),
        ("👥", "Manage Staff", "staff"),
        ("📅", "All Bookings", "bookings"),
        ("💰", "Revenue",      "revenue"),
        ("📊", "Reports",      "reports"),
    ]
    _ROLE_LABEL = "Admin"
    _ROLE_COLOR = PURPLE
    _ROLE_ICON  = "🔑"

    def _extra_init(self, **kwargs):
        pass

    def _get_sidebar_stat_defs(self):
        return [
            ("guests",  "Total Guests",  GOLD_LT),
            ("active",  "Active Stays",  GREEN),
            ("revenue", "Revenue",       TEAL),
            ("avail",   "Rooms Free",    BLUE),
        ]

    # ── DASHBOARD ─────────────────────────────────────────────
    def build_dashboard(self, p):
        section_title(p, "Admin Dashboard", "Full system control & revenue overview")
        # Stat cards
        sf = tk.Frame(p, bg=BG); sf.pack(fill="x", padx=16, pady=14)
        self._dash_vars = {}
        for i, (key, lbl, icon, clr, def_) in enumerate([
            ("guests","Total Guests","👥",GOLD_LT,"0"),
            ("active","Active Stays","🛏️",GREEN,"0"),
            ("revenue","Revenue","₹",TEAL,"₹0"),
            ("rooms","Total Rooms","🏨",PURPLE,"40"),
            ("avail","Rooms Free","✅",GREEN,"40"),
        ]):
            c = tk.Frame(sf, bg=CARD, highlightthickness=1, highlightbackground=GOLD_DK, padx=14, pady=14)
            c.grid(row=0, column=i, sticky="nsew", padx=5); sf.columnconfigure(i, weight=1)
            tk.Label(c, text=icon, bg=CARD, fg=clr, font=("Segoe UI",20)).pack()
            var = tk.StringVar(value=def_); self._dash_vars[key] = var
            tk.Label(c, textvariable=var, bg=CARD, fg=clr, font=("Georgia",18,"bold")).pack()
            tk.Label(c, text=lbl, bg=CARD, fg=MUTED, font=("Segoe UI",8,"bold")).pack()

        # Quick actions
        qf = card_frame(p, "Quick Actions")
        for i, (txt, key) in enumerate([
            ("🛏️  Manage Rooms","rooms"), ("👥  Manage Staff","staff"),
            ("📅  All Bookings","bookings"), ("💰  Revenue","revenue"),
            ("📊  Reports","reports"),
        ]):
            b = gold_btn(qf, txt, lambda k=key: self.show_page(k), 20)
            b.grid(row=i//3, column=i%3, padx=6, pady=6); qf.columnconfigure(i%3, weight=1)

        # Role access summary
        rf = card_frame(p, "Role Access Summary")
        hrow = tk.Frame(rf, bg=GOLD_DK); hrow.pack(fill="x", pady=(0,2))
        for hdr, w in zip(["Role","Interface Focus","Key Features"],[12,22,32]):
            tk.Label(hrow, text=hdr, bg=GOLD_DK, fg=GOLD_LT, font=("Segoe UI",9,"bold"),
                     width=w, anchor="w", padx=8, pady=6).pack(side="left")
        for idx, (role, focus, features, clr) in enumerate([
            ("🔑  Admin",    "Control & Reports", "Rooms, Staff, Revenue, Reports", PURPLE),
            ("🏨  Manager",  "Operations",        "Check-In/Out, Billing, Food",    TEAL),
            ("👤  Customer", "Booking Services",  "View Rooms, Bill, Food Orders",  GOLD_LT),
        ]):
            row_bg = PANEL if idx%2==0 else CARD
            drow = tk.Frame(rf, bg=row_bg); drow.pack(fill="x", pady=1)
            tk.Label(drow, text=role, bg=row_bg, fg=clr, font=("Segoe UI",9,"bold"),
                     width=12, anchor="w", padx=8, pady=7).pack(side="left")
            tk.Label(drow, text=focus, bg=row_bg, fg=CREAM, font=("Segoe UI",9),
                     width=22, anchor="w", padx=8).pack(side="left")
            tk.Label(drow, text=features, bg=row_bg, fg=MUTED, font=("Segoe UI",8),
                     width=32, anchor="w", padx=8).pack(side="left")

    def refresh_dashboard(self):
        active  = sum(1 for g in guests if not g["paid"])
        revenue = sum(g.get("total",0) for g in guests if g["paid"])
        avail   = sum(1 for r in ROOM_CATALOG.values() if not r["occupied"])
        for k, v in [("guests",str(len(guests))),("active",str(active)),
                     ("revenue",f"₹{revenue:,}"),("avail",str(avail))]:
            if k in self._dash_vars: self._dash_vars[k].set(v)

    # ── MANAGE ROOMS ──────────────────────────────────────────
    def build_rooms(self, p):
        section_title(p, "Manage Rooms", "Room inventory, availability and status control")

        # Room type overview cards
        for rtype, rinfo in ROOM_TYPES.items():
            cf = card_frame(p, "")
            hf = tk.Frame(cf.master.winfo_children()[0] if cf.master.winfo_children() else cf, bg=CARD)
            # simpler: directly build inside card_frame
            tf = tk.Frame(cf, bg=CARD); tf.pack(fill="x")
            tf.columnconfigure(1, weight=1)
            tk.Label(tf, text=f"{rinfo['icon']}  {rtype}", bg=CARD, fg=GOLD_LT,
                     font=("Georgia",13,"bold")).grid(row=0, column=0, sticky="w", padx=(0,20))
            tk.Label(tf, text=f"₹{rinfo['price']:,} / night", bg=CARD, fg=GOLD,
                     font=("Segoe UI",11,"bold")).grid(row=0, column=1, sticky="w")
            amenities = [rinfo["beds"],"TV","Balcony","Washroom"] + (["AC ❄️"] if rinfo["ac"] else [])
            tk.Label(tf, text="  ·  ".join(amenities), bg=CARD, fg=MUTED,
                     font=("Segoe UI",8)).grid(row=1, column=0, columnspan=3, sticky="w", pady=(4,0))

        # Room grid (occupancy view)
        gf = card_frame(p, "Room Occupancy Map")
        self._admin_room_cells = {}
        grid_host = tk.Frame(gf, bg=CARD); grid_host.pack(fill="x")
        for col_i, (rtype, rinfo) in enumerate(ROOM_TYPES.items()):
            cf2 = tk.Frame(grid_host, bg=PANEL, highlightthickness=1, highlightbackground=GOLD_DK,
                           padx=8, pady=10)
            cf2.grid(row=0, column=col_i, sticky="nsew", padx=4, pady=4)
            grid_host.columnconfigure(col_i, weight=1)
            tk.Label(cf2, text=f"{rinfo['icon']}  {rtype}", bg=PANEL, fg=GOLD_LT,
                     font=("Segoe UI",9,"bold")).pack(pady=(0,6))
            pf = RTYPE_PREFIX[rtype]
            for n in range(1,11):
                rno = pf*100+n
                cell = tk.Label(cf2, text=f"🟢 {rno}", bg=GREEN_BG, fg=GREEN,
                                font=("Segoe UI",8,"bold"), width=10, pady=5, relief="flat")
                cell.pack(fill="x", padx=3, pady=2); self._admin_room_cells[rno] = cell

        gold_btn(p, "🔄  Refresh Room Status", self.refresh_rooms, 22).pack(anchor="w", padx=16, pady=10)

    def refresh_rooms(self):
        if not hasattr(self, "_admin_room_cells"): return
        for rno, cell in self._admin_room_cells.items():
            occ = ROOM_CATALOG[rno]["occupied"]
            if occ:
                g = next((x for x in guests if x["custid"]==ROOM_CATALOG[rno]["guest"]), None)
                cell.configure(bg=RED_BG, fg=RED,
                               text=f"🔴 {rno}\n{(g['name'][:7]+'…') if g else 'Guest'}")
            else:
                cell.configure(bg=GREEN_BG, fg=GREEN, text=f"🟢 {rno}")
        self.refresh_dashboard()

    # ── MANAGE STAFF ──────────────────────────────────────────
    def build_staff(self, p):
        section_title(p, "Manage Staff", "Add, update, or remove staff accounts")

        # Add new staff
        af = card_frame(p, "Add Staff Account"); af.columnconfigure((1,3), weight=1)
        self._sf_user  = lbl_entry(af, "Username *",   0, 0, 18)
        self._sf_pass  = lbl_entry(af, "Password *",   0, 1, 18, show="●")
        tk.Label(af, text="Role *", bg=CARD, fg=MUTED,
                 font=("Segoe UI",8,"bold")).grid(row=1, column=0, sticky="w", padx=(0,8), pady=4)
        self._sf_role = tk.StringVar(value="manager")
        rf2 = tk.Frame(af, bg=CARD); rf2.grid(row=1, column=1, sticky="w")
        for val, lbl2 in [("manager","🏨  Manager"),("admin","🔑  Admin")]:
            tk.Radiobutton(rf2, text=lbl2, variable=self._sf_role, value=val,
                           bg=CARD, fg=CREAM, selectcolor=GOLD_DK, activebackground=CARD,
                           activeforeground=GOLD_LT, font=("Segoe UI",9,"bold")).pack(side="left",padx=8)
        gold_btn(af, "➕  Add Staff", self._add_staff, 18).grid(row=2, column=0, columnspan=4,
                                                                  pady=8, sticky="w")

        # Existing staff
        lf = card_frame(p, "Current Staff Accounts")
        self._staff_tree_frame = lf
        self._refresh_staff_tree()

    def _add_staff(self):
        u = self._sf_user.get().strip(); pw = self._sf_pass.get()
        role = self._sf_role.get()
        if not u or not pw:
            return popup(self, "Username and password are required.", "error")
        if u in load_users():
            return popup(self, f"Username '{u}' already exists.", "error")
        save_user(u, pw, role)
        popup(self, f"✅  Staff account '{u}' created as {role.title()}.", "success")
        self._sf_user.set(""); self._sf_pass.set("")
        self._refresh_staff_tree()

    def _refresh_staff_tree(self):
        for w in self._staff_tree_frame.winfo_children(): w.destroy()
        users = load_users()
        hrow = tk.Frame(self._staff_tree_frame, bg=GOLD_DK); hrow.pack(fill="x", pady=(0,2))
        for hdr, w in zip(["Username","Role","Action"],[20,14,12]):
            tk.Label(hrow, text=hdr, bg=GOLD_DK, fg=GOLD_LT, font=("Segoe UI",9,"bold"),
                     width=w, anchor="w", padx=8, pady=5).pack(side="left")
        for idx, (uname, rec) in enumerate(users.items()):
            row_bg = PANEL if idx%2==0 else CARD
            row = tk.Frame(self._staff_tree_frame, bg=row_bg); row.pack(fill="x", pady=1)
            role_clr = PURPLE if rec["role"]=="admin" else TEAL
            role_icon = "🔑" if rec["role"]=="admin" else "🏨"
            tk.Label(row, text=uname, bg=row_bg, fg=CREAM, font=("Segoe UI",9),
                     width=20, anchor="w", padx=8, pady=7).pack(side="left")
            tk.Label(row, text=f"{role_icon}  {rec['role'].title()}", bg=row_bg, fg=role_clr,
                     font=("Segoe UI",9,"bold"), width=14, anchor="w", padx=8).pack(side="left")
            if uname not in ("admin","manager"):
                tk.Button(row, text="✕ Remove", command=lambda u=uname: self._remove_staff(u),
                          bg=RED_BG, fg=RED, relief="flat", font=("Segoe UI",8),
                          cursor="hand2", padx=8, pady=4).pack(side="left", padx=8)
            else:
                tk.Label(row, text="Protected", bg=row_bg, fg=MUTED,
                         font=("Segoe UI",8,"italic")).pack(side="left", padx=16)

    def _remove_staff(self, uname):
        if messagebox.askyesno("Remove Staff", f"Remove '{uname}'?", parent=self):
            delete_user(uname)
            popup(self, f"✅  '{uname}' removed.", "success")
            self._refresh_staff_tree()

    # ── ALL BOOKINGS ──────────────────────────────────────────
    def build_bookings(self, p):
        section_title(p, "All Bookings", "Complete guest booking records")
        style = ttk.Style(); style.theme_use("clam")
        style.configure("Admin.Treeview", background=CARD, foreground=CREAM,
                         fieldbackground=CARD, rowheight=30, font=("Segoe UI",9))
        style.configure("Admin.Treeview.Heading", background=PANEL, foreground=GOLD_LT,
                         font=("Segoe UI",9,"bold"), relief="flat")
        style.map("Admin.Treeview", background=[("selected",GOLD_DK)], foreground=[("selected",CREAM)])
        cols = ("CustID","Name","Phone","Room","Room No.","Persons","Check-In","Check-Out","Total","Status")
        tf = tk.Frame(p, bg=BG); tf.pack(fill="both", expand=True, padx=16, pady=8)
        self._bookings_tree = ttk.Treeview(tf, columns=cols, show="headings",
                                            style="Admin.Treeview", height=14)
        for col, w in zip(cols,[70,120,100,120,75,60,90,90,90,110]):
            self._bookings_tree.heading(col, text=col)
            self._bookings_tree.column(col, width=w, minwidth=50, anchor="center")
        self._bookings_tree.tag_configure("active", foreground=BLUE)
        self._bookings_tree.tag_configure("paid",   foreground=GREEN)
        xsb = ttk.Scrollbar(tf, orient="horizontal", command=self._bookings_tree.xview)
        self._bookings_tree.configure(xscrollcommand=xsb.set)
        self._bookings_tree.pack(fill="both", expand=True); xsb.pack(fill="x")
        exp = tk.Frame(p, bg=BG); exp.pack(anchor="w", padx=16, pady=6)
        gold_btn(exp, "🔄  Refresh",      self.refresh_bookings, 14).pack(side="left", padx=(0,8))
        gold_btn(exp, "⬇  Export JSON",   self._export_json,     16, bg=CARD,   fg=GOLD).pack(side="left", padx=(0,8))
        gold_btn(exp, "📋  Export CSV",    self._export_csv,      16, bg=CARD,   fg=GOLD).pack(side="left", padx=(0,8))
        gold_btn(exp, "⬆  Import JSON",   self._import_json,     16, bg=BLUE_BG, fg=BLUE).pack(side="left", padx=(0,8))
        gold_btn(exp, "📂  Import CSV",    self._import_csv,      16, bg=BLUE_BG, fg=BLUE).pack(side="left")

    def refresh_bookings(self):
        if not hasattr(self,"_bookings_tree"): return
        for row in self._bookings_tree.get_children(): self._bookings_tree.delete(row)
        if not guests:
            self._bookings_tree.insert("","end",values=("No records",*[""]*(len(self._bookings_tree["columns"])-1)),tags=("active",))
            return
        for g in guests:
            rc = g["price"]*g["days"]; total = rc+g["rest_bill"]
            self._bookings_tree.insert("","end", values=(
                g["custid"],g["name"],g["phone"],g["room"],g["roomno"],g["persons"],
                fmt_date(g["checkin"]),fmt_date(g["checkout"]),f"₹{total:,}",
                "✅ Checked Out" if g["paid"] else "🔵 Active",
            ), tags=("paid" if g["paid"] else "active",))

    def _export_json(self):
        if not guests: return popup(self,"No records to export.","warning")
        data = {"hotel":"Hotel Stayenza","exported_at":datetime.datetime.now().isoformat(),"records":guests}
        content = json.dumps(data, indent=2, ensure_ascii=False)
        path = filedialog.asksaveasfilename(defaultextension=".json",
               filetypes=[("JSON","*.json")], initialfile=f"Bookings_{datetime.date.today()}.json")
        if path:
            with open(path,"w",encoding="utf-8") as f: f.write(content)
            popup(self,f"✅  Exported to {os.path.basename(path)}","success")

    def _export_csv(self):
        if not guests: return popup(self,"No records to export.","warning")
        rows=["CustID,Name,Phone,Room Type,Room No,Persons,Check-In,Check-Out,Room Total,Food Bill,Grand Total,Status\n"]
        for g in guests:
            rc=g["price"]*g["days"]; total=rc+g["rest_bill"]
            rows.append(f"{g['custid']},{g['name']},{g['phone']},{g['room']},{g['roomno']},{g['persons']},"
                        f"{g['checkin']},{g['checkout']},{rc},{g['rest_bill']},{total},"
                        f"{'Paid' if g['paid'] else 'Active'}\n")
        path = filedialog.asksaveasfilename(defaultextension=".csv",
               filetypes=[("CSV","*.csv")], initialfile=f"Bookings_{datetime.date.today()}.csv")
        if path:
            with open(path,"w",encoding="utf-8") as f: f.writelines(rows)
            popup(self,f"✅  CSV exported to {os.path.basename(path)}","success")

    # ── IMPORT HELPERS ────────────────────────────────────────
    def _import_apply(self, new_records):
        """Shared logic: validate, de-duplicate and apply imported guest records."""
        global guests, cust_ids
        if not new_records:
            return popup(self, "File contained no valid booking records.", "warning")

        required = {"name","phone","addr","email","persons","checkin","checkout",
                    "room","price","days","roomno","custid","rest_bill","rest_orders",
                    "paid","total"}
        valid, skipped_dup, skipped_bad = [], 0, 0

        existing_ids = {g["custid"] for g in guests}

        for rec in new_records:
            # Basic key check
            if not required.issubset(rec.keys()):
                skipped_bad += 1
                continue
            # Skip duplicates by custid
            if rec["custid"] in existing_ids:
                skipped_dup += 1
                continue
            # Coerce types
            try:
                rec["custid"]    = int(rec["custid"])
                rec["price"]     = int(rec["price"])
                rec["days"]      = int(rec["days"])
                rec["roomno"]    = int(rec["roomno"])
                rec["rest_bill"] = float(rec["rest_bill"])
                rec["total"]     = float(rec["total"])
                rec["paid"]      = str(rec["paid"]).strip().lower() in ("true","1","yes","paid")
                rec["persons"]   = str(rec["persons"])
                if not isinstance(rec["rest_orders"], list):
                    rec["rest_orders"] = []
            except (ValueError, KeyError):
                skipped_bad += 1
                continue
            # Validate room type
            if rec["room"] not in ROOM_TYPES:
                skipped_bad += 1
                continue
            valid.append(rec)
            existing_ids.add(rec["custid"])

        if not valid:
            return popup(self,
                f"No new records imported.\n"
                f"Duplicates skipped: {skipped_dup}  |  Invalid skipped: {skipped_bad}",
                "warning")

        # Apply records
        guests.extend(valid)
        cust_ids.update(r["custid"] for r in valid)

        # Reconcile room occupancy for active (unpaid) imported guests
        for rec in valid:
            rno = rec["roomno"]
            if rno in ROOM_CATALOG and not rec["paid"]:
                ROOM_CATALOG[rno]["occupied"] = True
                ROOM_CATALOG[rno]["guest"]    = rec["custid"]

        save_guests(guests)
        save_room_status(ROOM_CATALOG)
        append_report_event(guests)
        self.refresh_bookings()

        msg = (f"✅  Imported {len(valid)} record(s).\n"
               f"Duplicates skipped : {skipped_dup}\n"
               f"Invalid skipped    : {skipped_bad}")
        popup(self, msg, "success")

    def _import_json(self):
        path = filedialog.askopenfilename(
            title="Import Bookings — JSON",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")])
        if not path:
            return
        try:
            with open(path, "r", encoding="utf-8") as f:
                raw = json.load(f)
        except (json.JSONDecodeError, IOError) as e:
            return popup(self, f"Could not read file:\n{e}", "error")

        # Accept both plain list and the Hotel Stayenza export envelope
        if isinstance(raw, list):
            records = raw
        elif isinstance(raw, dict) and "records" in raw:
            records = raw["records"]
        else:
            return popup(self, "Unrecognised JSON format.\nExpected a list or {\"records\": [...]}.", "error")

        self._import_apply(records)

    def _import_csv(self):
        path = filedialog.askopenfilename(
            title="Import Bookings — CSV",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")])
        if not path:
            return
        try:
            with open(path, "r", encoding="utf-8-sig", newline="") as f:
                reader = csv.DictReader(f)
                rows = list(reader)
        except IOError as e:
            return popup(self, f"Could not read file:\n{e}", "error")

        # Map CSV column names → internal guest dict keys
        col_map = {
            "CustID":       "custid",
            "Name":         "name",
            "Phone":        "phone",
            "Room Type":    "room",
            "Room No":      "roomno",
            "Persons":      "persons",
            "Check-In":     "checkin",
            "Check-Out":    "checkout",
            "Room Total":   "price_total",   # we'll back-calculate
            "Food Bill":    "rest_bill",
            "Grand Total":  "total",
            "Status":       "paid",
            # allow lower-case / alternative headers too
            "custid":       "custid",
            "name":         "name",
            "phone":        "phone",
            "room":         "room",
            "roomno":       "roomno",
            "addr":         "addr",
            "address":      "addr",
            "email":        "email",
            "days":         "days",
            "price":        "price",
        }
        records = []
        for row in rows:
            rec = {}
            for csv_col, val in row.items():
                key = col_map.get(csv_col.strip(), csv_col.strip().lower().replace(" ","_"))
                rec[key] = val.strip() if val else ""

            # Fill in missing fields with safe defaults so _import_apply can validate
            rec.setdefault("addr",         "Imported")
            rec.setdefault("email",        "imported@import.com")
            rec.setdefault("rest_orders",  [])
            rec.setdefault("rest_bill",    "0")
            rec.setdefault("total",        "0")

            # Back-calculate price & days from Room Total if not present
            if "price_total" in rec and "price" not in rec and "days" not in rec:
                try:
                    rec["price"] = str(int(float(rec["price_total"])))
                    rec["days"]  = "1"
                except ValueError:
                    rec["price"] = "0"
                    rec["days"]  = "1"
            else:
                rec.setdefault("price", "0")
                rec.setdefault("days",  "1")

            records.append(rec)

        self._import_apply(records)

    # ── REVENUE DASHBOARD ─────────────────────────────────────
    def build_revenue(self, p):
        section_title(p, "Revenue Dashboard", "🔑  Admin Access Only — Full financial overview")
        # Summary stat cards
        self._rev_vars = {}
        sf = tk.Frame(p, bg=BG); sf.pack(fill="x", padx=16, pady=14)
        for i, (key, icon, lbl, clr) in enumerate([
            ("total",   "💰", "Total Collected",  GOLD_LT),
            ("room",    "🛏️", "Room Revenue",     TEAL),
            ("food",    "🍽️", "Food Revenue",     GREEN),
            ("pending", "🔵", "Pending (Active)", BLUE),
        ]):
            c = tk.Frame(sf, bg=CARD, highlightthickness=1, highlightbackground=GOLD_DK, padx=14,pady=14)
            c.grid(row=0, column=i, sticky="nsew", padx=4); sf.columnconfigure(i, weight=1)
            tk.Label(c, text=icon, bg=CARD, font=("Segoe UI",20)).pack()
            var = tk.StringVar(value="₹0"); self._rev_vars[key] = var
            tk.Label(c, textvariable=var, bg=CARD, fg=clr, font=("Georgia",16,"bold")).pack()
            tk.Label(c, text=lbl, bg=CARD, fg=MUTED, font=("Segoe UI",8,"bold")).pack()

        # Room-type breakdown
        bf = card_frame(p, "Revenue by Room Type")
        self._rev_breakdown_frame = bf

        # Stats table
        sf2 = card_frame(p, "Summary Stats")
        self._rev_summary_frame = sf2

        btn_row = tk.Frame(p, bg=BG); btn_row.pack(anchor="w", padx=16, pady=8)
        gold_btn(btn_row, "🔄  Refresh", self.refresh_revenue, 14).pack(side="left", padx=(0,8))
        gold_btn(btn_row, "💾  Export Report", self._export_revenue, 18, bg=PURPLE, fg=WHITE).pack(side="left")

    def refresh_revenue(self):
        if not hasattr(self,"_rev_vars"): return
        paid_g  = [g for g in guests if g.get("paid")]
        active_g= [g for g in guests if not g.get("paid")]
        room_rev= sum(g.get("total",0) for g in paid_g)
        food_rev= sum(g.get("rest_bill",0) for g in guests)
        total   = room_rev+food_rev
        pending = sum(g["price"]*g["days"]+g.get("rest_bill",0) for g in active_g)
        for k,v in [("total",f"₹{total:,}"),("room",f"₹{room_rev:,}"),
                    ("food",f"₹{food_rev:,}"),("pending",f"₹{pending:,}")]:
            self._rev_vars[k].set(v)
        # Breakdown
        for w in self._rev_breakdown_frame.winfo_children(): w.destroy()
        for rtype in ROOM_TYPES:
            rg  = [g for g in paid_g if g.get("room")==rtype]
            rev = sum(g.get("total",0) for g in rg)
            row = tk.Frame(self._rev_breakdown_frame, bg=CARD); row.pack(fill="x", pady=2)
            tk.Label(row, text=f"{ROOM_TYPES[rtype]['icon']}  {rtype}", bg=CARD, fg=CREAM,
                     font=("Segoe UI",9), width=26, anchor="w").pack(side="left")
            tk.Label(row, text=f"{len(rg)} checkouts", bg=CARD, fg=MUTED,
                     font=("Segoe UI",8), width=14).pack(side="left")
            tk.Label(row, text=f"₹{rev:,}", bg=CARD, fg=GOLD_LT,
                     font=("Georgia",11,"bold")).pack(side="right", padx=8)
        # Summary
        for w in self._rev_summary_frame.winfo_children(): w.destroy()
        for lbl, val in [("Total Bookings",str(len(guests))),("Checked Out",str(len(paid_g))),
                          ("Active Stays",str(len(active_g))),("Grand Total",f"₹{total:,}")]:
            row = tk.Frame(self._rev_summary_frame, bg=CARD); row.pack(fill="x", pady=2)
            tk.Label(row, text=lbl, bg=CARD, fg=MUTED, font=("Segoe UI",9),
                     width=22, anchor="w").pack(side="left")
            tk.Label(row, text=val, bg=CARD, fg=CREAM, font=("Segoe UI",10,"bold")).pack(side="left")

    def _export_revenue(self):
        paid_g  = [g for g in guests if g.get("paid")]
        active_g= [g for g in guests if not g.get("paid")]
        room_rev= sum(g.get("total",0) for g in paid_g)
        food_rev= sum(g.get("rest_bill",0) for g in guests)
        total   = room_rev+food_rev
        pending = sum(g["price"]*g["days"]+g.get("rest_bill",0) for g in active_g)
        data = {
            "hotel":"Hotel Stayenza","report":"Revenue Dashboard",
            "generated_at":datetime.datetime.now().isoformat(),
            "summary":{"total_collected":total,"room_revenue":room_rev,"food_revenue":food_rev,
                       "pending_active":pending,"total_bookings":len(guests),
                       "checked_out":len(paid_g),"active_stays":len(active_g)},
            "by_room_type":{rt:{"checkouts":len([g for g in paid_g if g.get("room")==rt]),
                                "revenue":sum(g.get("total",0) for g in paid_g if g.get("room")==rt)}
                            for rt in ROOM_TYPES}
        }
        content = json.dumps(data, indent=2, ensure_ascii=False)
        path = filedialog.asksaveasfilename(defaultextension=".json",
               filetypes=[("JSON","*.json")], initialfile=f"Revenue_{datetime.date.today()}.json")
        if path:
            with open(path,"w",encoding="utf-8") as f: f.write(content)
            popup(self,f"✅  Revenue report saved.","success")

    # ── REPORTS ───────────────────────────────────────────────
    def build_reports(self, p):
        section_title(p, "Reports", "Daily and monthly booking & revenue reports")
        for kind in ["daily","monthly"]:
            bf = card_frame(p, f"{kind.title()} Report")
            self._build_report_section(bf, kind)

    def _build_report_section(self, parent, kind):
        tf = tk.Frame(parent, bg=CARD); tf.pack(fill="x", pady=(4,0))
        sb2 = ttk.Scrollbar(tf, orient="vertical")
        txt = tk.Text(tf, bg=PANEL, fg=CREAM, font=("Courier New",8), relief="flat",
                      yscrollcommand=sb2.set, wrap="none", padx=8, pady=8, height=8, state="disabled")
        sb2.config(command=txt.yview)
        txt.pack(side="left", fill="both", expand=True); sb2.pack(side="right", fill="y")
        def _load():
            txt.config(state="normal"); txt.delete("1.0","end")
            txt.insert("1.0", generate_text_report(kind)); txt.config(state="disabled")
        _load()
        btn_row = tk.Frame(parent, bg=CARD); btn_row.pack(anchor="w", pady=4)
        gold_btn(btn_row, "🔄 Refresh", _load, 10).pack(side="left", padx=(0,6))
        gold_btn(btn_row, "💾 Save", lambda k=kind: self._save_report(k), 10, bg=CARD, fg=GOLD).pack(side="left")

    def _save_report(self, kind):
        content = generate_text_report(kind)
        path = filedialog.asksaveasfilename(defaultextension=".txt",
               filetypes=[("Text","*.txt"),("JSON","*.json")],
               initialfile=f"Report_{kind}_{datetime.date.today()}.txt")
        if path:
            with open(path,"w",encoding="utf-8") as f: f.write(content)
            popup(self,f"✅  Report saved.","success")


# ══════════════════════════════════════════════════════════════
#  MANAGER WINDOW
# ══════════════════════════════════════════════════════════════
class ManagerWindow(BaseRoleWindow):
    """
    Manager Dashboard
    ├── Dashboard
    ├── Check-In (Book Room)
    ├── Check-Out
    ├── Reservations (view all active)
    ├── Order Food (room service)
    ├── Billing (payment)
    └── Room Status
    """
    _NAV_ITEMS = [
        ("🏠", "Dashboard",    "dashboard"),
        ("📅", "Check-In",     "checkin"),
        ("🚪", "Check-Out",    "checkout"),
        ("📋", "Reservations", "reservations"),
        ("🍽️", "Order Food",   "food"),
        ("💳", "Billing",      "billing"),
        ("📊", "Room Status",  "status"),
    ]
    _ROLE_LABEL = "Manager"
    _ROLE_COLOR = TEAL
    _ROLE_ICON  = "🏨"

    # ── DASHBOARD ─────────────────────────────────────────────
    def build_dashboard(self, p):
        section_title(p, "Manager Dashboard", "Manage hotel operations")
        sf = tk.Frame(p, bg=BG); sf.pack(fill="x", padx=16, pady=14)
        self._dash_vars = {}
        for i, (key, lbl, icon, clr, def_) in enumerate([
            ("active","Active Stays","🛏️",GREEN,"0"),
            ("avail","Rooms Free","✅",TEAL,"40"),
            ("food","Food Orders","🍽️",ORANGE,"0"),
            ("pending","Pending Checkout","🚪",RED,"0"),
        ]):
            c = tk.Frame(sf, bg=CARD, highlightthickness=1, highlightbackground=GOLD_DK, padx=14, pady=14)
            c.grid(row=0, column=i, sticky="nsew", padx=5); sf.columnconfigure(i, weight=1)
            tk.Label(c, text=icon, bg=CARD, fg=clr, font=("Segoe UI",20)).pack()
            var = tk.StringVar(value=def_); self._dash_vars[key] = var
            tk.Label(c, textvariable=var, bg=CARD, fg=clr, font=("Georgia",18,"bold")).pack()
            tk.Label(c, text=lbl, bg=CARD, fg=MUTED, font=("Segoe UI",8,"bold")).pack()
        qf = card_frame(p, "Quick Actions")
        for i, (txt, key) in enumerate([
            ("📅  Check-In","checkin"), ("🚪  Check-Out","checkout"),
            ("📋  Reservations","reservations"), ("🍽️  Order Food","food"),
            ("💳  Billing","billing"), ("📊  Room Status","status"),
        ]):
            b = gold_btn(qf, txt, lambda k=key: self.show_page(k), 20)
            b.grid(row=i//3, column=i%3, padx=6, pady=6); qf.columnconfigure(i%3, weight=1)

        # Recent activity
        rf = card_frame(p, "Recent Activity")
        self._mgr_recent_lbl = tk.Label(rf, text="No recent bookings.", bg=CARD, fg=MUTED,
                                        font=("Segoe UI",9)); self._mgr_recent_lbl.pack(anchor="w")

    def refresh_dashboard(self):
        active  = sum(1 for g in guests if not g["paid"])
        avail   = sum(1 for r in ROOM_CATALOG.values() if not r["occupied"])
        food_cnt= sum(len(g.get("rest_orders",[])) for g in guests if not g["paid"])
        if hasattr(self,"_dash_vars"):
            for k,v in [("active",str(active)),("avail",str(avail)),
                        ("food",str(food_cnt)),("pending",str(active))]:
                if k in self._dash_vars: self._dash_vars[k].set(v)
        if hasattr(self,"_mgr_recent_lbl") and guests:
            lines = "\n".join(f"  {'✅' if g['paid'] else '🔵'}  {g['name']}  │  Room {g['roomno']}  │  {fmt_date(g['checkin'])}"
                              for g in guests[-3:][::-1])
            self._mgr_recent_lbl.configure(text=lines, fg=CREAM)

    # ── CHECK-IN (BOOK ROOM) ──────────────────────────────────
    def build_checkin(self, p):
        section_title(p, "Check-In — Book Room", "Register a new guest and assign a room")
        gi = card_frame(p, "Guest Information"); gi.columnconfigure((1,3), weight=1)
        self.ci_name    = lbl_entry(gi, "Full Name *",       0, 0, 22)
        self.ci_phone   = lbl_entry(gi, "Phone No. *",       0, 1, 18)
        self.ci_addr    = lbl_entry(gi, "Address *",         1, 0, 22)
        self.ci_email   = lbl_entry(gi, "Email *",           1, 1, 18)
        self.ci_persons = lbl_entry(gi, "No. of Persons *",  2, 0, 22)

        df = card_frame(p, "Stay Duration"); df.columnconfigure((1,3), weight=1)
        self.ci_in  = lbl_entry(df, "Check-In  (YYYY-MM-DD)", 0, 0, 16)
        self.ci_out = lbl_entry(df, "Check-Out (YYYY-MM-DD)", 0, 1, 16)
        today = datetime.date.today()
        self.ci_in.set(str(today)); self.ci_out.set(str(today+datetime.timedelta(days=1)))
        # Quick night selector
        nbf = tk.Frame(df, bg=CARD); nbf.grid(row=1, column=0, columnspan=4, sticky="w", pady=(6,2))
        tk.Label(nbf, text="Quick:", bg=CARD, fg=MUTED, font=("Segoe UI",8,"bold")).pack(side="left",padx=(0,6))
        for n in [1,2,3,5,7,10,14]:
            tk.Button(nbf, text=f"{n}N", bg=PANEL, fg=GOLD, relief="flat",
                      font=("Segoe UI",8,"bold"), width=3, cursor="hand2",
                      highlightthickness=1, highlightbackground=GOLD_DK,
                      activebackground=GOLD_DK, activeforeground=GOLD_LT,
                      command=lambda v=n: self._ci_set_nights(v)).pack(side="left", padx=2)

        rt = card_frame(p, "Select Room Type")
        self.ci_room_var = tk.StringVar(value="Standard Non-AC"); self._ci_rframes = {}
        for i, (rname, rinfo) in enumerate(ROOM_TYPES.items()):
            rf = tk.Frame(rt, bg=PANEL, highlightthickness=1, highlightbackground=GOLD_DK,
                          padx=12, pady=10, cursor="hand2")
            rf.grid(row=i//2, column=i%2, sticky="nsew", padx=5, pady=4)
            rt.columnconfigure(i%2, weight=1); self._ci_rframes[rname] = rf
            tk.Radiobutton(rf, text=f"{rinfo['icon']}  {rname}", variable=self.ci_room_var,
                           value=rname, bg=PANEL, fg=CREAM, selectcolor=GOLD_DK,
                           activebackground=PANEL, activeforeground=GOLD_LT,
                           font=("Segoe UI",10,"bold"),
                           command=self._ci_highlight_room).pack(anchor="w")
            tk.Label(rf, text=f"₹{rinfo['price']:,} / night", bg=PANEL, fg=GOLD_LT,
                     font=("Georgia",11,"bold")).pack(anchor="w")
            self._ci_rframes[rname+"_avail"] = tk.Label(rf, text="", bg=PANEL, fg=GREEN,
                                                         font=("Segoe UI",8,"bold"))
            self._ci_rframes[rname+"_avail"].pack(anchor="w", pady=(4,0))
        self._ci_highlight_room(); self._ci_update_avail()

        bf = tk.Frame(p, bg=BG); bf.pack(fill="x", padx=16, pady=14)
        gold_btn(bf, "✦  Confirm Check-In", self._do_checkin, 24).pack(side="right", padx=6)
        gold_btn(bf, "Clear", self._ci_reset, 10, bg=CARD, fg=GOLD).pack(side="right", padx=6)

    def _ci_set_nights(self, n):
        try:    d1 = datetime.datetime.strptime(self.ci_in.get().strip(), "%Y-%m-%d")
        except: d1 = datetime.datetime.now()
        self.ci_out.set(str((d1+datetime.timedelta(days=n)).date()))

    def _ci_update_avail(self):
        for rtype in ROOM_TYPES:
            cnt = available_count(rtype)
            k   = rtype+"_avail"
            if k in self._ci_rframes:
                self._ci_rframes[k].configure(
                    text=f"{'✅' if cnt>0 else '❌'}  {cnt} room(s) available",
                    fg=GREEN if cnt>0 else RED)

    def _ci_highlight_room(self):
        sel = self.ci_room_var.get()
        for rname in ROOM_TYPES:
            f  = self._ci_rframes[rname]
            bg = CARD if rname==sel else PANEL
            f.configure(bg=bg, highlightbackground=GOLD if rname==sel else GOLD_DK)
            for w in f.winfo_children():
                try: w.configure(bg=bg)
                except: pass

    def _do_checkin(self):
        ok, msg, g = self._submit_booking(
            self.ci_name.get().strip(), self.ci_phone.get().strip(),
            self.ci_addr.get().strip(), self.ci_email.get().strip(),
            self.ci_persons.get().strip(), self.ci_in.get().strip(),
            self.ci_out.get().strip(), self.ci_room_var.get()
        )
        if not ok: return popup(self, msg, "error")
        self._ci_update_avail(); self._ci_highlight_room()
        self._show_booking_confirm_popup(g); self._ci_reset()

    def _ci_reset(self):
        for v in [self.ci_name, self.ci_phone, self.ci_addr, self.ci_email, self.ci_persons]: v.set("")
        self.ci_room_var.set("Standard Non-AC")
        today = datetime.date.today()
        self.ci_in.set(str(today)); self.ci_out.set(str(today+datetime.timedelta(days=1)))
        self._ci_highlight_room(); self._ci_update_avail()

    # ── CHECK-OUT ─────────────────────────────────────────────
    def build_checkout(self, p):
        section_title(p, "Guest Check-Out", "Find and process guest departure")
        self.co_ph = tk.StringVar()
        phone_lookup_bar(p, self.co_ph, self._co_lookup, "Search by Phone")
        self._co_result = tk.Frame(p, bg=BG); self._co_idx = None

    def _co_lookup(self):
        ph  = self.co_ph.get().strip()
        idx = next((i for i,g in enumerate(guests) if g["phone"]==ph and not g["paid"]), None)
        if idx is None: return popup(self, "No active booking for this phone number.", "error")
        self._co_idx = idx
        for w in self._co_result.winfo_children(): w.destroy()
        self._co_result.pack(fill="x")
        g = guests[idx]; rc = g["price"]*g["days"]; total = rc+g["rest_bill"]
        bf = card_frame(self._co_result, "Checkout Summary")
        detail_rows(bf, [("Guest",g["name"]),("Phone",g["phone"]),("Room Type",g["room"]),
                          ("Room No.",g["roomno"]),("Check-In",fmt_date(g["checkin"])),
                          ("Check-Out",fmt_date(g["checkout"])),("Duration",f"{g['days']} night(s)"),
                          ("Room Charges",f"₹{rc:,}"),("Food Charges",f"₹{g['rest_bill']:,}")])
        tk.Label(bf, text=f"Total Payable: ₹{total:,}", bg=CARD, fg=GOLD_LT,
                 font=("Georgia",14,"bold")).grid(row=9, column=0, columnspan=2, sticky="w", pady=8)
        brow = tk.Frame(self._co_result, bg=BG); brow.pack(anchor="e", padx=16, pady=8)
        gold_btn(brow, "💳  Proceed to Billing", lambda: self.show_page("billing"), 22).pack(side="right")

    # ── RESERVATIONS ──────────────────────────────────────────
    def build_reservations(self, p):
        section_title(p, "Reservations", "All active guest reservations")
        style = ttk.Style(); style.theme_use("clam")
        style.configure("Mgr.Treeview", background=CARD, foreground=CREAM,
                         fieldbackground=CARD, rowheight=30, font=("Segoe UI",9))
        style.configure("Mgr.Treeview.Heading", background=PANEL, foreground=GOLD_LT,
                         font=("Segoe UI",9,"bold"), relief="flat")
        style.map("Mgr.Treeview", background=[("selected",GOLD_DK)])
        cols = ("CustID","Name","Phone","Room","Room No.","Check-In","Check-Out","Nights","Food Bill")
        tf = tk.Frame(p, bg=BG); tf.pack(fill="both", expand=True, padx=16, pady=8)
        self._res_tree = ttk.Treeview(tf, columns=cols, show="headings", style="Mgr.Treeview", height=12)
        for col, w in zip(cols,[70,120,100,120,75,90,90,60,90]):
            self._res_tree.heading(col, text=col)
            self._res_tree.column(col, width=w, minwidth=50, anchor="center")
        xsb = ttk.Scrollbar(tf, orient="horizontal", command=self._res_tree.xview)
        self._res_tree.configure(xscrollcommand=xsb.set)
        self._res_tree.pack(fill="both", expand=True); xsb.pack(fill="x")
        gold_btn(p, "🔄  Refresh", self.refresh_reservations, 14).pack(anchor="w", padx=16, pady=8)

    def refresh_reservations(self):
        if not hasattr(self,"_res_tree"): return
        for row in self._res_tree.get_children(): self._res_tree.delete(row)
        active = [g for g in guests if not g["paid"]]
        if not active:
            self._res_tree.insert("","end", values=("No active reservations",*[""]*(len(self._res_tree["columns"])-1)))
            return
        for g in active:
            self._res_tree.insert("","end", values=(
                g["custid"],g["name"],g["phone"],g["room"],g["roomno"],
                fmt_date(g["checkin"]),fmt_date(g["checkout"]),g["days"],f"₹{g['rest_bill']:,}"
            ))

    # ── ORDER FOOD ────────────────────────────────────────────
    def build_food(self, p):
        section_title(p, "Order Food / Room Service", "Place food orders for active guests")
        lf = card_frame(p, "Customer Lookup"); lf.columnconfigure(1, weight=1)
        tk.Label(lf, text="Customer ID", bg=CARD, fg=MUTED,
                 font=("Segoe UI",8,"bold")).grid(row=0, column=0, sticky="w", padx=(0,8))
        self.food_cid = tk.StringVar()
        styled_entry(lf, self.food_cid, 12).grid(row=0, column=1, sticky="w")
        gold_btn(lf, "Look Up", self._food_lookup, 10).grid(row=0, column=2, padx=(12,0))
        self._food_guest_lbl = tk.Label(p, text="", bg=BG, fg=GREEN, font=("Segoe UI",9,"bold"))
        self._food_guest_lbl.pack(anchor="w", padx=20, pady=(4,0))
        self._food_menu_frame = tk.Frame(p, bg=BG)
        self._food_guest_idx = None; self._food_qty = {}; self._food_qty_labels = {}
        self._food_prices = {name: pr for _, name, pr in MENU}
        mf = card_frame(self._food_menu_frame, "Menu")
        for i, (icon, name, price) in enumerate(MENU):
            ic = tk.Frame(mf, bg=PANEL, highlightthickness=1, highlightbackground=GOLD_DK, padx=8, pady=10)
            ic.grid(row=i//5, column=i%5, sticky="nsew", padx=4, pady=4); mf.columnconfigure(i%5, weight=1)
            tk.Label(ic, text=icon, bg=PANEL, font=("Segoe UI",22)).pack()
            tk.Label(ic, text=name, bg=PANEL, fg=CREAM, font=("Segoe UI",8,"bold"), wraplength=90).pack()
            tk.Label(ic, text=f"₹{price}", bg=PANEL, fg=GOLD_LT, font=("Georgia",11,"bold")).pack(pady=(2,6))
            qf = tk.Frame(ic, bg=PANEL); qf.pack()
            self._food_qty[name] = 0
            ql = tk.Label(qf, text="0", bg=PANEL, fg=GOLD_LT, font=("Segoe UI",11,"bold"), width=3)
            self._food_qty_labels[name] = ql
            tk.Button(qf, text="−", bg=GOLD_DK, fg=WHITE, relief="flat",
                      font=("Segoe UI",10,"bold"), width=2, cursor="hand2",
                      command=lambda n=name: self._food_change(n,-1)).pack(side="left", padx=2)
            ql.pack(side="left")
            tk.Button(qf, text="+", bg=GOLD, fg=BG, relief="flat",
                      font=("Segoe UI",10,"bold"), width=2, cursor="hand2",
                      command=lambda n=name: self._food_change(n,1)).pack(side="left", padx=2)
        sf = card_frame(self._food_menu_frame, "Order Summary")
        self._food_total_lbl = tk.Label(sf, text="₹0", bg=CARD, fg=GOLD_LT, font=("Georgia",22,"bold"))
        self._food_total_lbl.pack(side="left", padx=4)
        gold_btn(sf, "Place Order", self._food_place, 14).pack(side="right")
        gold_btn(sf, "Clear", self._food_clear, 8, bg=CARD, fg=GOLD).pack(side="right", padx=6)

    def _food_lookup(self):
        try:    cid = int(self.food_cid.get())
        except: return popup(self, "Enter a valid numeric Customer ID.", "error")
        idx = next((i for i,g in enumerate(guests) if g["custid"]==cid and not g["paid"]), None)
        if idx is None: return popup(self, "Customer ID not found or already checked out.", "error")
        self._food_guest_idx = idx; g = guests[idx]
        self._food_guest_lbl.configure(
            text=f"✅  Guest: {g['name']}  |  Room {g['roomno']}  |  Food Bill so far: ₹{g['rest_bill']:,}")
        self._food_clear(); self._food_menu_frame.pack(fill="x")

    def _food_change(self, name, delta):
        if self._food_guest_idx is None: return
        self._food_qty[name] = max(0, self._food_qty[name]+delta)
        self._food_qty_labels[name].configure(text=str(self._food_qty[name]))
        self._food_total_lbl.configure(
            text=f"₹{sum(self._food_prices[n]*q for n,q in self._food_qty.items()):,}")

    def _food_clear(self):
        for n in self._food_qty: self._food_qty[n] = 0
        for n, l in self._food_qty_labels.items(): l.configure(text="0")
        self._food_total_lbl.configure(text="₹0")

    def _food_place(self):
        if self._food_guest_idx is None: return popup(self,"Look up a customer first.","error")
        total = sum(self._food_prices[n]*q for n,q in self._food_qty.items())
        if total == 0: return popup(self,"Add at least one item.","error")
        g = guests[self._food_guest_idx]
        g["rest_bill"] += total
        g["rest_orders"].extend([(n,q,self._food_prices[n]) for n,q in self._food_qty.items() if q>0])
        nm = g["name"]; self._food_clear(); self._food_menu_frame.pack_forget()
        self._food_guest_lbl.configure(text=""); self.food_cid.set(""); self._food_guest_idx = None
        save_guests(guests); append_report_event(guests)
        popup(self, f"Order placed!\n₹{total:,} added to {nm}'s bill.", "success")

    # ── BILLING / PAYMENT ─────────────────────────────────────
    def build_billing(self, p):
        section_title(p, "Billing & Payment", "Process final payment and check-out")
        self.pay_ph = tk.StringVar()
        phone_lookup_bar(p, self.pay_ph, self._pay_lookup, "Find Guest by Phone")
        self._pay_result = tk.Frame(p, bg=BG)
        self._pay_idx = None; self._pay_method = tk.StringVar(value=""); self._pay_btns = {}

    def _pay_lookup(self):
        ph  = self.pay_ph.get().strip()
        idx = next((i for i,g in enumerate(guests) if g["phone"]==ph and not g["paid"]), None)
        if idx is None: return popup(self,"No active booking for this phone.","error")
        self._pay_idx = idx; self._build_pay_ui(idx)

    def _build_pay_ui(self, idx):
        for w in self._pay_result.winfo_children(): w.destroy()
        self._pay_result.pack(fill="x")
        g = guests[idx]; rc = g["price"]*g["days"]; total = rc+g["rest_bill"]
        bf = card_frame(self._pay_result, "Bill Summary")
        n  = detail_rows(bf, [("Guest",g["name"]),("Phone",g["phone"]),
                               ("Room",f"{g['room']}  ·  Room {g['roomno']}"),
                               ("Stay",f"{fmt_date(g['checkin'])} → {fmt_date(g['checkout'])} ({g['days']} nights)"),
                               ("Room Charges",f"₹{rc:,}"),("Food Charges",f"₹{g['rest_bill']:,}")])
        tk.Frame(bf, bg=GOLD_DK, height=1).grid(row=n, column=0, columnspan=2, sticky="ew", pady=6)
        tk.Label(bf, text="TOTAL PAYABLE", bg=CARD, fg=GOLD,
                 font=("Segoe UI",10,"bold")).grid(row=n+1, column=0, sticky="w")
        tk.Label(bf, text=f"₹{total:,}", bg=CARD, fg=GOLD_LT,
                 font=("Georgia",16,"bold")).grid(row=n+1, column=1, sticky="w")
        mf = card_frame(self._pay_result, "Payment Method")
        mf.columnconfigure((0,1), weight=1); self._pay_btns = {}; self._pay_method.set("")
        for i, (icon, lbl, key) in enumerate([("💳","Credit / Debit Card","card"),
                                               ("📱","UPI","upi"),("💵","Cash","cash")]):
            btn = tk.Button(mf, text=f"{icon}  {lbl}", command=lambda k=key: self._sel_pay(k),
                            bg=PANEL, fg=CREAM, font=("Segoe UI",10), relief="flat",
                            padx=10, pady=12, cursor="hand2",
                            highlightthickness=1, highlightbackground=GOLD_DK,
                            activebackground=CARD, activeforeground=GOLD_LT)
            btn.grid(row=i//2, column=i%2, sticky="nsew", padx=5, pady=4); self._pay_btns[key] = btn
        gold_btn(self._pay_result, "✦  Confirm Payment",
                 lambda: self._confirm_pay(total, g["name"]), 26).pack(anchor="e", padx=16, pady=12)

    def _sel_pay(self, key):
        self._pay_method.set(key)
        for k, b in self._pay_btns.items():
            b.configure(bg=GOLD_DK if k==key else PANEL,
                        fg=GOLD_LT if k==key else CREAM,
                        highlightbackground=GOLD if k==key else GOLD_DK)

    def _confirm_pay(self, total, name):
        if not self._pay_method.get(): return popup(self,"Please select a payment method.","error")
        idx = self._pay_idx; g = guests[idx]
        g["paid"] = True; g["total"] = total; g["pay_method"] = self._pay_method.get()
        cust_ids.discard(g["custid"])
        ROOM_CATALOG[g["roomno"]]["occupied"] = False; ROOM_CATALOG[g["roomno"]]["guest"] = None
        save_guests(guests); save_room_status(ROOM_CATALOG); append_report_event(guests)
        for w in self._pay_result.winfo_children(): w.destroy()
        self._pay_result.pack_forget(); self.pay_ph.set(""); self._pay_idx = None
        self._refresh_sidebar_stats()
        sw = tk.Toplevel(self); sw.title("Payment Successful")
        sw.configure(bg=GREEN_BG); sw.geometry("420x240"); sw.grab_set(); sw.resizable(False,False)
        tk.Label(sw, text="✅", bg=GREEN_BG, font=("Segoe UI",40)).pack(pady=(18,4))
        tk.Label(sw, text=f"Payment of ₹{total:,} received!", bg=GREEN_BG, fg=GREEN,
                 font=("Georgia",13,"bold")).pack()
        tk.Label(sw, text=f"Thank you, {name}! 🏨", bg=GREEN_BG, fg=MUTED,
                 font=("Segoe UI",9)).pack(pady=(2,14))
        br = tk.Frame(sw, bg=GREEN_BG); br.pack()
        gold_btn(br, "🖨  Print Receipt",
                 lambda gg=dict(g): (sw.destroy(), self._print_receipt(gg)), 18).pack(side="left",padx=6)
        gold_btn(br, "Close", sw.destroy, 10, bg=CARD, fg=GOLD).pack(side="left",padx=6)

    # ── ROOM STATUS ───────────────────────────────────────────
    def build_status(self, p):
        section_title(p, "Room Status", "Live occupancy view of all rooms")
        legend = tk.Frame(p, bg=BG); legend.pack(anchor="w", padx=20, pady=(0,8))
        for clr, lbl in [(GREEN,"Available"),(RED,"Occupied")]:
            tk.Label(legend, text="■", bg=BG, fg=clr, font=("Segoe UI",14)).pack(side="left",padx=(0,2))
            tk.Label(legend, text=lbl, bg=BG, fg=MUTED, font=("Segoe UI",9)).pack(side="left",padx=(0,16))
        self._status_cells = {}
        grid = tk.Frame(p, bg=BG); grid.pack(fill="x", padx=16)
        for col_i, (rtype, rinfo) in enumerate(ROOM_TYPES.items()):
            cf = tk.Frame(grid, bg=CARD, highlightthickness=1, highlightbackground=GOLD_DK, padx=8, pady=10)
            cf.grid(row=0, column=col_i, sticky="nsew", padx=5, pady=5); grid.columnconfigure(col_i, weight=1)
            tk.Label(cf, text=f"{rinfo['icon']}  {rtype}", bg=CARD, fg=GOLD_LT,
                     font=("Segoe UI",9,"bold")).pack(pady=(0,8))
            pf = RTYPE_PREFIX[rtype]
            for n in range(1,11):
                rno = pf*100+n
                cell = tk.Label(cf, text=f"🟢 {rno}", bg=GREEN_BG, fg=GREEN,
                                font=("Segoe UI",9,"bold"), width=10, pady=5, relief="flat")
                cell.pack(fill="x", padx=4, pady=2); self._status_cells[rno] = cell
        gold_btn(p, "🔄  Refresh", self.refresh_status, 14).pack(anchor="w", padx=20, pady=10)

    def refresh_status(self):
        if not hasattr(self,"_status_cells"): return
        for rno, cell in self._status_cells.items():
            occ = ROOM_CATALOG[rno]["occupied"]
            if occ:
                g = next((x for x in guests if x["custid"]==ROOM_CATALOG[rno]["guest"]), None)
                cell.configure(bg=RED_BG, fg=RED,
                               text=f"🔴 {rno}\n{(g['name'][:7]+'…') if g else 'Guest'}")
            else:
                cell.configure(bg=GREEN_BG, fg=GREEN, text=f"🟢 {rno}")


# ══════════════════════════════════════════════════════════════
#  CUSTOMER WINDOW
# ══════════════════════════════════════════════════════════════
class CustomerWindow(BaseRoleWindow):
    """
    Customer Portal
    ├── Home (welcome + booking summary)
    ├── Search Rooms (browse available rooms)
    ├── My Bookings (personal history)
    ├── Order Food (room service, if active stay)
    └── My Bill (view bill + payment status)
    """
    _NAV_ITEMS = [
        ("🏠", "Home",          "home"),
        ("🛏️", "Search Rooms",  "rooms"),
        ("📅", "My Bookings",   "bookings"),
        ("🍽️", "Order Food",    "food"),
        ("🧾", "My Bill",       "bill"),
    ]
    _ROLE_LABEL = "Customer"
    _ROLE_COLOR = GOLD_LT
    _ROLE_ICON  = "👤"

    def _extra_init(self, customer_phone=None, customer_record=None, **kwargs):
        self.customer_phone  = customer_phone
        self.customer_record = customer_record  # the latest active/recent booking

    def _get_sidebar_stat_defs(self):
        return [
            ("stays",    "My Stays",      GOLD_LT),
            ("foodbill", "Food Bill",     ORANGE),
            ("status",   "Stay Status",   GREEN),
        ]

    def _refresh_sidebar_stats(self):
        ph   = self.customer_phone
        mine = [g for g in guests if g.get("phone")==ph]
        active = next((g for g in mine if not g["paid"]), None)
        if "stays"    in self._stat_vars: self._stat_vars["stays"].set(str(len(mine)))
        if "foodbill" in self._stat_vars:
            fb = active["rest_bill"] if active else 0
            self._stat_vars["foodbill"].set(f"₹{fb:,}")
        if "status"   in self._stat_vars:
            self._stat_vars["status"].set("Active 🟢" if active else "Checked Out")

    # ── HOME ──────────────────────────────────────────────────
    def build_home(self, p):
        tk.Label(p, text=f"Welcome, {self.current_user}!", bg=BG, fg=GOLD_LT,
                 font=("Georgia",20,"bold"), pady=10).pack(anchor="w", padx=20)
        tk.Label(p, text="👤  Customer Portal  ·  Luxury · Comfort · Excellence",
                 bg=BG, fg=GOLD_LT, font=("Segoe UI",9)).pack(anchor="w", padx=20)
        # Current booking card
        self._home_booking_frame = card_frame(p, "Current Booking")
        self._home_booking_lbl   = tk.Label(self._home_booking_frame, text="Loading…",
                                            bg=CARD, fg=MUTED, font=("Segoe UI",9))
        self._home_booking_lbl.pack(anchor="w")
        # Quick actions
        qf = card_frame(p, "Quick Actions")
        for i, (txt, key) in enumerate([
            ("🛏️  Browse Rooms","rooms"), ("📅  My Bookings","bookings"),
            ("🍽️  Order Food","food"),    ("🧾  View My Bill","bill"),
        ]):
            b = gold_btn(qf, txt, lambda k=key: self.show_page(k), 20)
            b.grid(row=i//2, column=i%2, padx=6, pady=6); qf.columnconfigure(i%2, weight=1)
        # Info
        info = card_frame(p, "Hotel Information")
        for lbl, val in [("Hotel","Hotel Stayenza"),("Theme","Luxury · Comfort · Excellence"),
                          ("Rooms","40 total (4 types, 10 each)"),("Food","Room service available 24/7"),
                          ("Support","Contact Manager for assistance")]:
            row = tk.Frame(info, bg=CARD); row.pack(fill="x", pady=2)
            tk.Label(row, text=lbl, bg=CARD, fg=MUTED, width=14, anchor="w",
                     font=("Segoe UI",9)).pack(side="left")
            tk.Label(row, text=val, bg=CARD, fg=CREAM, font=("Segoe UI",9,"bold")).pack(side="left")

    def refresh_home(self):
        for w in self._home_booking_frame.winfo_children(): w.destroy()
        ph   = self.customer_phone
        mine = [g for g in guests if g.get("phone")==ph]
        if not mine:
            tk.Label(self._home_booking_frame, text="No booking found. Ask staff to book a room.",
                     bg=CARD, fg=MUTED, font=("Segoe UI",9)).pack(anchor="w")
            return
        active = next((g for g in mine if not g["paid"]), None)
        g = active or mine[-1]
        rc = g["price"]*g["days"]; total = rc+g["rest_bill"]
        clr = GREEN if not g["paid"] else MUTED
        status = "🟢  ACTIVE STAY" if not g["paid"] else "✅  CHECKED OUT"
        for lbl, val in [("Status",status),("Room",f"{g['room']}  (Room {g['roomno']})"),
                          ("Check-In",fmt_date(g["checkin"])),("Check-Out",fmt_date(g["checkout"])),
                          ("Duration",f"{g['days']} night(s)"),("Room Charges",f"₹{rc:,}"),
                          ("Food Bill",f"₹{g['rest_bill']:,}"),("Grand Total",f"₹{total:,}")]:
            row = tk.Frame(self._home_booking_frame, bg=CARD); row.pack(fill="x", pady=2)
            tk.Label(row, text=lbl, bg=CARD, fg=MUTED, width=16, anchor="w",
                     font=("Segoe UI",9)).pack(side="left")
            tk.Label(row, text=str(val), bg=CARD, fg=clr if lbl=="Status" else CREAM,
                     font=("Segoe UI",9,"bold")).pack(side="left")

    # ── SEARCH ROOMS ──────────────────────────────────────────
    def build_rooms(self, p):
        section_title(p, "Available Rooms", "Browse all room types and availability")
        tk.Label(p, text="Rooms are booked via the Manager or Admin portal.",
                 bg=BG, fg=MUTED, font=("Segoe UI",9,"italic")).pack(anchor="w", padx=20, pady=(0,8))
        self._cust_room_frame = tk.Frame(p, bg=BG)
        self._cust_room_frame.pack(fill="both", padx=16, pady=10)
        gold_btn(p, "🔄  Refresh Availability", self.refresh_rooms, 22).pack(anchor="w", padx=20, pady=6)

    def refresh_rooms(self):
        if not hasattr(self,"_cust_room_frame"): return
        for w in self._cust_room_frame.winfo_children(): w.destroy()
        for i, (rtype, rinfo) in enumerate(ROOM_TYPES.items()):
            avail = available_count(rtype)
            c = tk.Frame(self._cust_room_frame, bg=CARD, highlightthickness=1,
                         highlightbackground=GOLD_DK if avail>0 else RED_BG, padx=16, pady=14)
            c.grid(row=i//2, column=i%2, sticky="nsew", padx=6, pady=6)
            self._cust_room_frame.columnconfigure(i%2, weight=1)
            tk.Label(c, text=f"{rinfo['icon']}  {rtype}", bg=CARD, fg=GOLD_LT,
                     font=("Georgia",13,"bold")).pack(anchor="w")
            tk.Label(c, text=f"₹{rinfo['price']:,} / night", bg=CARD, fg=GOLD,
                     font=("Segoe UI",11,"bold")).pack(anchor="w", pady=(2,8))
            amenities = [rinfo["beds"],"TV","Balcony","Washroom"] + (["AC ❄️"] if rinfo["ac"] else [])
            af = tk.Frame(c, bg=CARD); af.pack(anchor="w")
            for a in amenities:
                pill_bg = GOLD_DK if a in ("AC ❄️","3 Beds") else PANEL
                tk.Label(af, text=f" {a} ", bg=pill_bg, fg=GOLD_LT if a in ("AC ❄️","3 Beds") else MUTED,
                         font=("Segoe UI",8,"bold"), padx=4, pady=2).pack(side="left", padx=(0,4), pady=2)
            tk.Label(c, text=f"{'✅' if avail>0 else '❌'}  {avail} / 10 rooms available",
                     bg=CARD, fg=GREEN if avail>0 else RED,
                     font=("Segoe UI",9,"bold")).pack(anchor="w", pady=(8,0))

    # ── MY BOOKINGS ───────────────────────────────────────────
    def build_bookings(self, p):
        section_title(p, "My Bookings", "Your complete booking history")
        self._my_bookings_frame = tk.Frame(p, bg=BG)
        self._my_bookings_frame.pack(fill="both", expand=True, padx=16, pady=8)
        gold_btn(p, "🔄  Refresh", self.refresh_bookings, 14).pack(anchor="w", padx=16, pady=6)

    def refresh_bookings(self):
        if not hasattr(self,"_my_bookings_frame"): return
        for w in self._my_bookings_frame.winfo_children(): w.destroy()
        mine = [g for g in guests if g.get("phone")==self.customer_phone]
        if not mine:
            tk.Label(self._my_bookings_frame, text="No bookings found.",
                     bg=BG, fg=MUTED, font=("Segoe UI",10)).pack(pady=20)
            return
        for idx, g in enumerate(mine, 1):
            rc = g["price"]*g["days"]; total = rc+g["rest_bill"]
            cf = tk.Frame(self._my_bookings_frame, bg=CARD, highlightthickness=1,
                          highlightbackground=GOLD_DK if not g["paid"] else MUTED,
                          padx=16, pady=12)
            cf.pack(fill="x", pady=5)
            hf = tk.Frame(cf, bg=CARD); hf.pack(fill="x")
            tk.Label(hf, text=f"Booking #{idx}  —  STZ-{g['custid']}", bg=CARD, fg=GOLD_LT,
                     font=("Segoe UI",10,"bold")).pack(side="left")
            status_clr = GREEN if not g["paid"] else MUTED
            tk.Label(hf, text="🟢 Active" if not g["paid"] else "✅ Checked Out",
                     bg=CARD, fg=status_clr, font=("Segoe UI",9,"bold")).pack(side="right")
            tk.Frame(cf, bg=GOLD_DK, height=1).pack(fill="x", pady=(4,6))
            df = tk.Frame(cf, bg=CARD); df.pack(fill="x")
            for j, (lbl, val) in enumerate([
                ("Room", f"{g['room']}  (Room {g['roomno']})"),
                ("Stay", f"{fmt_date(g['checkin'])} → {fmt_date(g['checkout'])} ({g['days']} nights)"),
                ("Room Charges", f"₹{rc:,}"),
                ("Food Bill", f"₹{g['rest_bill']:,}"),
                ("Grand Total", f"₹{total:,}"),
            ]):
                tk.Label(df, text=lbl, bg=CARD, fg=MUTED, width=16, anchor="w",
                         font=("Segoe UI",8)).grid(row=j, column=0, sticky="w")
                tk.Label(df, text=str(val), bg=CARD, fg=CREAM,
                         font=("Segoe UI",9,"bold")).grid(row=j, column=1, sticky="w")
            if g["paid"]:
                gold_btn(cf, "🖨  View Receipt", lambda gg=dict(g): self._print_receipt(gg),
                         16, bg=CARD, fg=GOLD).pack(anchor="e", pady=(8,0))

    # ── ORDER FOOD ────────────────────────────────────────────
    def build_food(self, p):
        section_title(p, "Order Food", "Room service — order for your active stay")
        # Check if customer has active booking
        active = next((g for g in guests if g.get("phone")==self.customer_phone and not g["paid"]), None)
        if not active:
            nf = tk.Frame(p, bg=RED_BG, highlightthickness=1, highlightbackground=RED, padx=16, pady=12)
            nf.pack(fill="x", padx=16, pady=12)
            tk.Label(nf, text="❌  No active stay found. Food orders are only for active guests.",
                     bg=RED_BG, fg=RED, font=("Segoe UI",10,"bold")).pack(anchor="w")
            return
        self._cust_food_guest_idx = guests.index(active)
        tk.Label(p, text=f"✅  Active Stay: Room {active['roomno']}  ·  Customer ID: {active['custid']}",
                 bg=BG, fg=GREEN, font=("Segoe UI",9,"bold"), padx=20).pack(anchor="w", pady=(0,4))
        self._cust_food_qty = {}; self._cust_food_qty_labels = {}
        _food_prices = {name: pr for _, name, pr in MENU}
        mf = card_frame(p, "Menu")
        for i, (icon, name, price) in enumerate(MENU):
            ic = tk.Frame(mf, bg=PANEL, highlightthickness=1, highlightbackground=GOLD_DK, padx=8, pady=10)
            ic.grid(row=i//5, column=i%5, sticky="nsew", padx=4, pady=4); mf.columnconfigure(i%5, weight=1)
            tk.Label(ic, text=icon, bg=PANEL, font=("Segoe UI",22)).pack()
            tk.Label(ic, text=name, bg=PANEL, fg=CREAM, font=("Segoe UI",8,"bold"), wraplength=90).pack()
            tk.Label(ic, text=f"₹{price}", bg=PANEL, fg=GOLD_LT, font=("Georgia",11,"bold")).pack(pady=(2,6))
            qf = tk.Frame(ic, bg=PANEL); qf.pack()
            self._cust_food_qty[name] = 0
            ql = tk.Label(qf, text="0", bg=PANEL, fg=GOLD_LT, font=("Segoe UI",11,"bold"), width=3)
            self._cust_food_qty_labels[name] = ql
            tk.Button(qf, text="−", bg=GOLD_DK, fg=WHITE, relief="flat",
                      font=("Segoe UI",10,"bold"), width=2, cursor="hand2",
                      command=lambda n=name, fp=_food_prices: self._cust_food_change(n,-1,fp)).pack(side="left", padx=2)
            ql.pack(side="left")
            tk.Button(qf, text="+", bg=GOLD, fg=BG, relief="flat",
                      font=("Segoe UI",10,"bold"), width=2, cursor="hand2",
                      command=lambda n=name, fp=_food_prices: self._cust_food_change(n,1,fp)).pack(side="left", padx=2)
        sf = card_frame(p, "Order Summary")
        self._cust_food_total_lbl = tk.Label(sf, text="₹0", bg=CARD, fg=GOLD_LT,
                                              font=("Georgia",22,"bold"))
        self._cust_food_total_lbl.pack(side="left", padx=4)
        self._cust_fp = _food_prices
        gold_btn(sf, "Place Order", self._cust_food_place, 14).pack(side="right")
        gold_btn(sf, "Clear", self._cust_food_clear, 8, bg=CARD, fg=GOLD).pack(side="right", padx=6)

    def _cust_food_change(self, name, delta, fp):
        self._cust_food_qty[name] = max(0, self._cust_food_qty[name]+delta)
        self._cust_food_qty_labels[name].configure(text=str(self._cust_food_qty[name]))
        self._cust_food_total_lbl.configure(
            text=f"₹{sum(fp[n]*q for n,q in self._cust_food_qty.items()):,}")

    def _cust_food_clear(self):
        for n in self._cust_food_qty: self._cust_food_qty[n] = 0
        for n, l in self._cust_food_qty_labels.items(): l.configure(text="0")
        self._cust_food_total_lbl.configure(text="₹0")

    def _cust_food_place(self):
        total = sum(self._cust_fp[n]*q for n,q in self._cust_food_qty.items())
        if total == 0: return popup(self,"Add at least one item.","error")
        g = guests[self._cust_food_guest_idx]
        g["rest_bill"] += total
        g["rest_orders"].extend([(n,q,self._cust_fp[n]) for n,q in self._cust_food_qty.items() if q>0])
        self._cust_food_clear()
        save_guests(guests); append_report_event(guests)
        popup(self, f"✅  Order placed!\n₹{total:,} added to your bill.", "success")
        self._refresh_sidebar_stats()

    # ── MY BILL ───────────────────────────────────────────────
    def build_bill(self, p):
        section_title(p, "My Bill", "Your current bill and payment status")
        self._bill_inner = tk.Frame(p, bg=BG)
        self._bill_inner.pack(fill="both", expand=True)
        gold_btn(p, "🔄  Refresh Bill", self.refresh_bill, 16).pack(anchor="w", padx=16, pady=6)

    def refresh_bill(self):
        if not hasattr(self,"_bill_inner"): return
        for w in self._bill_inner.winfo_children(): w.destroy()
        ph   = self.customer_phone
        mine = [g for g in guests if g.get("phone")==ph]
        if not mine:
            tk.Label(self._bill_inner, text="No booking found.", bg=BG, fg=MUTED,
                     font=("Segoe UI",10)).pack(pady=20); return
        g = next((x for x in mine if not x["paid"]), mine[-1])
        rc = g["price"]*g["days"]; total = rc+g["rest_bill"]
        gi = card_frame(self._bill_inner, "Guest Details")
        for lbl, val in [("Name",g["name"]),("Phone",g["phone"]),
                          ("Customer ID",f"STZ-{g['custid']}"),("Persons",g["persons"])]:
            row = tk.Frame(gi, bg=CARD); row.pack(fill="x", pady=2)
            tk.Label(row, text=lbl, bg=CARD, fg=MUTED, width=16, anchor="w",
                     font=("Segoe UI",9)).pack(side="left")
            tk.Label(row, text=str(val), bg=CARD, fg=CREAM,
                     font=("Segoe UI",9,"bold")).pack(side="left")
        rc_f = card_frame(self._bill_inner, "Room Charges")
        for lbl, val in [("Room Type",g["room"]),("Room No.",g["roomno"]),
                          ("Check-In",fmt_date(g["checkin"])),("Check-Out",fmt_date(g["checkout"])),
                          ("Duration",f"{g['days']} night(s)"),("Rate/Night",f"₹{g['price']:,}"),
                          ("Room Total",f"₹{rc:,}")]:
            row = tk.Frame(rc_f, bg=CARD); row.pack(fill="x", pady=2)
            tk.Label(row, text=lbl, bg=CARD, fg=MUTED, width=16, anchor="w",
                     font=("Segoe UI",9)).pack(side="left")
            tk.Label(row, text=str(val), bg=CARD, fg=CREAM,
                     font=("Segoe UI",9,"bold")).pack(side="left")
        if g["rest_orders"]:
            ff = card_frame(self._bill_inner, "Food Orders")
            for name, qty, price in g["rest_orders"]:
                row = tk.Frame(ff, bg=CARD); row.pack(fill="x", pady=2)
                tk.Label(row, text=f"{name} × {qty}", bg=CARD, fg=MUTED,
                         width=22, anchor="w", font=("Segoe UI",9)).pack(side="left")
                tk.Label(row, text=f"₹{qty*price:,}", bg=CARD, fg=CREAM,
                         font=("Segoe UI",9,"bold")).pack(side="left")
            row = tk.Frame(ff, bg=CARD); row.pack(fill="x", pady=(6,0))
            tk.Label(row, text="Food Total", bg=CARD, fg=GOLD, width=22, anchor="w",
                     font=("Segoe UI",9,"bold")).pack(side="left")
            tk.Label(row, text=f"₹{g['rest_bill']:,}", bg=CARD, fg=GOLD_LT,
                     font=("Segoe UI",10,"bold")).pack(side="left")
        gt = card_frame(self._bill_inner, "")
        tk.Label(gt, text="GRAND TOTAL", bg=CARD, fg=GOLD,
                 font=("Segoe UI",12,"bold")).pack(side="left")
        tk.Label(gt, text=f"₹{total:,}", bg=CARD, fg=GOLD_LT,
                 font=("Georgia",20,"bold")).pack(side="right")
        tk.Label(self._bill_inner, text="✅  PAID / CHECKED OUT" if g["paid"] else "🔵  ACTIVE STAY",
                 bg=BG, fg=GREEN if g["paid"] else BLUE,
                 font=("Segoe UI",10,"bold")).pack(anchor="e", padx=20, pady=6)
        if g["paid"]:
            gold_btn(self._bill_inner, "🖨  View Receipt",
                     lambda gg=dict(g): self._print_receipt(gg), 18).pack(anchor="e", padx=16, pady=(0,8))


# ══════════════════════════════════════════════════════════════
#  LOGIN WINDOW
# ══════════════════════════════════════════════════════════════
class LoginWindow(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Hotel Stayenza — Login")
        self.configure(bg=BG)
        self.resizable(True, True)
        self.after(0, lambda: self.state("zoomed"))
        self._active_tab = tk.StringVar(value="admin")
        self._build()

    def _build(self):
        tk.Frame(self, bg=GOLD, height=4).pack(fill="x")
        hdr = tk.Frame(self, bg=BG); hdr.pack(pady=(28,0))
        tk.Label(hdr, text="✦", bg=BG, fg=GOLD_LT, font=("Georgia",42)).pack()
        tk.Label(hdr, text="H O T E L   S T A Y E N Z A", bg=BG, fg=GOLD_LT,
                 font=("Segoe UI",16,"bold")).pack(pady=(2,0))
        tk.Label(hdr, text="Multi-Window Role-Based System  ·  Select your role and sign in",
                 bg=BG, fg=MUTED, font=("Segoe UI",10)).pack()
        tk.Frame(self, bg=GOLD_DK, height=1).pack(fill="x", padx=80, pady=14)

        tab_row = tk.Frame(self, bg=BG); tab_row.pack(padx=80, fill="x")
        self._tab_btns = {}
        tab_info = [
            ("admin",    "🔑  Admin",    PURPLE),
            ("manager",  "🏨  Manager",  TEAL),
            ("customer", "👤  Customer", GOLD_LT),
        ]
        for key, label, clr in tab_info:
            b = tk.Button(tab_row, text=label, command=lambda k=key: self._switch_tab(k),
                          bg=GOLD_DK, fg=GOLD_LT, font=("Segoe UI",10,"bold"),
                          relief="flat", cursor="hand2", padx=18, pady=10, bd=0,
                          activebackground=GOLD, activeforeground=BG)
            b.pack(side="left", expand=True, fill="x", padx=(0,2))
            self._tab_btns[key] = b

        # Role-specific description row
        self._role_desc = tk.Label(self, text="", bg=BG, fg=MUTED,
                                   font=("Segoe UI",8,"italic")); self._role_desc.pack(pady=(0,6))
        self.card = tk.Frame(self, bg=CARD, highlightthickness=1,
                             highlightbackground=GOLD_DK, padx=50, pady=30)
        self.card.pack(padx=80, fill="x", pady=(0,6))
        self.err_lbl = tk.Label(self, text="", bg=BG, fg=RED, font=("Segoe UI",9))
        self.err_lbl.pack(pady=(4,0))
        tk.Label(self, text="Admin: admin / 123098  ·  Manager: manager / stayenza098  ·  Customer: registered name & phone",
                 bg=BG, fg=MUTED, font=("Segoe UI",8)).pack(pady=(4,0))

        # Footer: window description
        desc_frame = tk.Frame(self, bg=PANEL, padx=30, pady=10); desc_frame.pack(fill="x", pady=(14,0))
        tk.Label(desc_frame, text="Three Separate Role Windows:", bg=PANEL, fg=GOLD_LT,
                 font=("Segoe UI",9,"bold")).pack(anchor="w")
        for icon, role, focus, clr in [
            ("🔑","Admin Window","Full system control — Rooms, Staff, Revenue, Reports",PURPLE),
            ("🏨","Manager Window","Operations — Check-In/Out, Food, Billing, Reservations",TEAL),
            ("👤","Customer Window","Self-Service — My Bookings, Food, Bill, Room Search",GOLD_LT),
        ]:
            r = tk.Frame(desc_frame, bg=PANEL); r.pack(anchor="w", pady=1)
            tk.Label(r, text=f"{icon}  {role}", bg=PANEL, fg=clr,
                     font=("Segoe UI",9,"bold"), width=18, anchor="w").pack(side="left")
            tk.Label(r, text=focus, bg=PANEL, fg=MUTED,
                     font=("Segoe UI",8)).pack(side="left")

        tk.Frame(self, bg=GOLD, height=4).pack(side="bottom", fill="x")
        self._switch_tab("admin")

    def _switch_tab(self, tab):
        self._active_tab.set(tab); self.err_lbl.configure(text="")
        desc_map = {
            "admin":    ("Full system control · Revenue · Staff · Reports", PURPLE),
            "manager":  ("Hotel operations · Check-In/Out · Food · Billing", TEAL),
            "customer": ("View booking · Order food · View bill", GOLD_LT),
        }
        desc, clr = desc_map.get(tab, ("",""))
        self._role_desc.configure(text=desc, fg=clr)
        for k, b in self._tab_btns.items():
            b.configure(bg=GOLD if k==tab else GOLD_DK, fg=BG if k==tab else GOLD_LT)
        for w in self.card.winfo_children(): w.destroy()
        if tab == "customer":
            self._build_customer_form()
        else:
            self._build_staff_form(tab)

    def _form_label(self, text):
        tk.Label(self.card, text=text, bg=CARD, fg=MUTED,
                 font=("Segoe UI",8,"bold")).pack(anchor="w")

    def _build_staff_form(self, role="admin"):
        role_label = "ADMIN" if role=="admin" else "MANAGER"
        role_icon  = "🔑" if role=="admin" else "🏨"
        role_clr   = PURPLE if role=="admin" else TEAL
        win_label  = "Admin Window" if role=="admin" else "Manager Window"
        tk.Label(self.card, text=f"{role_icon}  {role_label} — SIGN IN  →  Opens {win_label}",
                 bg=CARD, fg=role_clr, font=("Segoe UI",10,"bold")).pack(anchor="w", pady=(0,14))
        self._form_label("Username")
        self.user_var = tk.StringVar(value=role)
        styled_entry(self.card, self.user_var, 34).pack(fill="x", pady=(4,12), ipady=7)
        self._form_label("Password")
        self.pass_var = tk.StringVar()
        self.pass_entry = styled_entry(self.card, self.pass_var, 34, show="●")
        self.pass_entry.pack(fill="x", pady=(4,6), ipady=7)
        self.pass_entry.bind("<Return>", lambda e: self._staff_login())
        self.show_pw = tk.BooleanVar(value=False)
        tk.Checkbutton(self.card, text="Show password", variable=self.show_pw,
                       bg=CARD, fg=MUTED, selectcolor=PANEL, activebackground=CARD,
                       activeforeground=GOLD, font=("Segoe UI",9),
                       command=lambda: self.pass_entry.configure(
                           show="" if self.show_pw.get() else "●")).pack(anchor="w", pady=(0,16))
        gold_btn(self.card, f"✦  Login as {role_label}", self._staff_login, 32, pady=12).pack(fill="x")

    def _staff_login(self):
        u, p = self.user_var.get().strip(), self.pass_var.get()
        role = verify_staff_login(u, p)
        if role:
            self.destroy()
            if role == "admin":
                AdminWindow(current_user=u).mainloop()
            else:
                ManagerWindow(current_user=u).mainloop()
        else:
            self.err_lbl.configure(text="❌  Incorrect username or password.")
            self.pass_var.set("")

    def _build_customer_form(self):
        tk.Label(self.card, text="👤  CUSTOMER — SIGN IN  →  Opens Customer Window",
                 bg=CARD, fg=GOLD_LT, font=("Segoe UI",10,"bold")).pack(anchor="w", pady=(0,6))
        tk.Label(self.card, text="View your booking, order food, and see your bill",
                 bg=CARD, fg=MUTED, font=("Segoe UI",8,"italic")).pack(anchor="w", pady=(0,12))
        self._form_label("Full Name (as registered)")
        self.cust_name_var = tk.StringVar()
        styled_entry(self.card, self.cust_name_var, 34).pack(fill="x", pady=(4,12), ipady=7)
        self._form_label("Phone Number (as registered)")
        self.cust_phone_var = tk.StringVar()
        ph = styled_entry(self.card, self.cust_phone_var, 34)
        ph.pack(fill="x", pady=(4,10), ipady=7)
        ph.bind("<Return>", lambda e: self._customer_login())
        tk.Label(self.card, text="New customer? Ask staff (Manager/Admin) to book a room for you first.",
                 bg=CARD, fg=MUTED, font=("Segoe UI",8,"italic"), wraplength=400).pack(anchor="w", pady=(0,16))
        gold_btn(self.card, "✦  Login as Customer", self._customer_login, 32, pady=12).pack(fill="x")

    def _customer_login(self):
        name  = self.cust_name_var.get().strip().lower()
        phone = self.cust_phone_var.get().strip()
        if not name or not phone:
            self.err_lbl.configure(text="❌  Please enter both name and phone."); return
        match = next((g for g in guests
                      if g["name"].strip().lower()==name and g["phone"].strip()==phone), None)
        if match is None:
            self.err_lbl.configure(text="❌  No booking found. Ask staff to register you first."); return
        self.err_lbl.configure(text=""); self.destroy()
        CustomerWindow(current_user=match["name"], customer_phone=phone,
                       customer_record=match).mainloop()


# ══════════════════════════════════════════════════════════════
#  ENTRY POINT
# ══════════════════════════════════════════════════════════════
if __name__ == "__main__":
    LoginWindow().mainloop()
