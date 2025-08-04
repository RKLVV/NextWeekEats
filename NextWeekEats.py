import tkinter as tk
from tkinter import simpledialog, messagebox, Toplevel, Text, StringVar, OptionMenu
import json
import os
import datetime
import random

DATA_FILE = "dishes.json"

# Health rating colors
health_colors = {
    "A": "#00cc44", "B": "#66cc00", "C": "#cccc00",
    "D": "#ff9933", "E": "#ff3300", "F": "#cc0000"
}

# Load or initialize dish data
def load_dishes():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    return {}

def save_dishes(dishes):
    with open(DATA_FILE, "w") as f:
        json.dump(dishes, f, indent=4)

# Show user guide
def show_user_guide():
    guide = (
        "NextWeekEats – Quick Start Guide\n\n"
        "Purpose:\nPlan your weekly meals with smart suggestions based on your preferences, ratings, and healthiness.\n\n"
        "How to Use:\n"
        "1. Add a Dish: Enter dish name, frequency rating (1–5), health rating (A–F), and notes.\n"
        "2. View & Manage Dishes: Rate dishes, edit health rating, add notes, or delete.\n"
        "3. Weekly Suggestions: Click 'Refresh Suggestions' to get 7 dishes avoiding repeats from the last 2 weeks.\n"
        "4. Suggestions Table: Shows dish name, health rating, last suggested date, and notes link."
    )
    messagebox.showinfo("User Guide", guide)

# Add a new dish with a single form
def add_dish():
    form_win = Toplevel(root)
    form_win.title("Add Dish")
    form_win.configure(bg=bg_color)

    tk.Label(form_win, text="Dish Name:", bg=bg_color, fg=fg_color).grid(row=0, column=0, sticky="w")
    name_entry = tk.Entry(form_win, width=30)
    name_entry.grid(row=0, column=1)

    tk.Label(form_win, text="Frequency Rating (1–5):", bg=bg_color, fg=fg_color).grid(row=1, column=0, sticky="w")
    freq_var = tk.StringVar(value="3")
    freq_menu = OptionMenu(form_win, freq_var, "1", "2", "3", "4", "5")
    freq_menu.configure(bg=button_bg, fg=fg_color)
    freq_menu.grid(row=1, column=1)

    tk.Label(form_win, text="Health Rating (A–F):", bg=bg_color, fg=fg_color).grid(row=2, column=0, sticky="w")
    health_var = tk.StringVar(value="C")
    health_menu = OptionMenu(form_win, health_var, *health_colors.keys())
    health_menu.configure(bg=button_bg, fg=fg_color)
    health_menu.grid(row=2, column=1)

    tk.Label(form_win, text="Notes:", bg=bg_color, fg=fg_color).grid(row=3, column=0, sticky="nw")
    notes_text = Text(form_win, width=30, height=5, bg=bg_color, fg=fg_color, insertbackground=fg_color)
    notes_text.grid(row=3, column=1)

    def save_new_dish():
        name = name_entry.get().strip()
        if not name:
            messagebox.showerror("Error", "Dish name is required.")
            return
        if name in dishes:
            messagebox.showinfo("Info", "Dish already exists.")
            return
        dishes[name] = {
            "rating": int(freq_var.get()),
            "last_suggested": None,
            "notes": notes_text.get("1.0", "end-1c"),
            "health": health_var.get()
        }
        save_dishes(dishes)
        form_win.destroy()
        refresh_suggestions()

    tk.Button(form_win, text="Save", command=save_new_dish, bg=button_bg, fg=fg_color).grid(row=4, column=1, pady=5)

# Suggest dishes for the week
def suggest_dishes():
    today = datetime.date.today()
    two_weeks_ago = today - datetime.timedelta(days=14)

    eligible = [
        (name, data) for name, data in dishes.items()
        if not data["last_suggested"] or datetime.date.fromisoformat(data["last_suggested"]) <= two_weeks_ago
    ]

    if len(eligible) < 7:
        eligible = list(dishes.items())

    eligible.sort(key=lambda x: x[1]["rating"], reverse=True)
    random.shuffle(eligible)

    suggestions = eligible[:7]
    for name, _ in suggestions:
        dishes[name]["last_suggested"] = today.isoformat()

    save_dishes(dishes)
    return [name for name, _ in suggestions]

# Display current week's dishes in a table
def update_suggestion_grid():
    for widget in suggestion_frame.winfo_children():
        widget.destroy()

    if not dishes:
        tk.Label(suggestion_frame, text="No dishes in the database. Please add a dish.",
                 font=("Arial", 12), bg=bg_color, fg=fg_color).pack(pady=10)
        return

    headers = ["Dish", "Health", "Last Suggested", "Notes"]
    for col, text in enumerate(headers):
        tk.Label(suggestion_frame, text=text, font=("Arial", 12, "bold"),
                 bg=bg_color, fg=fg_color, relief="ridge", borderwidth=2, padx=5, pady=5).grid(row=0, column=col, sticky="nsew")

    for i, dish in enumerate(current_suggestions, start=1):
        data = dishes[dish]
        health = data.get("health", "C")
        color = health_colors.get(health, "#cccccc")
        last_date = data.get("last_suggested", "Never")

        tk.Label(suggestion_frame, text=dish, font=("Arial", 12, "bold"),
                 bg=bg_color, fg=fg_color, relief="solid", borderwidth=1).grid(row=i, column=0, sticky="w", padx=5, pady=2)

        tk.Label(suggestion_frame, text=health, bg=color, fg="white", width=2,
                 relief="solid", borderwidth=1).grid(row=i, column=1, padx=5)

        tk.Label(suggestion_frame, text=last_date, bg=bg_color, fg=fg_color,
                 relief="solid", borderwidth=1).grid(row=i, column=2, padx=5)

        tk.Button(suggestion_frame, text="Notes", command=lambda n=dish: open_notes_window(n),
                  bg=button_bg, fg=fg_color).grid(row=i, column=3, padx=5)

# Update rating
def update_rating(name, rating):
    dishes[name]["rating"] = rating
    save_dishes(dishes)

# Update health rating
def update_health(name, value, label):
    dishes[name]["health"] = value
    label.config(bg=health_colors.get(value, "#cccccc"), text=value)
    save_dishes(dishes)

# Notes window
def open_notes_window(dish_name):
    notes_win = Toplevel(root)
    notes_win.title(f"Notes for {dish_name}")
    notes_win.configure(bg=bg_color)

    text = Text(notes_win, width=40, height=10, bg=bg_color, fg=fg_color, insertbackground=fg_color)
    text.pack(padx=10, pady=10)

    existing_notes = dishes[dish_name].get("notes", "")
    text.insert("1.0", existing_notes)

    def save_notes():
        dishes[dish_name]["notes"] = text.get("1.0", "end-1c")
        save_dishes(dishes)
        notes_win.destroy()

    tk.Button(notes_win, text="Save", command=save_notes, bg=button_bg, fg=fg_color).pack(pady=5)


# Show dish list in a new window
def show_dish_list():
    list_win = Toplevel(root)
    list_win.title("Dish List")
    list_win.configure(bg=bg_color)

    sorted_dishes = sorted(dishes.items())

    for i, (name, data) in enumerate(sorted_dishes):
        tk.Label(list_win, text=name, bg=bg_color, fg=fg_color).grid(row=i, column=0, sticky="w", padx=5, pady=2)

        slider = tk.Scale(
            list_win,
            from_=1,
            to=5,
            orient="horizontal",
            length=100,
            bg=bg_color,
            fg=fg_color,
            troughcolor="#666666",
            highlightthickness=0,
            showvalue=False,
            command=lambda val, n=name: update_rating(n, int(val))
        )
        slider.set(data["rating"])
        slider.grid(row=i, column=1, padx=5)

        notes_btn = tk.Button(
            list_win,
            text="Notes",
            command=lambda n=name: open_notes_window(n),
            bg=button_bg,
            fg=fg_color
        )
        notes_btn.grid(row=i, column=2, padx=5)

        del_btn = tk.Button(
            list_win,
            text="Delete",
            command=lambda n=name: [delete_dish(n), list_win.destroy(), show_dish_list()],
            bg=button_bg,
            fg=fg_color
        )
        del_btn.grid(row=i, column=3, padx=5)

        health = data.get("health", "C")
        color = health_colors.get(health, "#cccccc")
        health_label = tk.Label(list_win, text=health, bg=color, fg="white", width=2)
        health_label.grid(row=i, column=4, padx=5)

        health_var = tk.StringVar(value=health)
        health_menu = tk.OptionMenu(list_win, health_var, *health_colors.keys(),
                                    command=lambda val, n=name, lbl=health_label: update_health(n, val, lbl))
        health_menu.configure(bg=button_bg, fg=fg_color, highlightthickness=0)
        health_menu.grid(row=i, column=5, padx=5)

# Refresh suggestions and update grid
def refresh_suggestions():
    global current_suggestions
    current_suggestions = suggest_dishes()
    update_suggestion_grid()

# Dark mode colors
bg_color = "#2e2e2e"
fg_color = "#ffffff"
button_bg = "#444444"

# Main app window
root = tk.Tk()
root.title("NextWeekEats")
root.configure(bg=bg_color)

dishes = load_dishes()
current_suggestions = suggest_dishes()

# Layout frames
top_frame = tk.Frame(root, bg=bg_color)
top_frame.grid(row=0, column=0, sticky="w", padx=10, pady=5)
tk.Button(top_frame, text="User Guide", command=show_user_guide, bg=button_bg, fg=fg_color, font=("Arial", 8)).pack(anchor="w")

right_frame = tk.Frame(root, bg=bg_color)
right_frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=10)

tk.Label(right_frame, text="This Week's Dishes:", font=("Arial", 14, "bold"),
         bg=bg_color, fg=fg_color).pack(pady=5, anchor="w")

suggestion_frame = tk.Frame(right_frame, bg=bg_color, bd=2, relief="groove")
suggestion_frame.pack(pady=5, anchor="w", fill="x")

update_suggestion_grid()

# Buttons at the bottom
button_frame = tk.Frame(root, bg=bg_color)
button_frame.grid(row=2, column=0, pady=10)

tk.Button(button_frame, text="Add Dish", command=add_dish, bg=button_bg, fg=fg_color).pack(side="left", padx=10)
tk.Button(button_frame, text="View Dish List", command=show_dish_list, bg=button_bg, fg=fg_color).pack(side="left", padx=10)
tk.Button(button_frame, text="Refresh Suggestions", command=refresh_suggestions, bg=button_bg, fg=fg_color).pack(side="left", padx=10)

# Start the application
root.mainloop()
