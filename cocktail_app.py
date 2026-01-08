import tkinter as tk
from tkinter import ttk, messagebox
import requests
from PIL import Image, ImageTk
from io import BytesIO
import threading
import sys
import json
import os
import ssl 

# PART 1: THE API 'The Waiter'
class CocktailAPI:
    BASE_URL = "https://www.thecocktaildb.com/api/json/v1/1"
    BAD_WORDS = ["Asshole , Ass"]

    def _filter_bad_drinks(self, data):
        if not data or 'drinks' not in data or data['drinks'] is None:
            return data
        safe_drinks = []
        for drink in data['drinks']:
            name = drink.get('strDrink')
            if not any(bad_word in name for bad_word in self.BAD_WORDS):
                safe_drinks.append(drink)
        data['drinks'] = safe_drinks
        return data
    def search_by_name(self, name):
        try:
            url = f"{self.BASE_URL}/search.php?s={requests.utils.requote_uri(name)}"
            response = requests.get(url, timeout=10)
            return self._filter_bad_drinks(response.json())
        except:
            return {"error": "Connection error"}

    def search_by_ingredient(self, ingredient):
        try:
            url = f"{self.BASE_URL}/filter.php?i={requests.utils.requote_uri(ingredient)}"
            response = requests.get(url, timeout=10)
            return self._filter_bad_drinks(response.json())
        except:
            return {"error": "Connection error"}

    def search_by_category(self, category):
        try:
            url = f"{self.BASE_URL}/filter.php?c={requests.utils.requote_uri(category)}"
            response = requests.get(url, timeout=10)
            return self._filter_bad_drinks(response.json())
        except:
            return {"error": "Connection error"}

    def get_random_cocktail(self):
        for _ in range(3):
            try:
                url = f"{self.BASE_URL}/random.php"
                response = requests.get(url, timeout=10)
                data = self._filter_bad_drinks(response.json())
                if data and data.get('drinks'):
                    return data
            except:
                pass
        return {"error": "Connection error"}

    def get_cocktail_by_id(self, cocktail_id):
        try:
            url = f"{self.BASE_URL}/lookup.php?i={cocktail_id}"
            response = requests.get(url, timeout=10)
            return response.json()
        except:
            return {"error": "Connection error"}

    def list_categories(self):
        try:
            url = f"{self.BASE_URL}/list.php?c=list"
            response = requests.get(url, timeout=10)
            return response.json()
        except:
            return {"error": "Connection error"}

# PART 2: FAVORITES OPTION 
class FavoritesManager:
    def __init__(self, filename='cocktail_favorites.json'):
        self.filename = filename
        self.favorites = self.load_favorites()

    def load_favorites(self):
        if os.path.exists(self.filename):
            try:
                with open(self.filename, 'r') as f:
                    return json.load(f)
            except:
                return {}
        return {}
    def save_favorites(self):
        try:
            with open(self.filename, 'w') as f:
                json.dump(self.favorites, f, indent=2)
        except:
            pass
    def add_favorite(self, cocktail_id, cocktail_name):
        self.favorites[cocktail_id] = cocktail_name
        self.save_favorites()

    def remove_favorite(self, cocktail_id):
        if cocktail_id in self.favorites:
            del self.favorites[cocktail_id]
            self.save_favorites()

    def is_favorite(self, cocktail_id):
        return cocktail_id in self.favorites

    def get_all_favorites(self):
        return self.favorites

# PART 3: DATA MODEL
class Cocktail:
    def __init__(self, data):
        self.id = data.get('idDrink', '')
        self.name = data.get('strDrink', 'Unknown')
        self.category = data.get('strCategory', 'N/A')
        self.alcoholic = data.get('strAlcoholic', 'N/A')
        self.glass = data.get('strGlass', 'N/A')
        self.instructions = data.get('strInstructions', 'No instructions available')
        self.image_url = data.get('strDrinkThumb')
        self.ingredients = self._extract_ingredients(data)

    def _extract_ingredients(self, data):
        ingredients = []
        for i in range(1, 16):
            ingredient = data.get(f'strIngredient{i}')
            measure = data.get(f'strMeasure{i}')
            if ingredient and ingredient.strip():
                entry = f"{measure.strip() if measure else ''} {ingredient.strip()}"
                ingredients.append(entry.strip())
        return ingredients

# PART 4: CUSTOM BUTTONS
class ModernButton(tk.Canvas):
    def __init__(self, parent, text, command, bg_color="#E50914", hover_color="#B20710",
                 text_color="white", width=120, height=35, **kwargs):
        super().__init__(parent, width=width, height=height, highlightthickness=0, bg=parent['bg'], **kwargs)
        self.command = command
        self.bg_color = bg_color
        self.hover_color = hover_color
        self.text_color = text_color
        self.width = width
        self.height = height

        self.rect = self.create_rounded_rect(2, 2, width-2, height-2, radius=10, fill=bg_color, outline="")
        font_spec = ('Arial', 10, 'bold')
        self.create_text(width/2-1, height/2-1, text=text, fill="black", font=font_spec)
        self.create_text(width/2+1, height/2-1, text=text, fill="black", font=font_spec)
        self.create_text(width/2-1, height/2+1, text=text, fill="black", font=font_spec)
        self.create_text(width/2+1, height/2+1, text=text, fill="black", font=font_spec)
        self.text_id = self.create_text(width/2, height/2, text=text, fill=text_color, font=font_spec)
        self.bind('<Enter>', self.on_enter)
        self.bind('<Leave>', self.on_leave)
        self.bind('<Button-1>', self.on_click)
        self.tag_bind(self.rect, '<Enter>', self.on_enter)
        self.tag_bind(self.rect, '<Leave>', self.on_leave)
        self.tag_bind(self.rect, '<Button-1>', self.on_click)
        self.tag_bind(self.text_id, '<Enter>', self.on_enter)
        self.tag_bind(self.text_id, '<Leave>', self.on_leave)
        self.tag_bind(self.text_id, '<Button-1>', self.on_click)

    def create_rounded_rect(self, x1, y1, x2, y2, radius=10, **kwargs):
        points = [x1+radius, y1, x2-radius, y1, x2, y1, x2, y1+radius, x2, y2-radius, x2, y2, x2-radius, y2, x1+radius, y2, x1, y2, x1, y2-radius, x1, y1+radius, x1, y1]
        return self.create_polygon(points, smooth=True, **kwargs)

    def on_enter(self, e):
        self.itemconfig(self.rect, fill=self.hover_color)

    def on_leave(self, e):
        self.itemconfig(self.rect, fill=self.bg_color)

    def on_click(self, e):
        if self.command:
            try:
                self.command()
            except:
                pass

# PART 5: MAIN APP (BLACK THEME BG)
class CocktailApp:
    COLORS = {
        'bg_dark': '#000000',    
        'bg_medium': '#1a1a1a',  
        'bg_light': '#333333',   
        'accent': '#E50914',     
        'accent_hover': '#B20710',
        'text_light': '#ffffff',
        'text_dark': '#000000',  
        'card_bg': '#f4f4f4',    
        'favorite': '#E50914',   
        'favorite_hover': '#B20710',
        'success': '#27ae60' }

    def __init__(self, root):
        self.root = root
        self.root.title("Cocktail Database Explorer")
        self.root.geometry("1100x750")
        self.root.minsize(900, 600)
        self.root.configure(bg=self.COLORS['bg_dark'])

        self.api = CocktailAPI()
        self.favorites_manager = FavoritesManager()
        self.current_cocktail = None
        self.current_results = []

        self.setup_styles()
        self.create_widgets()
        threading.Thread(target=self._load_categories_thread, daemon=True).start()

    def setup_styles(self):
        style = ttk.Style()
        style.theme_use('clam')
        style.configure('Dark.TCombobox', fieldbackground=self.COLORS['card_bg'], background=self.COLORS['card_bg'], foreground=self.COLORS['text_dark'])

    def create_widgets(self):
        main_frame = tk.Frame(self.root, bg=self.COLORS['bg_dark'])
        main_frame.pack(fill=tk.BOTH, expand=True, padx=16, pady=16)

        # Header
        header_frame = tk.Frame(main_frame, bg=self.COLORS['bg_dark'])
        header_frame.pack(fill=tk.X, pady=(0, 12))
        
        title_container = tk.Frame(header_frame, bg=self.COLORS['bg_dark'])
        title_container.pack()
        
        title_label = tk.Label(title_container, text="Cocktail Database Explorer", bg=self.COLORS['bg_dark'], fg=self.COLORS['text_light'], font=('Arial', 26, 'bold'))
        title_label.pack(side=tk.LEFT, padx=(0, 15))
        
        # Favorites 
        ModernButton(title_container, "Favorites", self.show_favorites, bg_color=self.COLORS['favorite'], hover_color=self.COLORS['favorite_hover'], text_color="white", width=110, height=35).pack(side=tk.LEFT)
        
        search_card = tk.Frame(main_frame, bg=self.COLORS['card_bg'])
        search_card.pack(fill=tk.X, pady=(12, 16))
        search_inner = tk.Frame(search_card, bg=self.COLORS['card_bg'])
        search_inner.pack(padx=18, pady=14, fill=tk.X)

        row1 = tk.Frame(search_inner, bg=self.COLORS['card_bg'])
        row1.pack(fill=tk.X, pady=6)
        tk.Label(row1, text="Search by Name:", bg=self.COLORS['card_bg'], fg=self.COLORS['text_dark'], font=('Arial', 10, 'bold'), width=18, anchor='w').pack(side=tk.LEFT)
        self.name_entry = tk.Entry(row1, bg="white", fg="black", font=('Arial', 10), relief='solid', borderwidth=1)
        self.name_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=8, padx=(0, 10))
        self.name_entry.bind('<Return>', lambda e: self.search_by_name())
        ModernButton(row1, "Search", self.search_by_name, bg_color=self.COLORS['accent'], hover_color=self.COLORS['accent_hover']).pack(side=tk.LEFT)

        row2 = tk.Frame(search_inner, bg=self.COLORS['card_bg'])
        row2.pack(fill=tk.X, pady=6)
        tk.Label(row2, text="By Ingredient:", bg=self.COLORS['card_bg'], fg=self.COLORS['text_dark'], font=('Arial', 10, 'bold'), width=18, anchor='w').pack(side=tk.LEFT)
        self.ingredient_entry = tk.Entry(row2, bg="white", fg="black", font=('Arial', 10), relief='solid', borderwidth=1)
        self.ingredient_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=8, padx=(0, 10))
        self.ingredient_entry.bind('<Return>', lambda e: self.search_by_ingredient())
        ModernButton(row2, "Search", self.search_by_ingredient, bg_color=self.COLORS['accent'], hover_color=self.COLORS['accent_hover']).pack(side=tk.LEFT)

        row3 = tk.Frame(search_inner, bg=self.COLORS['card_bg'])
        row3.pack(fill=tk.X, pady=6)
        tk.Label(row3, text="Category:", bg=self.COLORS['card_bg'], fg=self.COLORS['text_dark'], font=('Arial', 10, 'bold'), width=18, anchor='w').pack(side=tk.LEFT)
        self.category_var = tk.StringVar()
        combo_frame = tk.Frame(row3, bg="white")
        combo_frame.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))
        self.category_combo = ttk.Combobox(combo_frame, textvariable=self.category_var, state='readonly', style='Dark.TCombobox')
        self.category_combo.pack(fill=tk.BOTH, ipady=4, padx=2, pady=2)
        ModernButton(row3, "Search", self.search_by_category, bg_color=self.COLORS['accent'], hover_color=self.COLORS['accent_hover']).pack(side=tk.LEFT)

        random_frame = tk.Frame(search_inner, bg=self.COLORS['card_bg'])
        random_frame.pack(pady=(12, 0))
        ModernButton(random_frame, "Surprise Me!", self.get_random, bg_color=self.COLORS['success'], hover_color='#2ecc71', width=220, height=40).pack()

        results_container = tk.Frame(main_frame, bg=self.COLORS['bg_dark'])
        results_container.pack(fill=tk.BOTH, expand=True, pady=(12, 0))

        left_panel = tk.Frame(results_container, bg=self.COLORS['card_bg'], width=320)
        left_panel.pack(side=tk.LEFT, fill=tk.BOTH, padx=(0, 12))
        
        header_font = ('Arial', 12, 'bold', 'underline')
        tk.Label(left_panel, text="RESULTS", bg=self.COLORS['card_bg'], fg="black", font=header_font).pack(pady=(10, 5), padx=10, anchor='w')

        list_frame = tk.Frame(left_panel, bg=self.COLORS['card_bg'])
        list_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))
        list_scroll = tk.Scrollbar(list_frame)
        list_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.results_listbox = tk.Listbox(list_frame, yscrollcommand=list_scroll.set, bg="white", fg="black", font=('Arial', 10), relief='solid', borderwidth=1)
        self.results_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        list_scroll.config(command=self.results_listbox.yview)
        self.results_listbox.bind('<<ListboxSelect>>', self.on_cocktail_select)

        right_panel = tk.Frame(results_container, bg=self.COLORS['card_bg'])
        right_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        details_header_frame = tk.Frame(right_panel, bg=self.COLORS['card_bg'])
        details_header_frame.pack(pady=(10, 10), padx=15, anchor='w', fill=tk.X)
        
        tk.Label(details_header_frame, text="DETAILS", bg=self.COLORS['card_bg'], fg="black", font=header_font).pack(side=tk.LEFT)
        
        self.favorite_button_frame = tk.Frame(details_header_frame, bg=self.COLORS['card_bg'])
        self.favorite_button_frame.pack(side=tk.RIGHT)

        details_canvas = tk.Canvas(right_panel, bg=self.COLORS['card_bg'], highlightthickness=0)
        details_scrollbar = tk.Scrollbar(right_panel, orient="vertical", command=details_canvas.yview)
        scrollable_frame = tk.Frame(details_canvas, bg=self.COLORS['card_bg'])
        scrollable_frame.bind("<Configure>", lambda e: details_canvas.configure(scrollregion=details_canvas.bbox("all")))
        details_canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        details_canvas.configure(yscrollcommand=details_scrollbar.set)
        details_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        details_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(15, 0), pady=(0, 15))

        image_container = tk.Frame(scrollable_frame, bg=self.COLORS['accent'], relief='flat', borderwidth=3)
        image_container.pack(pady=(0, 18))
        self.image_label = tk.Label(image_container, text="No image", bg="white", fg="grey", font=('Arial', 12))
        self.image_label.pack(padx=4, pady=4)

        self.name_label = tk.Label(scrollable_frame, text="", bg=self.COLORS['card_bg'], fg="black", font=('Arial', 18, 'bold'), wraplength=560)
        self.name_label.pack(pady=(0, 12))

        self.details_frame = tk.Frame(scrollable_frame, bg=self.COLORS['card_bg'])
        self.details_frame.pack(fill=tk.X, pady=(0, 8))

        tk.Label(scrollable_frame, text="INGREDIENTS", bg=self.COLORS['card_bg'], fg="black", font=header_font, anchor='w').pack(fill=tk.X, pady=(6, 4))
        self.ingredients_text = tk.Text(scrollable_frame, wrap=tk.WORD, bg="white", fg="black", font=('Arial', 10, 'bold', 'underline'), relief='solid', borderwidth=1, height=7, padx=12, pady=10, state='disabled')
        self.ingredients_text.pack(fill=tk.X, pady=(0, 8))

        tk.Label(scrollable_frame, text="INSTRUCTIONS", bg=self.COLORS['card_bg'], fg="black", font=header_font, anchor='w').pack(fill=tk.X, pady=(8, 4))
        self.instructions_text = tk.Text(scrollable_frame, wrap=tk.WORD, bg="white", fg="black", font=('Arial', 10, 'bold', 'underline'), relief='solid', borderwidth=1, height=10, padx=12, pady=10, state='disabled')
        self.instructions_text.pack(fill=tk.X)

        def _on_mousewheel(event):
            details_canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        details_canvas.bind_all("<MouseWheel>", _on_mousewheel)

        status_frame = tk.Frame(main_frame, bg=self.COLORS['bg_medium'], height=30)
        status_frame.pack(fill=tk.X, side=tk.BOTTOM, pady=(12, 0))
        self.status_var = tk.StringVar(value="Ready")
        tk.Label(status_frame, textvariable=self.status_var, bg=self.COLORS['bg_medium'], fg="white", font=('Arial', 9), anchor=tk.W).pack(fill=tk.X, padx=10, pady=5)

    def _load_categories_thread(self):
        data = self.api.list_categories()
        def apply():
            if data and 'drinks' in data:
                # FILTER: Remove "Beer" from the list as I thought it'll be more appropriate.
                categories = [item['strCategory'] for item in data['drinks'] if item['strCategory'] != 'Beer']
                self.category_combo['values'] = categories
                if categories:
                    self.category_combo.current(0)
        self.root.after(0, apply)

    def search_by_name(self):
        name = self.name_entry.get().strip()
        self.status_var.set(f"Searching for '{name}'...")
        threading.Thread(target=self._search_by_name_thread, args=(name,), daemon=True).start()

    def _search_by_name_thread(self, name):
        data = self.api.search_by_name(name)
        self.root.after(0, lambda: self.display_results(data, f"Search: {name}"))

    def search_by_ingredient(self):
        ingredient = self.ingredient_entry.get().strip()
        self.status_var.set(f"Searching ingredient '{ingredient}'...")
        threading.Thread(target=self._search_by_ingredient_thread, args=(ingredient,), daemon=True).start()

    def _search_by_ingredient_thread(self, ingredient):
        data = self.api.search_by_ingredient(ingredient)
        self.root.after(0, lambda: self.display_results(data, f"Ingredient: {ingredient}"))

    def search_by_category(self):
        category = self.category_var.get()
        self.status_var.set(f"Searching category '{category}'...")
        threading.Thread(target=self._search_by_category_thread, args=(category,), daemon=True).start()

    def _search_by_category_thread(self, category):
        data = self.api.search_by_category(category)
        self.root.after(0, lambda: self.display_results(data, f"Category: {category}"))

    def get_random(self):
        self.status_var.set("Getting random cocktail...")
        threading.Thread(target=self._get_random_thread, daemon=True).start()

    def _get_random_thread(self):
        data = self.api.get_random_cocktail()
        self.root.after(0, lambda: self.display_results(data, "Random Cocktail"))

    def toggle_favorite(self):
        if not self.current_cocktail: return
        cocktail_id = self.current_cocktail.id
        if self.favorites_manager.is_favorite(cocktail_id):
            self.favorites_manager.remove_favorite(cocktail_id)
        else:
            self.favorites_manager.add_favorite(cocktail_id, self.current_cocktail.name)
        self.update_favorite_button()

    def update_favorite_button(self):
        for widget in self.favorite_button_frame.winfo_children(): widget.destroy()
        if not self.current_cocktail: return
        if self.favorites_manager.is_favorite(self.current_cocktail.id):
            ModernButton(self.favorite_button_frame, "Unfavorite", self.toggle_favorite, bg_color=self.COLORS['favorite'], hover_color=self.COLORS['favorite_hover'], text_color="white", width=110, height=30).pack()
        else:
            ModernButton(self.favorite_button_frame, "Favorite", self.toggle_favorite, bg_color=self.COLORS['accent'], text_color="white", width=110, height=30).pack()
            
    def show_favorites(self):
        favorites = self.favorites_manager.get_all_favorites()
        if not favorites:
            messagebox.showinfo("No Favorites", "No favorites saved yet!")
            return
        threading.Thread(target=self._show_favorites_thread, daemon=True).start()

    def _show_favorites_thread(self):
        favorites = self.favorites_manager.get_all_favorites()
        favorite_drinks = []
        for cocktail_id in favorites.keys():
            data = self.api.get_cocktail_by_id(cocktail_id)
            if data and 'drinks' in data and data['drinks']:
                favorite_drinks.append(data['drinks'][0])
        self.root.after(0, lambda: self.display_results({'drinks': favorite_drinks}, "Your Favorites"))

    def display_results(self, data, title):
        self.results_listbox.delete(0, tk.END)
        self.name_label.config(text="")
        for w in self.details_frame.winfo_children(): w.destroy()
        self.ingredients_text.config(state='normal'); self.ingredients_text.delete('1.0', tk.END); self.ingredients_text.config(state='disabled')
        self.instructions_text.config(state='normal'); self.instructions_text.delete('1.0', tk.END); self.instructions_text.config(state='disabled')
        self.image_label.config(image='', text='No image', bg="white")
        self.current_results = []
        self.current_cocktail = None
        self.update_favorite_button()

        if not data or 'drinks' not in data or not data['drinks']:
            messagebox.showinfo("No Results", "No safe cocktails found")
            return

        drinks = data['drinks']
        for drink in drinks:
            self.results_listbox.insert(tk.END, drink.get('strDrink', 'Unknown'))
        self.current_results = drinks
        if drinks:
            self.results_listbox.selection_set(0)
            self.root.after(50, lambda: self.on_cocktail_select(None))
        self.status_var.set(f"{len(drinks)} results - {title}")

    def on_cocktail_select(self, event):
        selection = self.results_listbox.curselection()
        if not selection: return
        index = selection[0]
        drink_data = self.current_results[index]

        if 'strInstructions' not in drink_data:
            threading.Thread(target=self._fetch_full_details_thread, args=(drink_data.get('idDrink'),), daemon=True).start()
            return

        cocktail = Cocktail(drink_data)
        self.current_cocktail = cocktail
        self.display_cocktail_details(cocktail)
        self.update_favorite_button()
        threading.Thread(target=self._load_image_thread, args=(cocktail.image_url,), daemon=True).start()

    def _fetch_full_details_thread(self, drink_id):
        data = self.api.get_cocktail_by_id(drink_id)
        if data and 'drinks' in data:
            self.root.after(0, lambda: self._on_full_details_ready(data['drinks'][0]))

    def _on_full_details_ready(self, drink_data):
        cocktail = Cocktail(drink_data)
        self.current_cocktail = cocktail
        self.display_cocktail_details(cocktail)
        self.update_favorite_button()
        threading.Thread(target=self._load_image_thread, args=(cocktail.image_url,), daemon=True).start()

    def display_cocktail_details(self, cocktail):
        self.name_label.config(text=f"{cocktail.name}")
        for widget in self.details_frame.winfo_children(): widget.destroy()

        info_items = [("Category", cocktail.category), ("Type", cocktail.alcoholic), ("Glass", cocktail.glass)]
        for i, (label, value) in enumerate(info_items):
            card = tk.Frame(self.details_frame, bg="white", padx=8, pady=8)
            card.grid(row=i//2, column=i%2, padx=6, pady=6, sticky='ew')
            tk.Label(card, text=label, bg="white", fg="grey", font=('Arial', 8)).pack(fill=tk.X)
            tk.Label(card, text=value, bg="white", fg="black", font=('Arial', 10, 'bold')).pack(fill=tk.X)

        self.ingredients_text.config(state='normal')
        self.ingredients_text.delete('1.0', tk.END)
        for ing in cocktail.ingredients: self.ingredients_text.insert(tk.END, f" - {ing.upper()}\n")
        self.ingredients_text.config(state='disabled')

        self.instructions_text.config(state='normal')
        self.instructions_text.delete('1.0', tk.END)
        self.instructions_text.insert('1.0', cocktail.instructions.upper())
        self.instructions_text.config(state='disabled')

    def _load_image_thread(self, url):
        if not url: return
        try:
            context = ssl._create_unverified_context()
            import urllib.request
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req, context=context, timeout=10) as u:
                raw_data = u.read()
            
            img = Image.open(BytesIO(raw_data))
            img.thumbnail((350, 350), Image.Resampling.LANCZOS)
            photo = ImageTk.PhotoImage(img)
            self.root.after(0, lambda: self._set_image(photo))
        except Exception as e:
            print(f"Image Error: {e}")
            pass

    def _set_image(self, photo):
        self.image_label.config(image=photo, text='', bg="white")
        self.image_label.image = photo

# Run
def main():
    root = tk.Tk()
    app = CocktailApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()