"""
movie_manager_gui.py

Movie Manager (GUI) — proyek UAS OOP
Fitur:
 - Tambah / Edit / Hapus film
 - Rating (1-5) untuk tiap film
 - Cari (judul, genre, tahun)
 - Rekomendasi acak berdasarkan genre
 - Statistik (total, per-genre, top-rated)
 - Simpan / load data ke file JSON (movies.json)
 - Export laporan sederhana (text) untuk lampiran
 - Interface GUI menggunakan tkinter (TTK)
 
Instruksi:
 - Jalankan: python movie_manager_gui.py
 - (Opsional) Install Pillow untuk preview poster: pip install pillow
 - Data otomatis disimpan ke movies.json di folder yang sama
"""

import json
import random
import os
from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox, filedialog, simpledialog

# Coba import Pillow untuk dukungan preview poster (opsional)
try:
    from PIL import Image, ImageTk
    PIL_AVAILABLE = True
except Exception:
    PIL_AVAILABLE = False

# --------------------------
# Domain classes (Model)
# --------------------------

class Movie:
    """
    Class Movie (Encapsulation)
    Menyimpan atribut film dan method terkait.
    """
    def __init__(self, title: str, genre: str, year: int, rating: float = 0.0, notes: str = "", poster_path: str = ""):
        # atribut "private-ish" (konvensi underscore) -> enkapsulasi
        self._title = title.strip()
        self._genre = genre.strip()
        self._year = int(year)
        self._rating = float(rating)
        self._notes = notes
        self._poster_path = poster_path  # optional path to image

    # Getter / Setter (kontrol akses ke atribut)
    @property
    def title(self):
        return self._title

    @property
    def genre(self):
        return self._genre

    @property
    def year(self):
        return self._year

    @property
    def rating(self):
        return self._rating

    @rating.setter
    def rating(self, value):
        try:
            v = float(value)
            if v < 0 or v > 5:
                raise ValueError("Rating harus antara 0 dan 5")
            self._rating = v
        except Exception as e:
            raise

    @property
    def notes(self):
        return self._notes

    @property
    def poster_path(self):
        return self._poster_path

    def set_notes(self, notes: str):
        self._notes = notes

    def set_poster(self, path: str):
        self._poster_path = path

    def to_dict(self):
        """Serialisasi untuk disimpan ke JSON"""
        return {
            "title": self._title,
            "genre": self._genre,
            "year": self._year,
            "rating": self._rating,
            "notes": self._notes,
            "poster_path": self._poster_path
        }

    @staticmethod
    def from_dict(d):
        """Buat object Movie dari dict (deserialisasi)"""
        return Movie(d.get("title",""), d.get("genre",""), d.get("year",0), d.get("rating",0.0), d.get("notes",""), d.get("poster_path",""))

    def get_info(self):
        """Mengembalikan string info lengkap film (digunakan di UI)"""
        return f"{self._title} ({self._year})\nGenre: {self._genre}\nRating: {self._rating}\nNotes: {self._notes}"


# --------------------------
# Manager class (Controller / Service)
# --------------------------

class MovieManager:
    """
    MovieManager (Collection handler)
    Menangani list Movie dan operasi CRUD + utility (statistik, rekomendasi, save/load).
    """
    def __init__(self):
        self.movies = []  # list of Movie

    # CRUD
    def add_movie(self, movie: Movie):
        if not isinstance(movie, Movie):
            raise TypeError("add_movie membutuhkan object Movie")
        self.movies.append(movie)

    def remove_movie_by_index(self, index: int):
        if 0 <= index < len(self.movies):
            del self.movies[index]
        else:
            raise IndexError("Index film tidak valid")

    def update_movie(self, index: int, new_movie: Movie):
        if 0 <= index < len(self.movies):
            self.movies[index] = new_movie
        else:
            raise IndexError("Index film tidak valid")

    # Pencarian
    def search_by_title(self, keyword: str):
        k = keyword.strip().lower()
        return [ (i,m) for i,m in enumerate(self.movies) if k in m.title.lower() ]

    def search_by_genre(self, genre: str):
        g = genre.strip().lower()
        return [ (i,m) for i,m in enumerate(self.movies) if g == m.genre.lower() ]

    def search_by_year(self, year: int):
        return [ (i,m) for i,m in enumerate(self.movies) if m.year == int(year) ]

    # Statistik & rekomendasi
    def total_movies(self):
        return len(self.movies)

    def movies_per_genre(self):
        counter = {}
        for m in self.movies:
            counter[m.genre] = counter.get(m.genre, 0) + 1
        return counter

    def top_rated(self, top_n=5):
        return sorted(self.movies, key=lambda x: x.rating, reverse=True)[:top_n]

    def recommend_by_genre(self, genre: str, count=3):
        pool = [m for m in self.movies if m.genre.lower() == genre.strip().lower()]
        if not pool:
            return []
        return random.sample(pool, min(count, len(pool)))

    # Save / Load
    def save_to_file(self, filename="movies.json"):
        data = [m.to_dict() for m in self.movies]
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    def load_from_file(self, filename="movies.json"):
        if not os.path.exists(filename):
            return  # no data
        with open(filename, "r", encoding="utf-8") as f:
            data = json.load(f)
        self.movies = [Movie.from_dict(d) for d in data]

    def export_report_text(self, filename=None):
        if filename is None:
            filename = f"movie_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        with open(filename, "w", encoding="utf-8") as f:
            f.write("Movie Manager Report\n")
            f.write(f"Generated: {datetime.now()}\n\n")
            f.write(f"Total movies: {self.total_movies()}\n\n")
            f.write("Movies detail:\n")
            for i,m in enumerate(self.movies, start=1):
                f.write(f"{i}. {m.title} ({m.year}) - {m.genre} - Rating: {m.rating}\n")
                if m.notes:
                    f.write(f"   Notes: {m.notes}\n")
            f.write("\nStatistics per genre:\n")
            for g,c in self.movies_per_genre().items():
                f.write(f" - {g}: {c}\n")
        return filename

# --------------------------
# GUI (View + glue)
# --------------------------

class MovieManagerApp(tk.Tk):
    """
    AppInterface (Tk window)
    Menyusun UI, event handling, dan memanggil MovieManager untuk operasi.
    """
    def __init__(self, manager: MovieManager):
        super().__init__()
        self.title("🎬 Creative Movie Manager")
        self.geometry("900x600")
        self.minsize(800, 500)

        self.manager = manager
        self.manager.load_from_file()  # load on startup

        # Main frames
        self.left_frame = ttk.Frame(self)
        self.left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=False, padx=10, pady=10)

        self.right_frame = ttk.Frame(self)
        self.right_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Left: controls & form
        self._build_form(self.left_frame)

        # Right: list + details
        self._build_list_area(self.right_frame)

        # Bottom menu / actions
        self._build_bottom_bar()

        # Populate list
        self.refresh_movie_list()

    # -------------------
    # Build UI parts
    # -------------------
    def _build_form(self, parent):
        lbl = ttk.Label(parent, text="Add / Edit Movie", font=("Segoe UI", 12, "bold"))
        lbl.pack(anchor=tk.W, pady=(0,6))

        # Title
        ttk.Label(parent, text="Title:").pack(anchor=tk.W)
        self.title_var = tk.StringVar()
        ttk.Entry(parent, textvariable=self.title_var, width=30).pack(anchor=tk.W, pady=(0,6))

        # Genre
        ttk.Label(parent, text="Genre:").pack(anchor=tk.W)
        self.genre_var = tk.StringVar()
        ttk.Entry(parent, textvariable=self.genre_var, width=30).pack(anchor=tk.W, pady=(0,6))

        # Year
        ttk.Label(parent, text="Year:").pack(anchor=tk.W)
        self.year_var = tk.IntVar(value=datetime.now().year)
        ttk.Entry(parent, textvariable=self.year_var, width=15).pack(anchor=tk.W, pady=(0,6))

        # Rating
        ttk.Label(parent, text="Rating (0-5):").pack(anchor=tk.W)
        self.rating_var = tk.DoubleVar(value=0.0)
        rating_scale = ttk.Scale(parent, from_=0, to=5, variable=self.rating_var, orient=tk.HORIZONTAL)
        rating_scale.pack(anchor=tk.W, fill=tk.X, pady=(0,6))

        # Notes
        ttk.Label(parent, text="Notes:").pack(anchor=tk.W)
        self.notes_text = tk.Text(parent, height=4, width=30)
        self.notes_text.pack(anchor=tk.W, pady=(0,6))

        # Poster path (optional)
        self.poster_var = tk.StringVar()
        ttk.Label(parent, text="Poster (optional):").pack(anchor=tk.W)
        poster_frame = ttk.Frame(parent)
        poster_frame.pack(anchor=tk.W, pady=(0,6))
        ttk.Entry(poster_frame, textvariable=self.poster_var, width=24).pack(side=tk.LEFT)
        ttk.Button(poster_frame, text="Browse", command=self.browse_poster).pack(side=tk.LEFT, padx=4)

        # Buttons
        btn_frame = ttk.Frame(parent)
        btn_frame.pack(anchor=tk.W, pady=(6,0))
        ttk.Button(btn_frame, text="Add Movie", command=self.add_movie).pack(side=tk.LEFT)
        ttk.Button(btn_frame, text="Update Selected", command=self.update_selected_movie).pack(side=tk.LEFT, padx=6)
        ttk.Button(btn_frame, text="Clear Form", command=self.clear_form).pack(side=tk.LEFT)

    def _build_list_area(self, parent):
        # Search bar
        search_frame = ttk.Frame(parent)
        search_frame.pack(fill=tk.X, pady=(0,6))
        ttk.Label(search_frame, text="Search:").pack(side=tk.LEFT)
        self.search_var = tk.StringVar()
        search_entry = ttk.Entry(search_frame, textvariable=self.search_var)
        search_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(6,6))
        ttk.Button(search_frame, text="Go", command=self.perform_search).pack(side=tk.LEFT)
        ttk.Button(search_frame, text="Show All", command=self.refresh_movie_list).pack(side=tk.LEFT, padx=6)

        # Listbox + scrollbar
        list_frame = ttk.Frame(parent)
        list_frame.pack(fill=tk.BOTH, expand=True)

        self.movie_listbox = tk.Listbox(list_frame, activestyle='dotbox')
        self.movie_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.movie_listbox.bind("<<ListboxSelect>>", self.on_select_movie)

        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.movie_listbox.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.movie_listbox.config(yscrollcommand=scrollbar.set)

        # Right subpanel: details & poster
        details_frame = ttk.Frame(parent)
        details_frame.pack(fill=tk.X, pady=(6,0))

        ttk.Label(details_frame, text="Details:", font=("Segoe UI", 10, "bold")).pack(anchor=tk.W)
        self.details_label = ttk.Label(details_frame, text="Select a movie to see details", justify=tk.LEFT)
        self.details_label.pack(anchor=tk.W, pady=(2,6))

        # Poster preview
        self.poster_canvas = tk.Canvas(details_frame, width=200, height=260, bg="#eee")
        self.poster_canvas.pack(anchor=tk.W, pady=(2,6))
        self.poster_image_ref = None  # keep reference for Tk images

        # Action buttons for selected item
        action_frame = ttk.Frame(details_frame)
        action_frame.pack(anchor=tk.W, pady=(6,0))
        ttk.Button(action_frame, text="Remove Selected", command=self.remove_selected).pack(side=tk.LEFT)
        ttk.Button(action_frame, text="Rate Selected", command=self.rate_selected_dialog).pack(side=tk.LEFT, padx=6)
        ttk.Button(action_frame, text="Recommend by Genre", command=self.recommend_by_genre_dialog).pack(side=tk.LEFT, padx=6)

    def _build_bottom_bar(self):
        bottom = ttk.Frame(self)
        bottom.pack(side=tk.BOTTOM, fill=tk.X, padx=10, pady=8)
        ttk.Button(bottom, text="Statistics", command=self.show_statistics).pack(side=tk.LEFT)
        ttk.Button(bottom, text="Export Report (txt)", command=self.export_report).pack(side=tk.LEFT, padx=6)
        ttk.Button(bottom, text="Save Now", command=self.save_now).pack(side=tk.LEFT, padx=6)
        ttk.Button(bottom, text="Load From File", command=self.load_from_file_dialog).pack(side=tk.LEFT, padx=6)
        ttk.Button(bottom, text="Quit", command=self.on_quit).pack(side=tk.RIGHT)

    # -------------------
    # Event handlers / helpers
    # -------------------
    def browse_poster(self):
        path = filedialog.askopenfilename(title="Select poster image", filetypes=[("Image files","*.png *.jpg *.jpeg *.gif"),("All files","*.*")])
        if path:
            self.poster_var.set(path)

    def add_movie(self):
        title = self.title_var.get().strip()
        genre = self.genre_var.get().strip()
        year = self.year_var.get()
        rating = self.rating_var.get()
        notes = self.notes_text.get("1.0", tk.END).strip()
        poster = self.poster_var.get().strip()

        if not title:
            messagebox.showwarning("Input Error", "Title tidak boleh kosong")
            return
        if not genre:
            genre = "Unknown"

        try:
            movie = Movie(title, genre, int(year), float(round(rating,1)), notes, poster)
            self.manager.add_movie(movie)
            self.refresh_movie_list()
            self.clear_form()
            messagebox.showinfo("Sukses", f"Film '{title}' berhasil ditambahkan")
        except Exception as e:
            messagebox.showerror("Error", f"Gagal menambahkan film: {e}")

    def refresh_movie_list(self, items=None):
        """Muat listbox dari manager.movies. Jika items disediakan, gunakan itu (format: list of (index,Movie))."""
        self.movie_listbox.delete(0, tk.END)
        if items is None:
            for i, m in enumerate(self.manager.movies):
                self.movie_listbox.insert(tk.END, f"{m.title} ({m.year}) - {m.genre} - ★{m.rating}")
        else:
            for i, m in items:
                self.movie_listbox.insert(tk.END, f"{m.title} ({m.year}) - {m.genre} - ★{m.rating}")

    def on_select_movie(self, event):
        sel = self.movie_listbox.curselection()
        if not sel:
            return
        idx = sel[0]
        try:
            movie = self.manager.movies[idx]
        except Exception:
            # if list was filtered earlier, we try to parse title from listbox
            txt = self.movie_listbox.get(idx)
            # fallback
            messagebox.showinfo("Info", txt)
            return
        # show details
        self.details_label.config(text=movie.get_info())
        # show poster if available and PIL exists
        self._show_poster(movie.poster_path)

        # prefill form for convenience (not auto update index)
        self.title_var.set(movie.title)
        self.genre_var.set(movie.genre)
        self.year_var.set(movie.year)
        self.rating_var.set(movie.rating)
        self.notes_text.delete("1.0", tk.END)
        self.notes_text.insert(tk.END, movie.notes)
        self.poster_var.set(movie.poster_path)

    def _show_poster(self, path):
        # Clear canvas
        self.poster_canvas.delete("all")
        self.poster_image_ref = None
        if not path:
            self.poster_canvas.create_text(100, 130, text="No Poster", anchor="center")
            return
        if not PIL_AVAILABLE:
            self.poster_canvas.create_text(100, 130, text="Pillow\nnot installed\n(install pillow to preview)", anchor="center")
            return
        if not os.path.exists(path):
            self.poster_canvas.create_text(100, 130, text="Poster not found", anchor="center")
            return
        # Load and resize
        try:
            img = Image.open(path)
            img.thumbnail((200, 260))
            tkimg = ImageTk.PhotoImage(img)
            self.poster_image_ref = tkimg  # simpan referensi
            self.poster_canvas.create_image(100, 130, image=tkimg, anchor="center")
        except Exception as e:
            self.poster_canvas.create_text(100, 130, text=f"Error loading\n{e}", anchor="center")

    def clear_form(self):
        self.title_var.set("")
        self.genre_var.set("")
        self.year_var.set(datetime.now().year)
        self.rating_var.set(0.0)
        self.notes_text.delete("1.0", tk.END)
        self.poster_var.set("")
        self.movie_listbox.selection_clear(0, tk.END)
        self.details_label.config(text="Select a movie to see details")
        self.poster_canvas.delete("all")
        self.poster_canvas.create_text(100, 130, text="No Poster", anchor="center")

    def remove_selected(self):
        sel = self.movie_listbox.curselection()
        if not sel:
            messagebox.showwarning("Hapus", "Pilih film terlebih dahulu")
            return
        idx = sel[0]
        movie = self.manager.movies[idx]
        if messagebox.askyesno("Konfirmasi Hapus", f"Hapus '{movie.title}'?"):
            self.manager.remove_movie_by_index(idx)
            self.refresh_movie_list()
            self.clear_form()

    def update_selected_movie(self):
        sel = self.movie_listbox.curselection()
        if not sel:
            messagebox.showwarning("Update", "Pilih film yang ingin diupdate")
            return
        idx = sel[0]
        title = self.title_var.get().strip()
        genre = self.genre_var.get().strip()
        year = self.year_var.get()
        rating = self.rating_var.get()
        notes = self.notes_text.get("1.0", tk.END).strip()
        poster = self.poster_var.get().strip()

        if not title:
            messagebox.showwarning("Input Error", "Title tidak boleh kosong")
            return

        try:
            new_movie = Movie(title, genre or "Unknown", int(year), float(round(rating,1)), notes, poster)
            self.manager.update_movie(idx, new_movie)
            self.refresh_movie_list()
            messagebox.showinfo("Sukses", "Film berhasil diperbarui")
        except Exception as e:
            messagebox.showerror("Error", f"Gagal update film: {e}")

    def perform_search(self):
        q = self.search_var.get().strip()
        if not q:
            self.refresh_movie_list()
            return
        # cari di title, genre, year
        results = []
        # title
        for i, m in self.manager.search_by_title(q):
            results.append((i, m))
        # genre exact match (if q matches a genre)
        for i, m in self.manager.search_by_genre(q):
            if (i,m) not in results:
                results.append((i,m))
        # year search if numeric
        if q.isdigit():
            for i, m in self.manager.search_by_year(int(q)):
                if (i,m) not in results:
                    results.append((i,m))
        if not results:
            messagebox.showinfo("Hasil Pencarian", "Tidak ada yang cocok")
            return
        self.refresh_movie_list(items=results)

    def rate_selected_dialog(self):
        sel = self.movie_listbox.curselection()
        if not sel:
            messagebox.showwarning("Rate", "Pilih film terlebih dahulu")
            return
        idx = sel[0]
        movie = self.manager.movies[idx]
        # minta rating
        val = simpledialog.askfloat("Rate Movie", f"Masukkan rating untuk '{movie.title}' (0-5):", minvalue=0, maxvalue=5)
        if val is None:
            return
        try:
            movie.rating = round(float(val),1)
            self.refresh_movie_list()
            self.on_select_movie(None)  # refresh details
        except Exception as e:
            messagebox.showerror("Error", f"Gagal set rating: {e}")

    def recommend_by_genre_dialog(self):
        genre = simpledialog.askstring("Recommend", "Masukkan genre untuk rekomendasi:")
        if not genre:
            return
        recs = self.manager.recommend_by_genre(genre, count=3)
        if not recs:
            messagebox.showinfo("Rekomendasi", f"Tidak ada film ditemukan untuk genre '{genre}'")
            return
        msg = "Rekomendasi:\n\n" + "\n\n".join([f"{m.title} ({m.year}) - ★{m.rating}" for m in recs])
        messagebox.showinfo("Rekomendasi", msg)

    def show_statistics(self):
        total = self.manager.total_movies()
        per_genre = self.manager.movies_per_genre()
        top = self.manager.top_rated(5)
        txt = f"Total Movies: {total}\n\nPer Genre:\n"
        for g,c in per_genre.items():
            txt += f" - {g}: {c}\n"
        txt += "\nTop Rated:\n"
        for m in top:
            txt += f" - {m.title} ({m.year}) - ★{m.rating}\n"
        messagebox.showinfo("Statistics", txt)

    def export_report(self):
        fname = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("Text files","*.txt")], initialfile=f"movie_report_{datetime.now().strftime('%Y%m%d')}.txt")
        if not fname:
            return
        path = self.manager.export_report_text(fname)
        messagebox.showinfo("Export", f"Report diexport ke:\n{path}")

    def save_now(self):
        try:
            self.manager.save_to_file()
            messagebox.showinfo("Save", "Data berhasil disimpan ke movies.json")
        except Exception as e:
            messagebox.showerror("Save Error", f"Gagal menyimpan: {e}")

    def load_from_file_dialog(self):
        fname = filedialog.askopenfilename(title="Open data file", filetypes=[("JSON files","*.json"),("All files","*.*")])
        if not fname:
            return
        try:
            self.manager.load_from_file(fname)
            self.refresh_movie_list()
            messagebox.showinfo("Load", f"Data dimuat dari {fname}")
        except Exception as e:
            messagebox.showerror("Load Error", f"Gagal memuat: {e}")

    def on_quit(self):
        # saat keluar, simpan otomatis
        try:
            self.manager.save_to_file()
        except:
            pass
        self.destroy()


# --------------------------
# Runner
# --------------------------
def populate_sample_data_if_empty(manager: MovieManager):
    """Tambahkan contoh data bila belum ada (berguna untuk demo)"""
    if manager.total_movies() > 0:
        return
    samples = [
        Movie("The Shawshank Redemption", "Drama", 1994, 4.9, "Classic redemption story."),
        Movie("Inception", "Sci-Fi", 2010, 4.7, "Mind-bending."),
        Movie("Parasite", "Thriller", 2019, 4.6, "South Korean black comedy thriller."),
        Movie("Interstellar", "Sci-Fi", 2014, 4.5, "Space exploration & time dilation."),
        Movie("Spirited Away", "Animation", 2001, 4.8, "Studio Ghibli masterpiece.")
    ]
    for s in samples:
        manager.add_movie(s)


def main():
    manager = MovieManager()
    manager.load_from_file()
    populate_sample_data_if_empty(manager)
    app = MovieManagerApp(manager)
    app.mainloop()

if __name__ == "__main__":
    main()
