import tkinter as tk
from tkinter import ttk, messagebox
import datetime, random, math

# UI Color Palette Definition (Refined Premium Dark Theme Colors)
BG, DARK, ACCENT, MAROON, CARD, DIM = "#121212", "#1E1E1E", "#D4AF37", "#8B1A2B", "#252525", "#2D2D2D"
FG, FG2 = "#F0E6D3", "#9A8F7F"
MAX_Q, SALARY = 100, 30

# Business Pricing and Services configuration
PRICES = {"Haircut + Beard": 10, "Shave": 4, "Facial & Massage": 20, "Hair Color": 32, "Mani-Pedi": 15}
M_SVC = ["Haircut + Beard", "Shave", "Facial & Massage", "Hair Color"]
F_SVC = ["Facial & Massage", "Hair Color", "Mani-Pedi"]

# Random generation pools for customers simulation
M_POOL = ["Zayan", "Saad", "Shahzaib", "Fahad", "Omer", "Ali", "Hamza", "Bilal", "Omar", "Usman"]
F_POOL = ["Hania", "Meerab", "Rida", "Iqra", "Sajal", "Zainab", "Ayesha", "Fatima", "Noor", "Sara"]

# Staff Configuration (6 Workers synced across all arrays and staff credentials map)
G_WORKERS = ["Bilal Ahmed", "Kamran Sheikh", "Omar Farooq"]
L_WORKERS = ["Zara Malik", "Hina Raza", "Sana Khan"]  # 6th Worker added here
ALL_W = G_WORKERS + L_WORKERS
# Updated STAFF directory dictionary to grant login permissions to the 6th worker (sana:6666)
STAFF = {"zara": ("Zara Malik", "F", "1111"), "alia": ("Alia Khan", "F", "1234"), "bilal": ("Bilal Ahmed", "M", "2222"),
         "hina": ("Hina Raza", "F", "3333"), "kamran": ("Kamran Sheikh", "M", "4444"), "omar": ("Omar Farooq", "M", "5555"),
         "sana": ("Sana Khan", "F", "6666")}  # Auth record created for 6th worker

# --- DATA STRUCTURES (LINKED LIST NODE & QUEUE) ---

class Node:
    """ Node represents an individual customer inside the salon queue management system. """
    def __init__(self, name, task, gender):
        self.name = name.strip(); self.task = task; self.gender = gender
        self.arrival = datetime.datetime.now().strftime("%I:%M:%S %p")
        self.price = PRICES.get(task, 0); self.served_by = "—"; self.next = None

class Queue:
    """ Custom Linked List Queue structure with gender-segregated processing. """
    def __init__(self): 
        self.head = self.tail = None
        self.count = self.total = self.male_total = self.female_total = 0
        
    def enqueue(self, name, task, gender):
        """ Adds a customer node to the back of the queue (FIFO setup). """
        if self.count >= MAX_Q: return False
        n = Node(name, task, gender)
        if self.tail: self.tail.next = n
        else: self.head = n
        self.tail = n; self.count += 1; self.total += 1
        if gender == "Male": self.male_total += 1
        else: self.female_total += 1
        return True
        
    def dequeue_gender(self, gender):
        """ Traverses the queue and extracts the first matching gender node. """
        cur = self.head; prev = None
        while cur:
            if cur.gender == gender:
                if prev: prev.next = cur.next
                else: self.head = cur.next
                if cur == self.tail: self.tail = prev
                self.count -= 1; cur.next = None; return cur
            prev = cur; cur = cur.next
        return None
        
    def search(self, q):
        """ Linear search tracking position index inside the waiting queue. """
        cur, pos, q = self.head, 1, q.lower()
        while cur:
            if q in cur.name.lower(): return pos, cur.name, cur.gender
            cur = cur.next; pos += 1
        return -1, "", ""

# --- MAIN GUI APPLICATION CLASS ---

class SalonApp:
    def __init__(self, win):
        self.q = Queue(); self.win = win
        win.title("❖ Aurelia Premium Salon"); win.geometry("1100x720"); win.minsize(900, 600); win.configure(bg=BG)
        self.done = []; self.active = False; self.worker = None; self.mtd_rev = 0.0; self.mtd_srv = 0
        
        # Track slot statuses dynamically mapped to all 6 workers
        self.slots = [{"busy": False, "cust": None, "t": 0, "wname": w, "gender": "Male" if w in G_WORKERS else "Female"} for w in ALL_W]
        self.particles = []; self._init_particles()
        
        # Setup Theme Styles & Construct Modular Application Frames
        self._style(); self._topbar(); self._build_tabs()
        self._seed(); self._tick(); self._auto_entry(); self._serve_loop(); self._animate()

    def _init_particles(self):
        """ Background canvas background micro-animations setup. """
        for _ in range(28):
            self.particles.append({"x": random.uniform(0, 1100), "y": random.uniform(0, 720),
                "vx": random.uniform(-0.4, 0.4), "vy": random.uniform(-0.6, -0.1),
                "r": random.uniform(2, 5), "alpha": random.uniform(0.3, 1.0), "phase": random.uniform(0, 6.28)})

    def _style(self):
        """ Configures Tkinter ttk global style overrides. """
        s = ttk.Style(); s.theme_use('clam')
        s.configure("TNotebook", background=BG, borderwidth=0)
        s.configure("TNotebook.Tab", background=DIM, foreground=ACCENT, font=("Georgia", 9, "bold"), padding=[14, 7])
        s.map("TNotebook.Tab", background=[("selected", ACCENT)], foreground=[("selected", BG)])
        s.configure("Treeview", background=CARD, foreground=FG, rowheight=27, fieldbackground=CARD, borderwidth=0)
        s.configure("Treeview.Heading", background=DIM, foreground=ACCENT, font=("Georgia", 9, "bold"))
        s.configure("TProgressbar", background=ACCENT, troughcolor=DIM, borderwidth=0)
        s.configure("TCombobox", fieldbackground=DIM, background=DIM, foreground=FG)

    def _topbar(self):
        """ Generates application header canvas with dynamic status labels. """
        bar = tk.Frame(self.win, bg=DARK, height=65); bar.pack(fill="x")
        self.canvas_bg = tk.Canvas(bar, bg=DARK, height=65, highlightthickness=0); self.canvas_bg.pack(fill="both", expand=True)
        self.canvas_bg.create_text(180, 32, text="❖  A U R E L I A", fill=ACCENT, font=("Georgia", 20, "bold"))
        self.canvas_bg.create_text(380, 38, text="Premier Salon — Luxury Redefined", fill=FG2, font=("Georgia", 9, "italic"))
        self.clk_id = self.canvas_bg.create_text(1050, 32, text="", fill=ACCENT, font=("Georgia", 12, "bold"))
        self.canvas_bg.create_rectangle(0, 63, 1100, 65, fill=ACCENT, outline="")
        tk.Button(bar, text="✕ Exit", command=self.close, bg=MAROON, fg=FG, font=("Georgia", 9, "bold"), bd=0, padx=10, pady=3, cursor="hand2").place(relx=1.0, rely=0.5, anchor="e", x=-12)

    def _build_tabs(self):
        """ Generates main navigation control module setup via Notebook widget. """
        nb = ttk.Notebook(self.win); nb.pack(fill="both", expand=True, padx=10, pady=8); self.nb = nb
        labels = ["👥 Staff", "🧑 Customer", "📋 Queue", "⚙ Live Desk", "🔍 Locate", "📊 Report"]
        self.F = {l: tk.Frame(nb, bg=BG) for l in labels}
        for l in labels: nb.add(self.F[l], text=f"  {l}  ")
        self._ui_staff(); self._ui_customer(); self._ui_queue(); self._ui_desk(); self._ui_locate(); self._ui_report()

    # --- UI COMPONENT BUILDERS (REUSABLE SUB-HELPERS) ---
    def lf(self, p, t, **kw): return tk.LabelFrame(p, text=f"  {t}  ", bg=DARK, fg=ACCENT, font=("Georgia", 9, "bold"), bd=1, highlightbackground=ACCENT, highlightthickness=1, **kw)
    def btn(self, p, t, cmd, bg=None, **kw): return tk.Button(p, text=t, command=cmd, bg=bg or ACCENT, fg=BG, font=("Georgia", 10, "bold"), bd=0, cursor="hand2", relief="flat", **kw)
    def ent(self, p, **kw): return tk.Entry(p, bg=DIM, fg=FG, insertbackground=ACCENT, relief="flat", bd=4, font=("Georgia", 10), **kw)

    def _ui_staff(self):
        """ Staff sub-system panel layout (Login controls and payroll metrics tracking). """
        snb = ttk.Notebook(self.F["👥 Staff"]); snb.pack(fill="both", expand=True, padx=8, pady=8)
        s1 = tk.Frame(snb, bg=BG); s2 = tk.Frame(snb, bg=BG)
        snb.add(s1, text="  🔐 Login  "); snb.add(s2, text="  💰 Salary  ")
        box = self.lf(s1, "Staff Check-In / Check-Out", padx=24, pady=20)
        box.place(relx=.5, rely=.42, anchor="center", relwidth=.56, relheight=.58)
        tk.Label(box, text="Credentials  →  username : PIN", bg=DARK, fg=FG2, font=("Georgia", 8,"italic")).grid(row=0, columnspan=2, sticky="w", pady=(0, 6))
        for r, (lt, attr, show, dflt) in enumerate([("Username:", "su", "", "zara"), ("PIN:", "sp", "*", "1111")], 1):
            tk.Label(box, text=lt, bg=DARK, fg=FG, font=("Georgia", 10, "bold")).grid(row=r, column=0, sticky="w", pady=8)
            e = self.ent(box, width=22, show=show); e.grid(row=r, column=1, pady=8, padx=10); e.insert(0, dflt); setattr(self, attr, e)
        # Updated help text prompt to show the new worker's PIN as well
        tk.Label(box, text="zara:1111 | bilal:2222 | hina:3333 | kamran:4444 | omar:5555 | sana:6666", bg=DARK, fg="#555", font=("Georgia", 7)).grid(row=3, columnspan=2, sticky="w")
        bf = tk.Frame(box, bg=DARK); bf.grid(row=4, columnspan=2, pady=14)
        self.btn(bf, "▶ Check In", lambda: self._auth("Entry"), padx=16, pady=7).pack(side="left", padx=8)
        self.btn(bf, "◀ Check Out", lambda: self._auth("Exit"), bg=MAROON, padx=16, pady=7).pack(side="left", padx=8)
        self.duty_lbl = tk.Label(box, text="On Duty: —", bg=DARK, fg=ACCENT, font=("Georgia", 10, "italic")); self.duty_lbl.grid(row=5, columnspan=2, pady=6)
        
        sf = tk.Frame(s1, bg=BG); sf.pack(fill="x", side="bottom", pady=10)
        for i, (title, attr, col) in enumerate([("Total Staff", "st_staff", ACCENT), ("Gents Staff", "st_gents", "#4A9FD5"), ("Ladies Staff", "st_ladies", "#D54A9F"), ("Salary/Month", "st_salary", ACCENT)]):
            b = self.lf(sf, title, padx=10, pady=8); b.grid(row=0, column=i, padx=8, sticky="ew"); sf.columnconfigure(i, weight=1)
            l = tk.Label(b, text="—", bg=DARK, fg=col, font=("Georgia", 14, "bold")); l.pack(); setattr(self, attr, l)
        vals = [str(len(ALL_W)), str(len(G_WORKERS)), str(len(L_WORKERS)), f"${SALARY*22*len(ALL_W)}"]
        for attr, v in zip(["st_staff", "st_gents", "st_ladies", "st_salary"], vals): getattr(self, attr).config(text=v)
        
        tk.Label(s2, text="Staff Roster & Monthly Salary", bg=BG, fg=ACCENT, font=("Georgia", 13, "bold")).pack(pady=(14, 6))
        cols = ("Name", "Role", "Gender", "$/Day", "$/Month")
        st = ttk.Treeview(s2, columns=cols, show="headings", height=7); st.pack(fill="x", padx=20, pady=8)
        for c in cols: st.heading(c, text=c); st.column(c, width=150, anchor="center", stretch=True)
        st.tag_configure("g", background="#1A1A2E"); st.tag_configure("l", background="#1A2A1A")
        for u, (dn, g, _) in STAFF.items():
            role = "Gents Stylist" if g == "M" else "Ladies Stylist"
            st.insert("", "end", values=(dn, role, "Male" if g == "M" else "Female", f"${SALARY}", f"${SALARY*22}"), tags=("g" if g == "M" else "l",))
        tk.Label(s2, text=f"Total Monthly Payroll: ${SALARY*22*len(ALL_W)}", bg=BG, fg=ACCENT, font=("Georgia", 11, "bold")).pack(pady=6)

    def _auth(self, action):
        """ Handles role activation state on checking-in credentials. """
        u, p = self.su.get().strip().lower(), self.sp.get().strip()
        if u in STAFF and STAFF[u][2] == p:
            dn = STAFF[u][0]
            if action == "Entry":
                self.active = True; self.worker = dn; self.duty_lbl.config(text=f"On Duty: {dn} ✅")
                messagebox.showinfo("Welcome", f"Welcome, {dn}!\nSystem is now active.")
                self.nb.select(self.F["⚙ Live Desk"])
            else:
                self.active = False; self.worker = None; self.duty_lbl.config(text="On Duty: — ❌")
                messagebox.showinfo("Goodbye", f"Goodbye, {dn}!"); self.nb.select(self.F["👥 Staff"])
        else: messagebox.showerror("Failed", "Invalid username or PIN!")

    def _ui_customer(self):
        """ Panel interface enabling customer workflow ingestion. """
        cnb = ttk.Notebook(self.F["🧑 Customer"]); cnb.pack(fill="both", expand=True, padx=8, pady=8)
        c1 = tk.Frame(cnb, bg=BG); c2 = tk.Frame(cnb, bg=BG)
        cnb.add(c1, text="  ➕ Walk-in  "); cnb.add(c2, text="  📜 History  ")
        box = self.lf(c1, "Register New Customer", padx=20, pady=18)
        box.place(relx=.5, rely=.4, anchor="center", relwidth=.54, relheight=.54)
        for r, (lt, attr, is_cb) in enumerate([("Full Name:", "inp_n", False), ("Gender:", "inp_g", True), ("Service:", "inp_t", True)]):
            tk.Label(box, text=lt, bg=DARK, fg=FG, font=("Georgia", 10, "bold")).grid(row=r, column=0, sticky="w", pady=10)
            if is_cb:
                cb = ttk.Combobox(box, font=("Georgia", 9), width=22, state="readonly"); cb.grid(row=r, column=1, pady=10, padx=10); setattr(self, attr, cb)
            else:
                e = self.ent(box, width=24); e.grid(row=r, column=1, pady=10, padx=10); setattr(self, attr, e)
        self.inp_g.config(values=["Male", "Female"])
        self.inp_g.bind("<<ComboboxSelected>>", lambda e: (self.inp_t.config(values=M_SVC if self.inp_g.get() == "Male" else F_SVC), self.inp_t.set('')))
        tk.Label(box, text="♂ Gents → Gents Staff  |  ♀ Ladies → Ladies Staff", bg=DARK, fg=FG2, font=("Georgia", 8, "italic")).grid(row=3, columnspan=2, pady=4)
        self.btn(box, "➕ Add to Queue", self._add, padx=14, pady=7).grid(row=4, columnspan=2, pady=12)
        self.add_status = tk.Label(box, text="", bg=DARK, fg=ACCENT, font=("Georgia", 9, "italic")); self.add_status.grid(row=5, columnspan=2)
        
        sf = tk.Frame(c1, bg=BG); sf.pack(fill="x", side="bottom", pady=10)
        for i, (title, attr, col) in enumerate([("Today Male", "cs_m", "#4A9FD5"), ("Today Female", "cs_f", "#D54A9F"), ("In Queue", "cs_q", ACCENT), ("Served", "cs_s", "#4AD57F")]):
            b = self.lf(sf, title, padx=10, pady=8); b.grid(row=0, column=i, padx=8, sticky="ew"); sf.columnconfigure(i, weight=1)
            l = tk.Label(b, text="0", bg=DARK, fg=col, font=("Georgia", 14, "bold")); l.pack(); setattr(self, attr, l)
        cols = ("Name", "Gender", "Service", "Price ($)", "Served By", "Status")
        self.hist = ttk.Treeview(c2, columns=cols, show="headings", height=18); self.hist.pack(fill="both", expand=True, padx=14, pady=8)
        for c in cols: self.hist.heading(c, text=c); self.hist.column(c, width=130, anchor="center", stretch=True)
        self.hist.tag_configure("m", background="#0D1A2E"); self.hist.tag_configure("f", background="#1A0D2E")

    def _add(self):
        if not self.active: return self.add_status.config(text="⚠ Do Staff Check-In first!", fg=MAROON)
        n, g, t = self.inp_n.get().strip(), self.inp_g.get(), self.inp_t.get()
        if n and g and t:
            if self.q.enqueue(n, t, g):
                self.inp_n.delete(0, tk.END); self.inp_g.set(''); self.inp_t.set('')
                self.add_status.config(text=f"✅ {n} added!", fg=ACCENT)
                self.refresh_table(); self.nb.select(self.F["📋 Queue"])
            else: self.add_status.config(text=f"⚠ Queue full!", fg=MAROON)
        else: self.add_status.config(text="⚠ Fill all fields!", fg=MAROON)

    def _ui_queue(self):
        """ Renders primary overview treeview table showing realtime waiting tracking lines. """
        hf = tk.Frame(self.F["📋 Queue"], bg=BG); hf.pack(fill="x", padx=14, pady=(10, 4))
        self.qlbl = tk.Label(hf, text="Waiting: 0/100", bg=BG, fg=ACCENT, font=("Georgia", 11, "bold")); self.qlbl.pack(side="left")
        self.gcount = tk.Label(hf, text="♂ Gents: 0", bg=BG, fg="#4A9FD5", font=("Georgia", 10)); self.gcount.pack(side="left", padx=20)
        self.lcount = tk.Label(hf, text="♀ Ladies: 0", bg=BG, fg="#D54A9F", font=("Georgia", 10)); self.lcount.pack(side="left")
        cols = ("SR#", "Name", "Gender", "Service", "Price($)", "Arrival", "Served By")
        self.tree = ttk.Treeview(self.F["📋 Queue"], columns=cols, show="headings", height=16)
        for c in cols: self.tree.heading(c, text=c); self.tree.column(c, width=118, anchor="center", stretch=True)
        self.tree.pack(fill="both", expand=True, padx=14, pady=6)
        
        self.tree.tag_configure("m", background="#0D1A2E")
        self.tree.tag_configure("f", background="#1A0D2E")
        self.tree.tag_configure("done_row", background="#1F1F1F", foreground="#777777") # Unhighlighted neutral style

    def _ui_desk(self):
        """ Generates physical layout representation of backend station servers (Dynamically scales to 6). """
        tk.Label(self.F["⚙ Live Desk"], text=f"⚙  Live Service Desk — {len(ALL_W)} Workers", bg=BG, fg=ACCENT, font=("Georgia", 12, "bold")).pack(pady=(12, 6))
        self.slot_frames = []
        for i, w in enumerate(ALL_W):
            g_icon = "♂" if w in G_WORKERS else "♀"
            sf = self.lf(self.F["⚙ Live Desk"], f"{g_icon} Worker {i+1}: {w}", padx=12, pady=6); sf.pack(fill="x", padx=18, pady=4)
            row = tk.Frame(sf, bg=DARK); row.pack(fill="x")
            sl = tk.Label(row, text="⬜ Idle", bg=DARK, fg=FG2, font=("Georgia", 10, "bold"), width=50, anchor="w"); sl.pack(side="left")
            pb = ttk.Progressbar(row, orient="horizontal", mode="determinate", length=300); pb.pack(side="left", padx=10)
            tk.Label(row, text=f"${SALARY}/day", bg=DARK, fg=FG2, font=("Georgia", 9)).pack(side="left")
            self.slot_frames.append({"lbl": sl, "pb": pb})

    def _ui_locate(self):
        """ Aesthetic blueprint layout frame allowing single lookup operations. """
        cv = tk.Canvas(self.F["🔍 Locate"], bg="#080808", highlightthickness=0); cv.pack(fill="both", expand=True)
        for i in range(0, 1100, 80): cv.create_line(i, 0, i, 720, fill="#1A1200", width=1)
        for j in range(0, 720, 60): cv.create_line(0, j, 1100, j, fill="#1A1200", width=1)
        cv.create_text(550, 80, text="❖ AURELIA SALON", fill=ACCENT, font=("Georgia", 22, "bold"))
        cv.create_text(550, 115, text="— Where Luxury Meets Style —", fill=FG2, font=("Georgia", 11, "italic"))
        for sym, x, y in [("✂", 150, 180), ("💈", 300, 220), ("🪞", 500, 160), ("💅", 700, 200), ("✨", 900, 170), ("✂", 1000, 260)]:
            cv.create_text(x, y, text=sym, font=("Georgia", 28))
        box = self.lf(cv, "Search Customer in Queue", padx=22, pady=22)
        cv.create_window(550, 400, window=box, width=480, height=200)
        tk.Label(box, text="Customer Name:", bg=DARK, fg=FG, font=("Georgia", 10, "bold")).grid(row=0, column=0, sticky="w", pady=12)
        self.srch = self.ent(box, width=26); self.srch.grid(row=0, column=1, pady=12, padx=10)
        self.btn(box, "🔍 Search", self._search, padx=14, pady=7).grid(row=1, columnspan=2, pady=10)
        self.srch_res = tk.Label(box, text="", bg=DARK, fg=ACCENT, font=("Georgia", 11, "bold"), wraplength=340); self.srch_res.grid(row=2, columnspan=2, pady=8)

    def _search(self):
        q = self.srch.get().strip()
        if not q: return
        pos, nm, g = self.q.search(q)
        icon = "♂" if g == "Male" else "♀"
        self.srch_res.config(text=f"✅ {icon} '{nm}' — Position #{pos}" if pos != -1 else f"❌ '{q}' not found.", fg=ACCENT if pos != -1 else MAROON)

    def _ui_report(self):
        """ Renders structured operational performance matrix and net cash flows. """
        tk.Label(self.F["📊 Report"], text="📊  Daily Business Report", bg=BG, fg=ACCENT, font=("Georgia", 13, "bold")).pack(pady=(12, 4))
        top = tk.Frame(self.F["📊 Report"], bg=BG); top.pack(fill="x", padx=16)
        kpis = [("Total Entered", "rp_ent", FG), ("♂ Gents", "rp_m", "#4A9FD5"), ("♀ Ladies", "rp_f", "#D54A9F"),
                ("Served", "rp_srv", "#4AD57F"), ("Waiting", "rp_wait", FG), ("Revenue", "rp_rev", ACCENT),
                ("MTD Served", "rp_mtd_srv", FG), ("MTD Revenue", "rp_mtd_rev", ACCENT)]
        for i, (title, attr, col) in enumerate(kpis):
            b = self.lf(top, title, padx=8, pady=6); b.grid(row=i//4, column=i%4, padx=6, pady=5, sticky="ew"); top.columnconfigure(i%4, weight=1)
            l = tk.Label(b, text="—", bg=DARK, fg=col, font=("Georgia", 13, "bold")); l.pack(); setattr(self, attr, l)
        wb = self.lf(self.F["📊 Report"], "Worker Performance", padx=10, pady=8); wb.pack(fill="both", expand=True, padx=16, pady=8)
        cols = ("Worker", "Section", "Served", "Revenue ($)", "Cost ($)", "Net ($)")
        self.wt = ttk.Treeview(wb, columns=cols, show="headings", height=6); self.wt.pack(fill="both", expand=True)
        for c in cols: self.wt.heading(c, text=c); self.wt.column(c, width=135, anchor="center", stretch=True)
        self.wt.tag_configure("g", background="#0D1A2E"); self.wt.tag_configure("l", background="#1A0D2E")

    def refresh_report(self):
        """ Tallies business parameters mapping overheads vs intake metrics. """
        rev = sum(c.price for c in self.done); srv = len(self.done)
        self.rp_ent.config(text=str(self.q.total))
        self.rp_m.config(text=str(self.q.male_total)); self.rp_f.config(text=str(self.q.female_total))
        self.rp_srv.config(text=str(srv)); self.rp_wait.config(text=str(self.q.count))
        self.rp_rev.config(text=f"${rev:.2f}")
        self.rp_mtd_srv.config(text=str(self.mtd_srv + srv)); self.rp_mtd_rev.config(text=f"${self.mtd_rev + rev:.2f}")
        for r in self.wt.get_children(): self.wt.delete(r)
        for w in ALL_W:
            wc = [c for c in self.done if c.served_by == w]; wr = sum(c.price for c in wc)
            icon = "♂ Gents" if w in G_WORKERS else "♀ Ladies"
            self.wt.insert("", "end", values=(w, icon, len(wc), f"${wr:.2f}", f"${SALARY}", f"${wr - SALARY:.2f}"), tags=("g" if w in G_WORKERS else "l",))

    def _seed(self):
        """ Pre-populates startup mock queue nodes. """
        for nm, t, g in [("Ali", "Haircut + Beard", "Male"), ("Zainab", "Facial & Massage", "Female"), ("Hamza", "Shave", "Male"), ("Ayesha", "Hair Color", "Female"), ("Bilal", "Haircut + Beard", "Male")]:
            self.q.enqueue(nm, t, g)
        self.refresh_table()

    def _tick(self):
        self.canvas_bg.itemconfig(self.clk_id, text=datetime.datetime.now().strftime("%I:%M:%S %p")); self.win.after(1000, self._tick)

    def _animate(self):
        """ Handles cyclic trigonometric UI pulse glowing parameters. """
        ph = getattr(self, "_ph", 0) + 0.06; self._ph = ph
        r = int(200 + 55 * math.sin(ph)); g2 = int(160 + 55 * math.sin(ph + 1))
        self.canvas_bg.itemconfig(self.clk_id, fill=f"#{min(r, 255):02x}{min(g2, 255):02x}{20:02x}")
        self.canvas_bg.delete("shimmer")
        sx = int((ph * 60) % 1100)
        self.canvas_bg.create_rectangle(sx, 63, sx + 120, 65, fill="#FFF0A0", outline="", tags="shimmer")
        self.win.after(60, self._animate)

    def _auto_entry(self):
        """ Generates random traffic simulation batches. """
        if self.active:
            for _ in range(random.randint(4, 6)):
                if self.q.count >= MAX_Q: break
                g = random.choice(["Male", "Female"])
                self.q.enqueue(random.choice(M_POOL if g == "Male" else F_POOL), random.choice(M_SVC if g == "Male" else F_SVC), g)
            self.refresh_table()
        self.win.after(8000, self._auto_entry)

    def _serve_loop(self):
        """ Core simulation engine managing active clock ticks per server slot allocation. """
        if self.active:
            for slot in self.slots:
                if not slot["busy"]:
                    c = self.q.dequeue_gender(slot["gender"])
                    if c: slot["busy"] = True; slot["cust"] = c; slot["t"] = 15; c.served_by = slot["wname"]; self.refresh_table()
            for i, slot in enumerate(self.slots):
                if slot["busy"]:
                    slot["t"] -= 1; pct = ((15 - slot["t"]) / 15) * 100
                    self.slot_frames[i]["pb"]["value"] = pct
                    g_icon = "♂" if slot["gender"] == "Male" else "♀"
                    self.slot_frames[i]["lbl"].config(text=f"🟡 {g_icon} {slot['cust'].name} | {slot['cust'].task} | {slot['t']}s", fg=ACCENT)
                    if slot["t"] <= 0:
                        slot["cust"].departure = datetime.datetime.now().strftime("%I:%M:%S %p")
                        self.done.append(slot["cust"]); slot["busy"] = False; slot["cust"] = None
                        self.slot_frames[i]["pb"]["value"] = 0; self.slot_frames[i]["lbl"].config(text="⬜ Idle", fg=FG2)
                        self.refresh_table()
        self.win.after(1000, self._serve_loop)

    def refresh_table(self):
        """ Synchronizes dataset records directly across treeview UI matrices. """
        for r in self.tree.get_children(): self.tree.delete(r)
        i = 1; cur = self.q.head
        while cur:
            tag = "m" if cur.gender == "Male" else "f"
            # Active/pending customers remain highlighted with gender color codes
            self.tree.insert("", "end", values=(i, cur.name, cur.gender, cur.task, f"${cur.price}", cur.arrival, "Queued"), tags=(tag,))
            cur = cur.next; i += 1
        for c in self.done:
            # Done/Served customers are completely unhighlighted here using 'done_row' tag
            self.tree.insert("", "end", values=("✓", c.name, c.gender, c.task, f"${c.price}", c.arrival, c.served_by), tags=("done_row",))
            
        mw = sum(1 for c in self._qiter("Male")); fw = sum(1 for c in self._qiter("Female"))
        self.qlbl.config(text=f"Waiting: {self.q.count}/{MAX_Q}  |  Served: {len(self.done)}")
        self.gcount.config(text=f"♂ Gents waiting: {mw}"); self.lcount.config(text=f"♀ Ladies waiting: {fw}")
        try:
            self.cs_m.config(text=str(self.q.male_total)); self.cs_f.config(text=str(self.q.female_total))
            self.cs_q.config(text=str(self.q.count)); self.cs_s.config(text=str(len(self.done)))
        except: pass
        self.refresh_report(); self._refresh_hist()

    def _qiter(self, gender):
        c = self.q.head
        while c:
            if c.gender == gender: yield c
            c = c.next

    def _refresh_hist(self):
        for r in self.hist.get_children(): self.hist.delete(r)
        for c in self.done:
            tag = "m" if c.gender == "Male" else "f"
            self.hist.insert("", "end", values=(c.name, c.gender, c.task, f"${c.price}", c.served_by, "✅ Done"), tags=(tag,))

    def end_day(self):
        if not self.active: return
        self.active = False; rev = sum(c.price for c in self.done)
        self.mtd_rev += rev; self.mtd_srv += len(self.done); self.refresh_report()
        messagebox.showinfo("Day Complete", f"✅ Day Ended!\nServed: {len(self.done)}\nRevenue: ${rev:.2f}\nMTD: ${self.mtd_rev:.2f}")
        self.nb.select(self.F["📊 Report"])

    def close(self):
        if messagebox.askyesno("Exit", "Close Aurelia Salon?"): self.win.destroy()

if __name__ == "__main__":
    w = tk.Tk(); SalonApp(w); w.mainloop()