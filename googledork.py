import tkinter as tk
from tkinter import ttk
import webbrowser
import urllib.parse

# ------------------ COLORS ------------------
BG_COLOR = "#f8f9fc"
CARD_COLOR = "#ffffff"
TEXT_COLOR = "#2d3748"
ACCENT_COLOR = "#4a90e2"
PREVIEW_BG = "#eef2ff"
BORDER_COLOR = "#e2e8f0"

# ------------------ TOOLTIP CLASS ------------------
class ToolTip:
    def __init__(self, widget, text):
        self.widget = widget
        self.text = text
        self.tip = None
        self.widget.bind("<Enter>", self.show)
        self.widget.bind("<Leave>", self.hide)

    def show(self, event=None):
        if self.tip:
            return
        x = self.widget.winfo_rootx() + 25
        y = self.widget.winfo_rooty() + 25
        self.tip = tk.Toplevel(self.widget)
        self.tip.wm_overrideredirect(True)
        self.tip.wm_geometry(f"+{x}+{y}")
        label = tk.Label(self.tip, text=self.text, justify="left",
                         bg="#ffffe0", fg="#000000", padx=10, pady=8,
                         relief="solid", borderwidth=1, font=("Segoe UI", 9),
                         wraplength=300)
        label.pack()

    def hide(self, event=None):
        if self.tip:
            self.tip.destroy()
            self.tip = None

# ------------------ EXPLANATIONS ------------------
EXPLANATIONS = {
    "site:": "Search only on a specific website.\nExample: site:tesla.com → only results from tesla.com",
    "filetype:": "Limit results to specific file types.\nExample: filetype:pdf → only PDFs",
    "ext:": "Same as filetype: (alternative syntax).\nExample: ext:xlsx → Excel files",
    "intitle:": "Page title must contain this word/phrase.\nExample: intitle:\"admin login\"",
    "inurl:": "URL must contain this text.\nExample: inurl:login.php",
    "intext:": "Page body must contain this text.\nExample: intext:\"powered by\"",
    "Exact phrase:": "Matches exact phrase in quotes.\nExample: \"secret credentials\"",
    "Exclude:": "Exclude pages with this term.\nExample: -wordpress",
    "OR term:": "Match either term (OR must be uppercase).\nExample: login OR signup",
    "Custom terms:": "Add any extra keywords or operators.\nExamples: 100..500, word AROUND(10) another",
    "cache:": "Show Google's cached version of a page.\nExample: cache:example.com",
    "related:": "Find sites similar to this one.\nExample: related:tesla.com",
    "link:": "Pages linking to this URL (limited now).\nExample: link:example.com",
    "info:": "Google's info about a URL.\nExample: info:example.com",
    "source:": "News from specific source.\nExample: source:nytimes",
    "before:": "Results published before this date.\nFormat: YYYY-MM-DD",
    "after:": "Results published after this date.\nFormat: YYYY-MM-DD",
    "allintitle:": "All words must appear in the page title.",
    "allinurl:": "All words must appear in the URL.",
    "allintext:": "All words must appear in the body text.",
    "inanchor:": "Anchor text of links must contain this.",
    "allinanchor:": "All words in link anchor text.",
}

# ------------------ FUNCTIONS ------------------
def build_query():
    dorks = []

    def add(k, v):
        if v.get().strip():
            dorks.append(f"{k}:{v.get().strip()}")

    add("site", site)
    add("filetype", filetype)
    add("ext", ext)
    add("intitle", intitle)
    add("inurl", inurl)
    add("intext", intext)
    add("cache", cache)
    add("related", related)
    add("link", link)
    add("info", info)
    add("source", source_var)

    if before.get().strip():
        dorks.append(f"before:{before.get().strip()}")
    if after.get().strip():
        dorks.append(f"after:{after.get().strip()}")

    if exact.get().strip():
        dorks.append(f"\"{exact.get().strip()}\"")

    if exclude.get().strip():
        dorks.append(f"-{exclude.get().strip()}")

    if or_term.get().strip():
        dorks.append(f"OR {or_term.get().strip()}")

    if custom.get().strip():
        dorks.append(custom.get().strip())

    if adv_enabled.get():
        add("allintitle", allintitle)
        add("allinurl", allinurl)
        add("allintext", allintext)
        add("inanchor", inanchor)
        add("allinanchor", allinanchor)

    return " ".join(dorks).strip()

def open_search():
    query = build_query()
    if not query:
        return
    url = "https://www.google.com/search?q=" + urllib.parse.quote(query)
    webbrowser.open(url)

def copy_query():
    query = build_query()
    if query:
        root.clipboard_clear()
        root.clipboard_append(query)
        root.update()
        copy_btn.config(text="✓ Copied!")
        root.after(2000, lambda: copy_btn.config(text="📋 Copy Query"))

def clear_all():
    for var in all_vars:
        var.set("")
    update_query_label()

def toggle_adv():
    if adv_enabled.get():
        adv_frame.pack(fill="both", expand=True, pady=12, padx=25)
    else:
        adv_frame.pack_forget()
    canvas.configure(scrollregion=canvas.bbox("all"))

# ------------------ UI SETUP ------------------
root = tk.Tk()
root.title("Dork Tool Pro")
root.geometry("100x400")  # Wider for horizontal layout
root.minsize(830, 700)
root.configure(bg=BG_COLOR)
root.resizable(True, True)

# Scrollable canvas
canvas = tk.Canvas(root, bg=BG_COLOR, highlightthickness=0)
scrollbar = ttk.Scrollbar(root, orient="vertical", command=canvas.yview)
canvas.configure(yscrollcommand=scrollbar.set)

scrollbar.pack(side="right", fill="y")
canvas.pack(side="left", fill="both", expand=True)

main_frame = tk.Frame(canvas, bg=BG_COLOR)
canvas.create_window((0, 0), window=main_frame, anchor="nw")

def on_configure(event):
    canvas.configure(scrollregion=canvas.bbox("all"))
main_frame.bind("<Configure>", on_configure)

# Mouse wheel
def on_mousewheel(event):
    canvas.yview_scroll(-1 * (event.delta // 120), "units")
canvas.bind_all("<MouseWheel>", on_mousewheel)
canvas.bind_all("<Button-4>", lambda e: canvas.yview_scroll(-1, "units"))
canvas.bind_all("<Button-5>", lambda e: canvas.yview_scroll(1, "units"))

# ------------------ GRID ROW HELPERS ------------------
def create_row(container, label_text, var):
    lbl = tk.Label(container, text=label_text, width=16, anchor="w", bg=CARD_COLOR, fg=TEXT_COLOR, font=("Segoe UI", 10))
    lbl.grid(row=container.grid_size()[1], column=0, sticky="w", padx=(18,5), pady=4)

    qmark = tk.Label(container, text=" ?", fg="#2563eb", font=("Segoe UI", 11, "bold"), bg=CARD_COLOR, cursor="hand2")
    qmark.grid(row=container.grid_size()[1]-1, column=1, padx=(0,12))
    ToolTip(qmark, EXPLANATIONS.get(label_text, "No description available."))

    entry = tk.Entry(container, textvariable=var, font=("Consolas", 10), relief="solid", bd=1)
    entry.grid(row=container.grid_size()[1]-1, column=2, sticky="ew", padx=(0,18), pady=4)

    container.grid_columnconfigure(2, weight=1)

# ------------------ CARD WITH GRID ------------------
def card(title):
    frame = tk.Frame(main_frame, bg=CARD_COLOR, relief="solid", bd=1, highlightbackground=BORDER_COLOR)
    frame.pack(fill="x", padx=25, pady=12)
    tk.Label(frame, text=title, font=("Segoe UI", 12, "bold"), bg=CARD_COLOR, fg=TEXT_COLOR).pack(anchor="w", padx=18, pady=(12,8))
    return frame

# ------------------ VARIABLES ------------------
site = tk.StringVar()
filetype = tk.StringVar()
ext = tk.StringVar()
intitle = tk.StringVar()
inurl = tk.StringVar()
intext = tk.StringVar()
exact = tk.StringVar()
exclude = tk.StringVar()
or_term = tk.StringVar()
custom = tk.StringVar()
cache = tk.StringVar()
related = tk.StringVar()
link = tk.StringVar()
info = tk.StringVar()
source_var = tk.StringVar()
before = tk.StringVar()
after = tk.StringVar()

adv_enabled = tk.BooleanVar(value=False)
allintitle = tk.StringVar()
allinurl = tk.StringVar()
allintext = tk.StringVar()
inanchor = tk.StringVar()
allinanchor = tk.StringVar()

all_vars = [site, filetype, ext, intitle, inurl, intext, exact, exclude, or_term, custom,
            cache, related, link, info, source_var, before, after,
            allintitle, allinurl, allintext, inanchor, allinanchor]

# ------------------ HORIZONTAL LAYOUT: TWO COLUMNS ------------------
columns_frame = tk.Frame(main_frame, bg=BG_COLOR)
columns_frame.pack(fill="both", expand=True, padx=25, pady=10)

left_column = card("Core & Common Dorks")
left_column.grid_columnconfigure(2, weight=1)

right_column = card("Special & Advanced Operators")
right_column.grid_columnconfigure(2, weight=1)

# Pack columns side by side
left_column = tk.Frame(columns_frame, bg=CARD_COLOR, relief="solid", bd=1, highlightbackground=BORDER_COLOR)
left_column.pack(side="left", fill="both", expand=True, padx=(0,12))

tk.Label(left_column, text="Core & Common Dorks", font=("Segoe UI", 12, "bold"), bg=CARD_COLOR, fg=TEXT_COLOR).pack(anchor="w", padx=18, pady=(12,8))

right_column = tk.Frame(columns_frame, bg=CARD_COLOR, relief="solid", bd=1, highlightbackground=BORDER_COLOR)
right_column.pack(side="right", fill="both", expand=True, padx=(12,0))

tk.Label(right_column, text="Special & Advanced Operators", font=("Segoe UI", 12, "bold"), bg=CARD_COLOR, fg=TEXT_COLOR).pack(anchor="w", padx=18, pady=(12,8))

# Left Column - Core Dorks (2 per row where possible)
left_grid = tk.Frame(left_column, bg=CARD_COLOR)
left_grid.pack(fill="both", expand=True, padx=18, pady=8)

create_row(left_grid, "site:", site)
create_row(left_grid, "filetype:", filetype)
create_row(left_grid, "ext:", ext)
create_row(left_grid, "intitle:", intitle)
create_row(left_grid, "inurl:", inurl)
create_row(left_grid, "intext:", intext)
create_row(left_grid, "Exact phrase:", exact)
create_row(left_grid, "Exclude:", exclude)
create_row(left_grid, "OR term:", or_term)
create_row(left_grid, "Custom terms:", custom)
create_row(left_grid, "source:", source_var)

# Right Column - Special + Advanced
right_grid = tk.Frame(right_column, bg=CARD_COLOR)
right_grid.pack(fill="both", expand=True, padx=18, pady=8)

create_row(right_grid, "cache:", cache)
create_row(right_grid, "related:", related)
create_row(right_grid, "link:", link)
create_row(right_grid, "info:", info)
create_row(right_grid, "before:", before)
create_row(right_grid, "after:", after)

# Advanced toggle
tk.Checkbutton(main_frame, text="Show Advanced Operators", variable=adv_enabled, command=toggle_adv,
               bg=BG_COLOR, fg=TEXT_COLOR, font=("Segoe UI", 10), selectcolor=CARD_COLOR).pack(anchor="w", padx=30, pady=8)

adv_frame = tk.Frame(main_frame, bg=CARD_COLOR, relief="solid", bd=1, highlightbackground=BORDER_COLOR)
tk.Label(adv_frame, text="Advanced Operators", font=("Segoe UI", 12, "bold"), bg=CARD_COLOR, fg=TEXT_COLOR).pack(anchor="w", padx=18, pady=(12,8))
adv_grid = tk.Frame(adv_frame, bg=CARD_COLOR)
adv_grid.pack(fill="both", expand=True, padx=18, pady=8)

create_row(adv_grid, "allintitle:", allintitle)
create_row(adv_grid, "allinurl:", allinurl)
create_row(adv_grid, "allintext:", allintext)
create_row(adv_grid, "inanchor:", inanchor)
create_row(adv_grid, "allinanchor:", allinanchor)

adv_frame.pack(fill="x", padx=25, pady=12)
adv_frame.pack_forget()  # Hidden by default

# ------------------ QUERY PREVIEW ------------------
preview_card = tk.Frame(main_frame, bg=PREVIEW_BG, relief="solid", bd=1)
preview_card.pack(fill="x", padx=25, pady=15)

tk.Label(preview_card, text="Live Query Preview", font=("Segoe UI", 12, "bold"), bg=PREVIEW_BG, fg=TEXT_COLOR).pack(anchor="w", padx=18, pady=(12,6))

query_label = tk.Label(preview_card, text="(Start typing to build your dork query)", font=("Consolas", 11),
                       bg=PREVIEW_BG, fg="#1e40af", anchor="w", justify="left", wraplength=1000)
query_label.pack(anchor="w", padx=18, pady=(0,12))

def update_query_label(*args):
    query = build_query()
    if query:
        query_label.config(text=query)
    else:
        query_label.config(text="(Start typing to build your dork query)")

for v in all_vars:
    v.trace("w", update_query_label)
update_query_label()

# ------------------ ACTION BUTTONS ------------------
actions = tk.Frame(main_frame, bg=BG_COLOR)
actions.pack(fill="x", padx=25, pady=20)

search_btn = tk.Button(actions, text="🔍 SEARCH on Google", command=open_search,
                       font=("Segoe UI", 13, "bold"), bg=ACCENT_COLOR, fg="white", height=2, relief="flat")
search_btn.pack(side="left", expand=True, fill="x", padx=(0,8))

copy_btn = tk.Button(actions, text="📋 Copy Query", command=copy_query,
                     font=("Segoe UI", 11), bg="#4c1d95", fg="white", height=2, width=18, relief="flat")
copy_btn.pack(side="left", padx=4)

clear_btn = tk.Button(actions, text="🗑️ Clear All", command=clear_all,
                      font=("Segoe UI", 11), bg="#dc2626", fg="white", height=2, width=15, relief="flat")
clear_btn.pack(side="left", padx=4)

root.mainloop()