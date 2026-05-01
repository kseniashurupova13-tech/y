import tkinter as tk
from tkinter import ttk, messagebox
import json
import os

class MovieLibraryApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Movie Library вЂ” Р›РёС‡РЅР°СЏ РєРёРЅРѕС‚РµРєР°")
        self.root.geometry("850x600")
        
        self.db_file = "movie_library.json"
        self.movies_list = []
        
        self.init_ui()
        self.load_from_json()

    def init_ui(self):
        # --- 1. Р¤РћР РњРђ Р’Р’РћР”Рђ (РџСѓРЅРєС‚ 1 Р·Р°РґР°РЅРёСЏ) ---
        input_frame = tk.LabelFrame(self.root, text="Р”РѕР±Р°РІР»РµРЅРёРµ РЅРѕРІРѕРіРѕ С„РёР»СЊРјР°", padx=15, pady=10)
        input_frame.pack(fill="x", padx=20, pady=10)

        # РџРѕР»СЏ: РќР°Р·РІР°РЅРёРµ, Р–Р°РЅСЂ, Р“РѕРґ, Р РµР№С‚РёРЅРі
        tk.Label(input_frame, text="РќР°Р·РІР°РЅРёРµ:").grid(row=0, column=0, sticky="w")
        self.ent_title = tk.Entry(input_frame, width=40)
        self.ent_title.grid(row=0, column=1, padx=5, pady=5)

        tk.Label(input_frame, text="Р–Р°РЅСЂ:").grid(row=0, column=2, sticky="w", padx=(20, 0))
        self.ent_genre = tk.Entry(input_frame, width=25)
        self.ent_genre.grid(row=0, column=3, padx=5, pady=5)

        tk.Label(input_frame, text="Р“РѕРґ РІС‹РїСѓСЃРєР°:").grid(row=1, column=0, sticky="w")
        self.ent_year = tk.Entry(input_frame, width=40)
        self.ent_year.grid(row=1, column=1, padx=5, pady=5)

        tk.Label(input_frame, text="Р РµР№С‚РёРЅРі (0-10):").grid(row=1, column=2, sticky="w", padx=(20, 0))
        self.ent_rating = tk.Entry(input_frame, width=25)
        self.ent_rating.grid(row=1, column=3, padx=5, pady=5)

        # РљРЅРѕРїРєР° РґРѕР±Р°РІРёС‚СЊ (РџСѓРЅРєС‚ 2 Р·Р°РґР°РЅРёСЏ)
        self.btn_add = tk.Button(input_frame, text="Р”РѕР±Р°РІРёС‚СЊ С„РёР»СЊРј РІ Р±РёР±Р»РёРѕС‚РµРєСѓ", 
                                 command=self.add_movie, bg="#4CAF50", fg="white", font=("Arial", 10, "bold"))
        self.btn_add.grid(row=2, column=0, columnspan=4, pady=10, sticky="we")

        # --- 2. Р¤РР›Р¬РўР РђР¦РРЇ (РџСѓРЅРєС‚ 3 Р·Р°РґР°РЅРёСЏ) ---
        filter_frame = tk.LabelFrame(self.root, text="РџРѕРёСЃРє Рё С„РёР»СЊС‚СЂР°С†РёСЏ", padx=15, pady=10)
        filter_frame.pack(fill="x", padx=20, pady=5)

        tk.Label(filter_frame, text="Р¤РёР»СЊС‚СЂ РїРѕ Р¶Р°РЅСЂСѓ:").grid(row=0, column=0)
        self.flt_genre = tk.Entry(filter_frame, width=20)
        self.flt_genre.grid(row=0, column=1, padx=5)

        tk.Label(filter_frame, text="Р¤РёР»СЊС‚СЂ РїРѕ РіРѕРґСѓ:").grid(row=0, column=2, padx=(15, 0))
        self.flt_year = tk.Entry(filter_frame, width=20)
        self.flt_year.grid(row=0, column=3, padx=5)

        tk.Button(filter_frame, text="РџСЂРёРјРµРЅРёС‚СЊ С„РёР»СЊС‚СЂС‹", command=self.refresh_table).grid(row=0, column=4, padx=10)
        tk.Button(filter_frame, text="РЎР±СЂРѕСЃ", command=self.reset_filters).grid(row=0, column=5)

        # --- 3. РўРђР‘Р›РР¦Рђ Р’Р«Р’РћР”Рђ (РџСѓРЅРєС‚ 2 Р·Р°РґР°РЅРёСЏ) ---
        columns = ("title", "genre", "year", "rating")
        self.tree = ttk.Treeview(self.root, columns=columns, show="headings")
        self.tree.heading("title", text="РќР°Р·РІР°РЅРёРµ С„РёР»СЊРјР°")
        self.tree.heading("genre", text="Р–Р°РЅСЂ")
        self.tree.heading("year", text="Р“РѕРґ РІС‹РїСѓСЃРєР°")
        self.tree.heading("rating", text="Р РµР№С‚РёРЅРі")
        
        self.tree.column("title", width=300)
        self.tree.column("genre", width=150)
        self.tree.column("year", width=100, anchor="center")
        self.tree.column("rating", width=100, anchor="center")
        
        self.tree.pack(fill="both", expand=True, padx=20, pady=15)

    # 4. Р’РђР›РР”РђР¦РРЇ Р Р”РћР‘РђР’Р›Р•РќРР• (РџСѓРЅРєС‚ 5 Р·Р°РґР°РЅРёСЏ)
    def add_movie(self):
        title = self.ent_title.get().strip()
        genre = self.ent_genre.get().strip()
        year_raw = self.ent_year.get().strip()
        rating_raw = self.ent_rating.get().strip()

        # РџСЂРѕРІРµСЂРєР° РЅР° РїСѓСЃС‚С‹Рµ РїРѕР»СЏ
        if n


ot all([title, genre, year_raw, rating_raw]):
            messagebox.showwarning("РћС€РёР±РєР° РІРІРѕРґР°", "Р’СЃРµ РїРѕР»СЏ РѕР±СЏР·Р°С‚РµР»СЊРЅС‹ Рє Р·Р°РїРѕР»РЅРµРЅРёСЋ!")
            return

        try:
            # РџСЂРѕРІРµСЂРєР°: РіРѕРґ РґРѕР»Р¶РµРЅ Р±С‹С‚СЊ С‡РёСЃР»РѕРј
            year = int(year_raw)
            # РџСЂРѕРІРµСЂРєР°: СЂРµР№С‚РёРЅРі РѕС‚ 0 РґРѕ 10
            rating = float(rating_raw)
            if not (0 <= rating <= 10):
                raise ValueError("Р РµР№С‚РёРЅРі РІРЅРµ РґРёР°РїР°Р·РѕРЅР°")
        except ValueError:
            messagebox.showerror("РћС€РёР±РєР° РІР°Р»РёРґР°С†РёРё", 
                                 "РџСЂРѕРІРµСЂСЊС‚Рµ РґР°РЅРЅС‹Рµ:\n1. Р“РѕРґ РґРѕР»Р¶РµРЅ Р±С‹С‚СЊ С‡РёСЃР»РѕРј.\n2. Р РµР№С‚РёРЅРі РґРѕР»Р¶РµРЅ Р±С‹С‚СЊ РѕС‚ 0 РґРѕ 10.")
            return

        # Р”РѕР±Р°РІР»РµРЅРёРµ РІ СЃРїРёСЃРѕРє
        movie_data = {
            "title": title,
            "genre": genre,
            "year": year,
            "rating": rating
        }
        self.movies_list.append(movie_data)
        self.save_to_json()
        self.refresh_table()
        self.clear_entries()

    def refresh_table(self):
        # РћС‡РёСЃС‚РєР° С‚Р°Р±Р»РёС†С‹
        for item in self.tree.get_children():
            self.tree.delete(item)

        # РЎС‡РёС‚С‹РІР°РЅРёРµ С„РёР»СЊС‚СЂРѕРІ
        genre_f = self.flt_genre.get().lower()
        year_f = self.flt_year.get()

        for m in self.movies_list:
            # Р›РѕРіРёРєР° С„РёР»СЊС‚СЂР°С†РёРё (РџСѓРЅРєС‚ 3)
            if genre_f and genre_f not in m['genre'].lower():
                continue
            if year_f and str(m['year']) != year_f:
                continue
            
            self.tree.insert("", "end", values=(m['title'], m['genre'], m['year'], m['rating']))

    def reset_filters(self):
        self.flt_genre.delete(0, tk.END)
        self.flt_year.delete(0, tk.END)
        self.refresh_table()

    def clear_entries(self):
        self.ent_title.delete(0, tk.END)
        self.ent_genre.delete(0, tk.END)
        self.ent_year.delete(0, tk.END)
        self.ent_rating.delete(0, tk.END)

    # 5. Р РђР‘РћРўРђ РЎ JSON (РџСѓРЅРєС‚ 4 Р·Р°РґР°РЅРёСЏ)
    def save_to_json(self):
        with open(self.db_file, "w", encoding="utf-8") as f:
            json.dump(self.movies_list, f, ensure_ascii=False, indent=4)

    def load_from_json(self):
        if os.path.exists(self.db_file):
            try:
                with open(self.db_file, "r", encoding="utf-8") as f:
                    self.movies_list = json.load(f)
                self.refresh_table()
            except Exception as e:
                messagebox.showerror("РћС€РёР±РєР° Р·Р°РіСЂСѓР·РєРё", f"РќРµ СѓРґР°Р»РѕСЃСЊ РїСЂРѕС‡РёС‚Р°С‚СЊ С„Р°Р№Р» РґР°РЅРЅС‹С…: {e}")

if __name__ == "__main__":
    root = tk.Tk()
    app = MovieLibraryApp(root)
    root.mainloop()



