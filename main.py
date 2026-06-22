"""
CineSuggest - A Movie Recommendation Desktop App
--------------------------------------------------
Built with Python + Tkinter.

This app lets a user:
- Browse movie recommendations based on Genre + Mood + Rating
- Search movies by name
- Filter movies by Genre / Language / Rating
- Add movies to Favorites and Watchlist (saved locally as JSON)
- See Recently Viewed movies and Recommendation History
- View simple Statistics
- Get a Random Movie suggestion
- Browse Top Rated and Trending sections

The code is organized into simple functions/methods and is commented
throughout so beginners can follow the logic easily.
"""

import json
import os
import random
import tkinter as tk
from tkinter import ttk, messagebox

# ---------------------------------------------------------------------------
# FILE PATHS - everything is stored next to this script
# ---------------------------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MOVIES_FILE = os.path.join(BASE_DIR, "movies.json")
FAVORITES_FILE = os.path.join(BASE_DIR, "favorites.json")
WATCHLIST_FILE = os.path.join(BASE_DIR, "watchlist.json")
HISTORY_FILE = os.path.join(BASE_DIR, "history.json")

# ---------------------------------------------------------------------------
# COLOR PALETTE (only Black, White, Grey, Dark Red are used - dark mode)
# ---------------------------------------------------------------------------
COLOR_BG = "#121212"          # main background (near black)
COLOR_CARD = "#1e1e1e"        # card background (dark grey)
COLOR_CARD_HOVER = "#262626"  # card hover background (lighter grey)
COLOR_SIDEBAR = "#1a1a1a"     # sidebar background
COLOR_TEXT = "#f2f2f2"        # main text (white)
COLOR_SUBTEXT = "#a6a6a6"     # secondary text (light grey)
COLOR_ACCENT = "#8b1e1e"      # dark red accent
COLOR_ACCENT_HOVER = "#a92626"  # lighter dark red for hover
COLOR_BORDER = "#2c2c2c"      # subtle border grey

FONT_TITLE = ("Segoe UI", 22, "bold")
FONT_HEADING = ("Segoe UI", 14, "bold")
FONT_NORMAL = ("Segoe UI", 10)
FONT_SMALL = ("Segoe UI", 9)


# ---------------------------------------------------------------------------
# JSON HELPER FUNCTIONS - simple load/save with safe defaults
# ---------------------------------------------------------------------------
def load_json(path, default):
    """Load JSON data from a file. If missing/corrupt, return default."""
    if not os.path.exists(path):
        return default
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        return default


def save_json(path, data):
    """Save data to a JSON file with nice formatting."""
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


# ---------------------------------------------------------------------------
# HOVER BUTTON HELPER - a simple flat button with smooth hover color change
# ---------------------------------------------------------------------------
def make_hover_button(parent, text, command, bg=COLOR_ACCENT, hover_bg=COLOR_ACCENT_HOVER,
                       fg=COLOR_TEXT, font=FONT_NORMAL, padx=14, pady=8):
    """Create a flat tk.Button that changes color smoothly on hover."""
    btn = tk.Button(
        parent, text=text, command=command, bg=bg, fg=fg, font=font,
        activebackground=hover_bg, activeforeground=fg, relief="flat",
        bd=0, padx=padx, pady=pady, cursor="hand2"
    )

    def on_enter(_e):
        btn.config(bg=hover_bg)

    def on_leave(_e):
        btn.config(bg=bg)

    btn.bind("<Enter>", on_enter)
    btn.bind("<Leave>", on_leave)
    return btn


class CineSuggestApp:
    """Main application class for CineSuggest."""

    def __init__(self, root):
        self.root = root
        self.root.title("CineSuggest 🎬 - Movie Recommendation App")
        self.root.geometry("1100x680")
        self.root.minsize(900, 560)
        self.root.configure(bg=COLOR_BG)

        # ---- Load all data from disk ----
        self.movies = load_json(MOVIES_FILE, [])
        self.favorites = load_json(FAVORITES_FILE, [])
        self.watchlist = load_json(WATCHLIST_FILE, [])
        self.history = load_json(HISTORY_FILE, {"recommendation_history": [], "recently_viewed": []})

        # ---- Build the static layout (sidebar + main content area) ----
        self.build_layout()

        # ---- Show the Home page by default ----
        self.show_home()

    # ------------------------------------------------------------------
    # LAYOUT BUILDING
    # ------------------------------------------------------------------
    def build_layout(self):
        """Create the sidebar (navigation) and the main scrollable content area."""

        # --- Sidebar (left navigation) ---
        self.sidebar = tk.Frame(self.root, bg=COLOR_SIDEBAR, width=210)
        self.sidebar.pack(side="left", fill="y")

        tk.Label(self.sidebar, text="🎬 CineSuggest", bg=COLOR_SIDEBAR, fg=COLOR_ACCENT,
                  font=("Segoe UI", 16, "bold")).pack(pady=(20, 25), padx=15, anchor="w")

        nav_items = [
            ("🏠  Home", self.show_home),
            ("🔥  Trending", self.show_trending),
            ("⭐  Top Rated", self.show_top_rated),
            ("❤  Favorites", self.show_favorites),
            ("🕘  Watchlist", self.show_watchlist),
            ("👁  Recently Viewed", self.show_recently_viewed),
            ("📜  Recommend History", self.show_history),
            ("📊  Statistics", self.show_statistics),
        ]
        for label, cmd in nav_items:
            b = tk.Button(
                self.sidebar, text=label, command=cmd, anchor="w",
                bg=COLOR_SIDEBAR, fg=COLOR_TEXT, font=FONT_NORMAL,
                activebackground=COLOR_CARD_HOVER, activeforeground=COLOR_TEXT,
                relief="flat", bd=0, padx=15, pady=10, cursor="hand2"
            )
            b.pack(fill="x")
            b.bind("<Enter>", lambda e, btn=b: btn.config(bg=COLOR_CARD_HOVER))
            b.bind("<Leave>", lambda e, btn=b: btn.config(bg=COLOR_SIDEBAR))

        # Random movie button at the bottom of the sidebar
        random_btn = make_hover_button(self.sidebar, "🎲 Surprise Me!", self.random_movie)
        random_btn.pack(side="bottom", fill="x", padx=15, pady=20)

        # --- Right side container (header + scrollable content) ---
        right_container = tk.Frame(self.root, bg=COLOR_BG)
        right_container.pack(side="right", fill="both", expand=True)

        # Header with search bar, genre dropdown, mood selector
        self.build_header(right_container)

        # Scrollable canvas area for movie cards
        self.build_scrollable_area(right_container)

    def build_header(self, parent):
        """Build the top header with title, search bar, genre + mood filters."""
        header = tk.Frame(parent, bg=COLOR_BG)
        header.pack(fill="x", padx=20, pady=(20, 10))

        self.page_title = tk.Label(header, text="Discover Movies", bg=COLOR_BG, fg=COLOR_TEXT, font=FONT_TITLE)
        self.page_title.pack(anchor="w")

        controls = tk.Frame(parent, bg=COLOR_BG)
        controls.pack(fill="x", padx=20, pady=(5, 15))

        # Search bar
        search_frame = tk.Frame(controls, bg=COLOR_CARD)
        search_frame.pack(side="left", padx=(0, 10), pady=2)
        self.search_var = tk.StringVar()
        search_entry = tk.Entry(search_frame, textvariable=self.search_var, width=24,
                                 bg=COLOR_CARD, fg=COLOR_TEXT, insertbackground=COLOR_TEXT,
                                 relief="flat", font=FONT_NORMAL)
        search_entry.pack(side="left", padx=10, pady=8)
        search_entry.insert(0, "")
        search_entry.bind("<Return>", lambda e: self.search_movies())
        make_hover_button(search_frame, "Search", self.search_movies, padx=10, pady=8).pack(side="left", padx=(0, 6))

        # Genre dropdown
        genres = ["All Genres"] + sorted({m["genre"] for m in self.movies})
        self.genre_var = tk.StringVar(value="All Genres")
        genre_menu = ttk.Combobox(controls, textvariable=self.genre_var, values=genres,
                                    state="readonly", width=14)
        genre_menu.pack(side="left", padx=5)

        # Mood selector
        moods = ["Any Mood", "Happy", "Sad", "Action", "Thriller", "Romantic"]
        self.mood_var = tk.StringVar(value="Any Mood")
        mood_menu = ttk.Combobox(controls, textvariable=self.mood_var, values=moods,
                                   state="readonly", width=14)
        mood_menu.pack(side="left", padx=5)

        # Minimum rating filter
        ratings = ["Any Rating", "6+", "7+", "8+", "9+"]
        self.rating_var = tk.StringVar(value="Any Rating")
        rating_menu = ttk.Combobox(controls, textvariable=self.rating_var, values=ratings,
                                     state="readonly", width=11)
        rating_menu.pack(side="left", padx=5)

        # Language filter
        languages = ["Any Language"] + sorted({m.get("language", "English") for m in self.movies})
        self.lang_var = tk.StringVar(value="Any Language")
        lang_menu = ttk.Combobox(controls, textvariable=self.lang_var, values=languages,
                                   state="readonly", width=13)
        lang_menu.pack(side="left", padx=5)

        make_hover_button(controls, "Recommend", self.recommend_movies).pack(side="left", padx=8)

    def build_scrollable_area(self, parent):
        """Create a canvas + scrollbar so movie cards can scroll vertically."""
        container = tk.Frame(parent, bg=COLOR_BG)
        container.pack(fill="both", expand=True, padx=20, pady=(0, 20))

        self.canvas = tk.Canvas(container, bg=COLOR_BG, highlightthickness=0)
        scrollbar = tk.Scrollbar(container, orient="vertical", command=self.canvas.yview)
        self.cards_frame = tk.Frame(self.canvas, bg=COLOR_BG)

        self.cards_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )
        self.canvas.create_window((0, 0), window=self.cards_frame, anchor="nw", tags="frame")
        self.canvas.configure(yscrollcommand=scrollbar.set)

        self.canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Make the inner frame resize with the window (responsive layout)
        self.canvas.bind("<Configure>", self.on_canvas_resize)
        # Mouse wheel scrolling support
        self.canvas.bind_all("<MouseWheel>", lambda e: self.canvas.yview_scroll(int(-1 * (e.delta / 120)), "units"))

    def on_canvas_resize(self, event):
        """Keep the inner frame width matched to the canvas width (responsive)."""
        self.canvas.itemconfig("frame", width=event.width)
        # Re-render cards so the grid re-wraps to fit the new width
        if hasattr(self, "_last_movie_list"):
            self.render_cards(self._last_movie_list, rewrap_only=True)

    # ------------------------------------------------------------------
    # CARD RENDERING
    # ------------------------------------------------------------------
    def clear_cards(self):
        for widget in self.cards_frame.winfo_children():
            widget.destroy()

    def render_cards(self, movie_list, rewrap_only=False):
        """Display a list of movies as cards in a responsive grid."""
        self._last_movie_list = movie_list
        self.clear_cards()

        if not movie_list:
            tk.Label(self.cards_frame, text="No movies found.", bg=COLOR_BG, fg=COLOR_SUBTEXT,
                      font=FONT_HEADING).pack(pady=40)
            return

        # Figure out how many columns fit based on current canvas width
        canvas_width = self.canvas.winfo_width() or 1000
        card_width = 260
        columns = max(1, canvas_width // card_width)

        for index, movie in enumerate(movie_list):
            row, col = divmod(index, columns)
            card = self.create_movie_card(self.cards_frame, movie)
            card.grid(row=row, column=col, padx=10, pady=10, sticky="nsew")

        for c in range(columns):
            self.cards_frame.grid_columnconfigure(c, weight=1)

    def create_movie_card(self, parent, movie):
        """Build a single movie card widget (title, genre, year, rating, description, buttons)."""
        card = tk.Frame(parent, bg=COLOR_CARD, width=250, height=230,
                          highlightbackground=COLOR_BORDER, highlightthickness=1)
        card.grid_propagate(False)

        def on_enter(_e):
            card.config(bg=COLOR_CARD_HOVER)
            for child in card.winfo_children():
                child.config(bg=COLOR_CARD_HOVER)

        def on_leave(_e):
            card.config(bg=COLOR_CARD)
            for child in card.winfo_children():
                child.config(bg=COLOR_CARD)

        card.bind("<Enter>", on_enter)
        card.bind("<Leave>", on_leave)

        title_lbl = tk.Label(card, text=movie["title"], bg=COLOR_CARD, fg=COLOR_TEXT,
                               font=("Segoe UI", 12, "bold"), wraplength=220, justify="left", anchor="w")
        title_lbl.pack(fill="x", padx=12, pady=(12, 2))

        meta_text = f"{movie['genre']} • {movie['year']} • {movie.get('language', 'English')}"
        meta_lbl = tk.Label(card, text=meta_text, bg=COLOR_CARD, fg=COLOR_SUBTEXT, font=FONT_SMALL, anchor="w")
        meta_lbl.pack(fill="x", padx=12)

        rating_lbl = tk.Label(card, text=f"⭐ {movie['rating']} / 10", bg=COLOR_CARD, fg=COLOR_ACCENT,
                                font=("Segoe UI", 10, "bold"), anchor="w")
        rating_lbl.pack(fill="x", padx=12, pady=(4, 4))

        desc_lbl = tk.Label(card, text=movie["description"], bg=COLOR_CARD, fg=COLOR_SUBTEXT,
                              font=FONT_SMALL, wraplength=220, justify="left", anchor="w", height=3)
        desc_lbl.pack(fill="x", padx=12)

        # Bind clicking on the card (not buttons) to "view details" / recently viewed
        for widget in (card, title_lbl, meta_lbl, desc_lbl):
            widget.bind("<Button-1>", lambda e, m=movie: self.view_movie(m))
            widget.bind("<Enter>", on_enter)
            widget.bind("<Leave>", on_leave)

        # Action buttons row
        btn_row = tk.Frame(card, bg=COLOR_CARD)
        btn_row.pack(fill="x", padx=10, pady=(6, 10), side="bottom")

        fav_text = "♥ Favorited" if self.is_favorite(movie["id"]) else "♡ Favorite"
        fav_btn = make_hover_button(btn_row, fav_text, lambda m=movie: self.toggle_favorite(m),
                                      bg=COLOR_BORDER, hover_bg=COLOR_ACCENT, padx=8, pady=4, font=FONT_SMALL)
        fav_btn.pack(side="left", padx=(0, 6))

        watch_text = "✓ In List" if self.is_in_watchlist(movie["id"]) else "+ Watchlist"
        watch_btn = make_hover_button(btn_row, watch_text, lambda m=movie: self.toggle_watchlist(m),
                                        bg=COLOR_BORDER, hover_bg=COLOR_ACCENT, padx=8, pady=4, font=FONT_SMALL)
        watch_btn.pack(side="left")

        return card

    # ------------------------------------------------------------------
    # PAGE / SECTION HANDLERS
    # ------------------------------------------------------------------
    def set_title(self, text):
        self.page_title.config(text=text)

    def show_home(self):
        """Home page: just show all movies by default."""
        self.set_title("Discover Movies")
        self.render_cards(self.movies)

    def show_trending(self):
        self.set_title("🔥 Trending Movies")
        trending = [m for m in self.movies if m.get("trending")]
        self.render_cards(trending)

    def show_top_rated(self):
        self.set_title("⭐ Top Rated Movies")
        top = sorted(self.movies, key=lambda m: m["rating"], reverse=True)[:10]
        self.render_cards(top)

    def show_favorites(self):
        self.set_title("❤ Your Favorites")
        favs = [m for m in self.movies if m["id"] in self.favorites]
        self.render_cards(favs)

    def show_watchlist(self):
        self.set_title("🕘 Your Watchlist")
        watch = [m for m in self.movies if m["id"] in self.watchlist]
        self.render_cards(watch)

    def show_recently_viewed(self):
        self.set_title("👁 Recently Viewed")
        recent_ids = self.history.get("recently_viewed", [])
        # Keep most recent first, avoid duplicates
        seen = []
        for mid in reversed(recent_ids):
            if mid not in seen:
                seen.append(mid)
        recent_movies = [m for mid in seen for m in self.movies if m["id"] == mid]
        self.render_cards(recent_movies)

    def show_history(self):
        """Show the recommendation history as a simple text list instead of cards."""
        self.set_title("📜 Recommendation History")
        self.clear_cards()
        entries = self.history.get("recommendation_history", [])
        if not entries:
            tk.Label(self.cards_frame, text="No recommendation history yet.", bg=COLOR_BG,
                      fg=COLOR_SUBTEXT, font=FONT_HEADING).pack(pady=40)
            return
        for entry in reversed(entries[-25:]):  # show last 25, newest first
            row = tk.Frame(self.cards_frame, bg=COLOR_CARD, highlightbackground=COLOR_BORDER,
                             highlightthickness=1)
            row.pack(fill="x", padx=5, pady=5)
            text = (f"Genre: {entry['genre']}  |  Mood: {entry['mood']}  |  "
                    f"Min Rating: {entry['min_rating']}  →  {entry['result_count']} result(s)")
            tk.Label(row, text=text, bg=COLOR_CARD, fg=COLOR_TEXT, font=FONT_NORMAL,
                      anchor="w").pack(fill="x", padx=12, pady=8)

    def show_statistics(self):
        """Show simple usage statistics."""
        self.set_title("📊 Statistics")
        self.clear_cards()

        stats = [
            ("Total Movies", len(self.movies)),
            ("Favorite Movies", len(self.favorites)),
            ("Watchlist Movies", len(self.watchlist)),
            ("Recommendations Made", len(self.history.get("recommendation_history", []))),
            ("Movies Viewed", len(set(self.history.get("recently_viewed", [])))),
        ]
        for label, value in stats:
            row = tk.Frame(self.cards_frame, bg=COLOR_CARD, highlightbackground=COLOR_BORDER,
                             highlightthickness=1)
            row.pack(fill="x", padx=5, pady=6)
            tk.Label(row, text=label, bg=COLOR_CARD, fg=COLOR_SUBTEXT, font=FONT_NORMAL,
                      anchor="w").pack(side="left", padx=15, pady=12)
            tk.Label(row, text=str(value), bg=COLOR_CARD, fg=COLOR_ACCENT,
                      font=("Segoe UI", 14, "bold")).pack(side="right", padx=15)

    # ------------------------------------------------------------------
    # CORE FEATURES: recommend, search, filter, random
    # ------------------------------------------------------------------
    def recommend_movies(self):
        """Recommend movies based on Genre + Mood + Min Rating selected in the header."""
        genre = self.genre_var.get()
        mood = self.mood_var.get()
        rating_choice = self.rating_var.get()
        min_rating = 0.0
        if rating_choice != "Any Rating":
            min_rating = float(rating_choice.replace("+", ""))

        results = []
        for m in self.movies:
            if genre != "All Genres" and m["genre"] != genre:
                continue
            if mood != "Any Mood" and m["mood"] != mood:
                continue
            if m["rating"] < min_rating:
                continue
            results.append(m)

        # Sort by rating (best matches first) and show at least 5 if possible
        results = sorted(results, key=lambda m: m["rating"], reverse=True)

        # If too few matches, top up with other movies sharing the same mood or genre
        if len(results) < 5:
            backup_pool = [m for m in self.movies if m not in results]
            backup_pool = sorted(backup_pool, key=lambda m: m["rating"], reverse=True)
            for m in backup_pool:
                if len(results) >= 5:
                    break
                results.append(m)

        self.set_title("🎯 Recommended For You")
        self.render_cards(results)

        # Save this search into recommendation history
        self.history.setdefault("recommendation_history", []).append({
            "genre": genre, "mood": mood, "min_rating": min_rating, "result_count": len(results)
        })
        save_json(HISTORY_FILE, self.history)

    def search_movies(self):
        """Search movies by (partial, case-insensitive) name."""
        query = self.search_var.get().strip().lower()
        if not query:
            messagebox.showinfo("Search", "Please type a movie name to search.")
            return
        results = [m for m in self.movies if query in m["title"].lower()]
        self.set_title(f"🔍 Search Results for '{query}'")
        self.render_cards(results)

    def filter_movies(self):
        """Filter movies using Genre, Language, and Rating dropdowns (without mood)."""
        genre = self.genre_var.get()
        language = self.lang_var.get()
        rating_choice = self.rating_var.get()
        min_rating = 0.0
        if rating_choice != "Any Rating":
            min_rating = float(rating_choice.replace("+", ""))

        results = [
            m for m in self.movies
            if (genre == "All Genres" or m["genre"] == genre)
            and (language == "Any Language" or m.get("language", "English") == language)
            and m["rating"] >= min_rating
        ]
        self.set_title("🧰 Filtered Movies")
        self.render_cards(results)

    def random_movie(self):
        """Pick one random movie and show it as a single highlighted card."""
        movie = random.choice(self.movies)
        self.set_title("🎲 Random Pick For You")
        self.render_cards([movie])
        self.view_movie(movie)

    # ------------------------------------------------------------------
    # FAVORITES / WATCHLIST / RECENTLY VIEWED HELPERS
    # ------------------------------------------------------------------
    def is_favorite(self, movie_id):
        return movie_id in self.favorites

    def is_in_watchlist(self, movie_id):
        return movie_id in self.watchlist

    def toggle_favorite(self, movie):
        """Add or remove a movie from favorites, then save to disk and refresh."""
        if movie["id"] in self.favorites:
            self.favorites.remove(movie["id"])
        else:
            self.favorites.append(movie["id"])
        save_json(FAVORITES_FILE, self.favorites)
        # Refresh whatever list is currently shown so button labels update
        self.render_cards(self._last_movie_list)

    def toggle_watchlist(self, movie):
        """Add or remove a movie from the watchlist, then save to disk and refresh."""
        if movie["id"] in self.watchlist:
            self.watchlist.remove(movie["id"])
        else:
            self.watchlist.append(movie["id"])
        save_json(WATCHLIST_FILE, self.watchlist)
        self.render_cards(self._last_movie_list)

    def view_movie(self, movie):
        """Called whenever a user clicks a movie card - shows details + logs to recently viewed."""
        self.history.setdefault("recently_viewed", []).append(movie["id"])
        # Keep the recently viewed log from growing forever
        self.history["recently_viewed"] = self.history["recently_viewed"][-100:]
        save_json(HISTORY_FILE, self.history)
        self.show_movie_details(movie)

    def show_movie_details(self, movie):
        """Pop up a small detail window with full movie info."""
        win = tk.Toplevel(self.root)
        win.title(movie["title"])
        win.configure(bg=COLOR_BG)
        win.geometry("420x320")

        tk.Label(win, text=movie["title"], bg=COLOR_BG, fg=COLOR_TEXT,
                  font=("Segoe UI", 16, "bold"), wraplength=380).pack(pady=(20, 5), padx=20, anchor="w")
        tk.Label(win, text=f"Genre: {movie['genre']}   |   Year: {movie['year']}",
                  bg=COLOR_BG, fg=COLOR_SUBTEXT, font=FONT_NORMAL).pack(padx=20, anchor="w")
        tk.Label(win, text=f"Mood: {movie['mood']}   |   Language: {movie.get('language', 'English')}",
                  bg=COLOR_BG, fg=COLOR_SUBTEXT, font=FONT_NORMAL).pack(padx=20, anchor="w", pady=(2, 8))
        tk.Label(win, text=f"⭐ Rating: {movie['rating']} / 10", bg=COLOR_BG, fg=COLOR_ACCENT,
                  font=("Segoe UI", 12, "bold")).pack(padx=20, anchor="w")
        tk.Label(win, text=movie["description"], bg=COLOR_BG, fg=COLOR_TEXT, font=FONT_NORMAL,
                  wraplength=380, justify="left").pack(padx=20, pady=15, anchor="w")

        make_hover_button(win, "Close", win.destroy).pack(pady=10)


# ---------------------------------------------------------------------------
# ENTRY POINT
# ---------------------------------------------------------------------------
def main():
    root = tk.Tk()

    # Style the ttk Combobox widgets to fit the dark theme as closely as possible
    style = ttk.Style()
    style.theme_use("default")
    style.configure("TCombobox", fieldbackground=COLOR_CARD, background=COLOR_CARD,
                     foreground=COLOR_TEXT, arrowcolor=COLOR_TEXT)

    app = CineSuggestApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
