import tkinter as tk
from tkinter import messagebox
from tkcalendar import DateEntry
import json
import os
from datetime import datetime
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import random

# ---------------- FILES ----------------
USER_FILE = "users.json"
if not os.path.exists(USER_FILE):
    with open(USER_FILE, "w") as f:
        json.dump({}, f)

# ---------------- COLORS ----------------
BG_COLOR = "#F0F9FF"
CARD_COLOR = "#FFFFFF"
TEXT = "#000000"
PRIMARY = "#3A86FF"
SECONDARY = "#8338EC"
INPUT_COLOR = "#F1FAFF"
SUCCESS = "#06D6A0"
RECOMMEND_COLOR = "#FF6B6B"

# ---------------- GLOBAL ----------------
current_user = ""
tasks = []

# ---------------- FILE FUNCTIONS ----------------
def load_users():
    with open(USER_FILE, "r") as f:
        return json.load(f)

def save_users(users):
    with open(USER_FILE, "w") as f:
        json.dump(users, f, indent=4)

def load_tasks():
    global tasks
    users = load_users()
    tasks = users.get(current_user, {}).get("tasks", [])
    tasks.sort(key=lambda t: datetime.strptime(t['date'], "%m/%d/%y"))
    return tasks

def save_tasks(tasks):
    users = load_users()
    if current_user not in users:
        users[current_user] = {"password": "", "tasks": []}
    users[current_user]["tasks"] = tasks
    save_users(users)

# ---------------- CLEAR ----------------
def clear():
    for widget in root.winfo_children():
        widget.destroy()

# ---------------- AI PRIORITY ----------------
def ai_priority(task):
    if isinstance(task, dict) and "priority" in task:
        return task["priority"]
    try:
        d = datetime.strptime(task, "%m/%d/%y")
        days = (d - datetime.now()).days
        if days <= 1:
            return "🔥 High"
        elif days <= 3:
            return "⚡ Medium"
        else:
            return "🌿 Low"
    except:
        return "🌿 Low"

# ---------------- AI RECOMMEND ----------------
def ai_recommend():
    pending_tasks = [t for t in tasks if t["status"] == "Pending"]
    if not pending_tasks:
        return None
    pending_tasks.sort(key=lambda t: (datetime.strptime(t['date'], "%m/%d/%y") - datetime.now()).days)
    task = pending_tasks[0]
    reminders = [
        f"🌟 Hey! Don't forget '{task['title']}' today! You got this 💪",
        f"🚀 Time to tackle '{task['title']}'! Let's go!",
        f"🌈 Almost there! Focus on '{task['title']}'!",
        f"💡 Quick reminder: complete '{task['title']}'!"
    ]
    task["ai_message"] = random.choice(reminders)
    return task

# ---------------- LOGIN ----------------
def login_page():
    clear()
    frame = tk.Frame(root, bg=BG_COLOR)
    frame.pack(fill="both", expand=True)
    card = tk.Frame(frame, bg=CARD_COLOR, padx=70, pady=70, bd=2, relief="ridge")
    card.place(relx=0.5, rely=0.5, anchor="center")

    tk.Label(card, text="Smart Task Manager AI 🤖", font=("Segoe UI", 34, "bold"), bg=CARD_COLOR, fg=PRIMARY).pack(pady=20)
    tk.Label(card, text="Username", font=("Segoe UI", 18, "bold"), bg=CARD_COLOR, fg=SECONDARY).pack(anchor="w")
    username_entry = tk.Entry(card, font=("Segoe UI", 18), width=28, bg=INPUT_COLOR,
                              highlightthickness=2, highlightbackground=PRIMARY)
    username_entry.pack(pady=12)

    tk.Label(card, text="Password", font=("Segoe UI", 18, "bold"), bg=CARD_COLOR, fg=SECONDARY).pack(anchor="w")
    password_entry = tk.Entry(card, show="*", font=("Segoe UI", 18), width=28, bg=INPUT_COLOR,
                              highlightthickness=2, highlightbackground=PRIMARY)
    password_entry.pack(pady=12)

    def login():
        global current_user, tasks
        users = load_users()
        username_val = username_entry.get()
        password_val = password_entry.get()
        if username_val in users and users[username_val]["password"] == password_val:
            current_user = username_val
            tasks = users[current_user].get("tasks", [])
            dashboard_page()
        else:
            messagebox.showerror("Login Error", "Incorrect login")

    tk.Button(card, text="Login 🚀", command=login, font=("Segoe UI", 18, "bold"),
              bg=SUCCESS, fg="white", width=18, padx=10, pady=6).pack(pady=15)
    tk.Button(card, text="Create Account ✨", command=signup_page, font=("Segoe UI", 16),
              bg=SECONDARY, fg="white", width=18, padx=10, pady=6).pack()

# ---------------- SIGNUP ----------------
def signup_page():
    clear()
    frame = tk.Frame(root, bg=BG_COLOR)
    frame.pack(fill="both", expand=True)
    card = tk.Frame(frame, bg=CARD_COLOR, padx=70, pady=70, bd=2, relief="ridge")
    card.place(relx=0.5, rely=0.5, anchor="center")

    tk.Label(card, text="Create Your Account ✨", font=("Segoe UI", 34, "bold"), bg=CARD_COLOR, fg=SECONDARY).pack(pady=20)
    tk.Label(card, text="Username", font=("Segoe UI", 18, "bold"), bg=CARD_COLOR, fg=PRIMARY).pack(anchor="w")
    username_entry = tk.Entry(card, font=("Segoe UI", 18), width=28, bg="#FFF5F5",
                              highlightthickness=2, highlightbackground=PRIMARY)
    username_entry.pack(pady=12)
    tk.Label(card, text="Password", font=("Segoe UI", 18, "bold"), bg=CARD_COLOR, fg=PRIMARY).pack(anchor="w")
    password_entry = tk.Entry(card, show="*", font=("Segoe UI", 18), width=28, bg="#FFF5F5",
                              highlightthickness=2, highlightbackground=PRIMARY)
    password_entry.pack(pady=12)

    def signup():
        users = load_users()
        username_val = username_entry.get()
        password_val = password_entry.get()
        if username_val == "" or password_val == "":
            messagebox.showerror("Error", "Fill all fields")
            return
        if username_val in users:
            messagebox.showerror("Error", "User already exists")
            return
        users[username_val] = {"password": password_val, "tasks": []}
        save_users(users)
        messagebox.showinfo("Success", "Account created!")
        login_page()

    tk.Button(card, text="Create Account 🚀", command=signup, font=("Segoe UI", 18, "bold"),
              bg=PRIMARY, fg="white", width=18, padx=10, pady=6).pack(pady=15)
    tk.Button(card, text="Back to Login 🔙", command=login_page, font=("Segoe UI", 16),
              bg=SECONDARY, fg="white", width=18, padx=10, pady=6).pack()

# ---------------- CREATE TASK ----------------
def create_task_page():
    clear()
    frame = tk.Frame(root, bg=BG_COLOR)
    frame.pack(fill="both", expand=True)
    tk.Label(frame, text="Add Task ✍️", font=("Arial", 26, "bold"), bg=BG_COLOR, fg=TEXT).pack(pady=20)

    card = tk.Frame(frame, bg=CARD_COLOR)
    card.pack(pady=10, padx=40, fill="x")
    tk.Label(card, text="Task Title", font=("Arial", 15, "bold"), bg=CARD_COLOR).pack(anchor="w", padx=20, pady=5)
    title_entry = tk.Entry(card, font=("Arial", 14), bg=INPUT_COLOR, highlightthickness=2, highlightbackground=PRIMARY)
    title_entry.pack(fill="x", padx=20, pady=5)

    tk.Label(card, text="Description", font=("Arial", 15, "bold"), bg=CARD_COLOR).pack(anchor="w", padx=20, pady=5)
    desc_entry = tk.Entry(card, font=("Arial", 14), bg=INPUT_COLOR, highlightthickness=2, highlightbackground=PRIMARY)
    desc_entry.pack(fill="x", padx=20, pady=5)

    tk.Label(card, text="Select Due Date", font=("Arial", 15, "bold"), bg=CARD_COLOR).pack(anchor="w", padx=20, pady=5)
    due_date = DateEntry(card, font=("Arial", 13), width=20, background=PRIMARY, foreground="white", borderwidth=2)
    due_date.pack(padx=20, pady=10, anchor="w")

    tk.Label(card, text="Select Priority", font=("Arial", 15, "bold"), bg=CARD_COLOR).pack(anchor="w", padx=20, pady=5)
    priority_var = tk.StringVar()
    priority_var.set("🌿 Low")
    priority_menu = tk.OptionMenu(card, priority_var, "🔥 High", "⚡ Medium", "🌿 Low")
    priority_menu.config(font=("Arial", 13), bg=INPUT_COLOR, width=10)
    priority_menu.pack(padx=20, pady=5, anchor="w")

    def save_task():
        global tasks
        task_title = title_entry.get()
        task_desc = desc_entry.get()
        task_date = due_date.get()
        task_priority = priority_var.get()
        if task_title:
            tasks.append({"title": task_title, "desc": task_desc, "date": task_date,
                          "status": "Pending", "priority": task_priority})
            save_tasks(tasks)
            dashboard_page()

    def delete_task():
        title_entry.delete(0, tk.END)
        desc_entry.delete(0, tk.END)
        priority_var.set("🌿 Low")
        messagebox.showinfo("Deleted 🗑️", "Task input cleared!")

    tk.Button(frame, text="Add Task ✅", command=save_task, font=("Arial", 14, "bold"),
              bg=PRIMARY, fg="white", padx=20, pady=8).pack(pady=10)
    tk.Button(frame, text="Delete Task 🗑️", command=delete_task, font=("Arial", 14, "bold"),
              bg=RECOMMEND_COLOR, fg="white", padx=20, pady=8).pack(pady=10)
    tk.Button(frame, text="Back 🔙", command=dashboard_page, font=("Arial", 14, "bold"),
              bg=SECONDARY, fg="white", padx=20, pady=8).pack(pady=10)

# ---------------- DASHBOARD ----------------
def dashboard_page():
    clear()
    global tasks
    tasks = load_tasks()
    frame = tk.Frame(root, bg=BG_COLOR)
    frame.pack(fill="both", expand=True)

    # ---------------- Welcome scroll message ----------------
    canvas_welcome = tk.Canvas(frame, height=40, bg=BG_COLOR, highlightthickness=0)
    canvas_welcome.pack(fill="x")
    welcome_text = f"🌟 Welcome {current_user}! Keep up the good work! 🚀    " * 10
    text_id = canvas_welcome.create_text(0, 20, text=welcome_text, anchor="w", font=("Arial", 14, "bold"), fill=PRIMARY)
    def scroll_text():
        canvas_welcome.move(text_id, -2, 0)
        x1, y1, x2, y2 = canvas_welcome.bbox(text_id)
        if x2 < 0:
            canvas_welcome.move(text_id, canvas_welcome.winfo_width()+x2, 0)
        canvas_welcome.after(50, scroll_text)
    scroll_text()

    # Header
    header_frame = tk.Frame(frame, bg=BG_COLOR)
    header_frame.pack(fill="x", pady=10)
    tk.Label(header_frame, text="Dashboard", font=("Arial", 28, "bold"), bg=BG_COLOR, fg=TEXT).pack(side="left", padx=20, pady=10)
    tk.Button(header_frame, text="Add Task ✍️", command=create_task_page, bg=PRIMARY, fg="white",
              font=("Arial", 14, "bold"), padx=20, pady=8).pack(side="right", padx=20)
    tk.Button(header_frame, text="Analytics 📊", command=analytics_page, bg=SECONDARY, fg="white",
              font=("Arial", 14, "bold"), padx=20, pady=8).pack(side="right", padx=10)

    recommended_task = ai_recommend()

    # Scrollable frame for tasks
    canvas = tk.Canvas(frame, bg=BG_COLOR)
    scrollbar = tk.Scrollbar(frame, orient="vertical", command=canvas.yview)
    scroll_frame = tk.Frame(canvas, bg=BG_COLOR)
    scroll_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
    canvas.create_window((0,0), window=scroll_frame, anchor="nw")
    canvas.configure(yscrollcommand=scrollbar.set)
    canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    if not tasks:
        tk.Label(scroll_frame, text="No tasks found.", font=("Arial", 16), bg=BG_COLOR).pack(pady=20)
        return

    # Group tasks by date
    tasks_by_date = {}
    for task in tasks:
        tasks_by_date.setdefault(task["date"], []).append(task)

    for date_str, day_tasks in tasks_by_date.items():
        tk.Label(scroll_frame, text=date_str, font=("Arial", 20, "bold"), bg=BG_COLOR, fg=PRIMARY).pack(anchor="w", padx=20, pady=(10,5))
        for task in day_tasks:
            priority = ai_priority(task)
            card_color = {"🔥 High":"#FF4C4C","⚡ Medium":"#FFB74C","🌿 Low":"#6BCB77"}[priority]
            
            # Full-width rectangular card
            card = tk.Frame(scroll_frame, bg=CARD_COLOR, padx=10, pady=10, bd=3, relief="ridge")
            card.pack(fill="x", padx=40, pady=5)

            border = tk.Frame(card, bg=card_color, width=10)
            border.pack(side="left", fill="y", padx=(0,10))

            content = tk.Frame(card, bg=CARD_COLOR)
            content.pack(side="left", fill="both", expand=True)

            tk.Label(content, text=task["title"], font=("Arial", 16, "bold"), bg=CARD_COLOR).pack(anchor="w")
            tk.Label(content, text=task["desc"], font=("Arial", 12), bg=CARD_COLOR).pack(anchor="w")
            tk.Label(content, text=f"Due: {task['date']} | Priority: {priority}", font=("Arial", 12, "italic"),
                     bg=CARD_COLOR, fg=PRIMARY).pack(anchor="w")
            if recommended_task and task["title"] == recommended_task["title"]:
                tk.Label(content, text=recommended_task.get("ai_message", "🌟 Recommended!"),
                         font=("Arial", 12, "bold"), bg=CARD_COLOR, fg=RECOMMEND_COLOR).pack(anchor="w")
            tk.Label(content, text=f"Status: {task['status']}", font=("Arial", 12, "bold"), bg=CARD_COLOR).pack(anchor="w", pady=5)

            def mark_done(i=tasks.index(task)):
                tasks[i]["status"] = "Completed"
                save_tasks(tasks)
                dashboard_page()

            def delete_task_dash(i=tasks.index(task)):
                confirm = messagebox.askyesno("Delete Task 🗑️", f"Are you sure you want to delete '{task['title']}'?")
                if confirm:
                    tasks.pop(i)
                    save_tasks(tasks)
                    dashboard_page()

            btn_frame = tk.Frame(content, bg=CARD_COLOR)
            btn_frame.pack(anchor="e", pady=5)
            tk.Button(btn_frame, text="Completed ✅", command=mark_done, bg=SUCCESS, fg="white").pack(side="left", padx=5)
            tk.Button(btn_frame, text="Delete 🗑️", command=delete_task_dash, bg=RECOMMEND_COLOR, fg="white").pack(side="left", padx=5)

# ---------------- ANALYTICS ----------------
def analytics_page():
    clear()
    frame = tk.Frame(root, bg=BG_COLOR)
    frame.pack(fill="both", expand=True)

    tk.Label(frame, text="Analytics 📊", font=("Arial", 28, "bold"), bg=BG_COLOR, fg=TEXT).pack(pady=20)

    high = sum(1 for t in tasks if ai_priority(t) == "🔥 High")
    medium = sum(1 for t in tasks if ai_priority(t) == "⚡ Medium")
    low = sum(1 for t in tasks if ai_priority(t) == "🌿 Low")
    completed = sum(1 for t in tasks if t["status"] == "Completed")
    pending = sum(1 for t in tasks if t["status"] == "Pending")

    fig = Figure(figsize=(10,5), dpi=100)
    ax1 = fig.add_subplot(121)
    ax2 = fig.add_subplot(122)

    sizes = [high, medium, low]
    colors = ["#FF4C4C","#FFB74C","#6BCB77"]
    labels = ["High","Medium","Low"]
    explode = [0.05]*3
    ax1.pie(sizes, colors=colors, explode=explode, startangle=90, autopct=lambda p: f'{p:.1f}%')
    ax1.set_title("Priority Breakdown", fontsize=14)
    ax1.legend(labels, loc="upper right")

    sizes2 = [completed, pending]
    colors2 = [SUCCESS, PRIMARY]
    labels2 = ["Completed","Pending"]
    explode2 = [0.05]*2
    ax2.pie(sizes2, colors=colors2, explode=explode2, startangle=90, autopct=lambda p: f'{p:.1f}%')
    ax2.set_title("Status Overview", fontsize=14)
    ax2.legend(labels2, loc="upper right")

    chart = FigureCanvasTkAgg(fig, frame)
    chart.get_tk_widget().pack(pady=30, fill="both", expand=True)

    tk.Button(frame, text="Back 🔙", bg=PRIMARY, fg="white",
              font=("Arial", 14, "bold"), padx=20, pady=8, command=dashboard_page).pack(pady=10)

# ---------------- START ----------------
root = tk.Tk()
root.title("Smart Task Manager AI")
root.geometry("1200x750")
root.configure(bg=BG_COLOR)
login_page()
root.mainloop()
