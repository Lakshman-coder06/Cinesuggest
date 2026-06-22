# CineSuggest 🎬

A simple, beginner-friendly desktop movie recommendation app built with Python + Tkinter.

## How to run

```
cd movie_app
python main.py
```

(Tkinter comes bundled with most Python installations — no extra install needed.)

## File Structure

```
movie_app/
│── main.py          # All app logic + UI (commented for beginners)
│── movies.json       # Database of 32 sample movies
│── favorites.json    # Saved favorite movies (auto-updated)
│── watchlist.json     # Saved watchlist movies (auto-updated)
│── history.json       # Recommendation history + recently viewed (auto-updated)
│── assets/            # Reserved folder for icons/images
```

## Features

- Home page with search bar, genre dropdown, and mood selector
- Recommendation engine based on Genre + Mood + Minimum Rating
- Search by movie name
- Filter by Genre / Language / Rating
- Favorites system (saved to favorites.json)
- Watchlist (add/remove, saved to watchlist.json)
- Recently Viewed tracking
- Recommendation History log
- Dark mode (default look — black/white/grey/dark red only)
- Statistics page (total movies, favorites, watchlist counts, etc.)
- "Surprise Me!" random movie button
- Top Rated and Trending sections
- Responsive window resizing with a scrollable card grid
- Smooth hover effects on buttons and cards

## Notes for beginners

Open `main.py` — it's organized into clearly named, commented functions:
- `load_json` / `save_json` — read & write the local JSON files
- `build_layout`, `build_header`, `build_scrollable_area` — set up the UI
- `render_cards`, `create_movie_card` — draw movie cards on screen
- `recommend_movies`, `search_movies`, `filter_movies`, `random_movie` — core logic
- `toggle_favorite`, `toggle_watchlist`, `view_movie` — saving user actions to JSON
