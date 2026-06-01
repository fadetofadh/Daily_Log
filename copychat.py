import datetime
import locale
import tkinter as tk
from tkinter import messagebox
import pyperclip

# Set the date formatting to Indonesian
try:
    locale.setlocale(locale.LC_TIME, "id_ID.utf8")
except locale.Error:
    try:
        locale.setlocale(locale.LC_TIME, "id_ID")
    except locale.Error:
        pass


def get_indonesian_date():
    now = datetime.datetime.now()
    try:
        return now.strftime("%A, %d %B %Y")
    except Exception:
        days = {
            "Monday": "Senin",
            "Tuesday": "Selasa",
            "Wednesday": "Rabu",
            "Thursday": "Kamis",
            "Friday": "Jumat",
            "Saturday": "Sabtu",
            "Sunday": "Minggu",
        }
        months = {
            "January": "Januari",
            "February": "Februari",
            "March": "Maret",
            "April": "April",
            "May": "Mei",
            "June": "Juni",
            "July": "Juli",
            "August": "Agustus",
            "September": "September",
            "October": "Oktober",
            "November": "November",
            "December": "Desember",
        }
        day_eng = now.strftime("%A")
        month_eng = now.strftime("%B")
        return f"{days.get(day_eng, day_eng)}, {now.strftime('%d')} {months.get(month_eng, month_eng)} {now.strftime('%Y')}"


current_date_str = get_indonesian_date()
daily_records = []
todays_note = ""


def update_time_and_session():
    """Automatically calculates the session and default 15-min intervals if auto-sync is on."""
    now = datetime.datetime.now()

    # 1. Only auto-switch session if the user isn't overriding it manually
    if now.hour < 12:
        session_var.set("Pagi")
    else:
        session_var.set("Siang")

    # 2. Only auto-update the time slot if 'Auto Sync' checkbox is checked
    if auto_sync_var.get() == 1:
        rounded_minute = (now.minute // 15) * 15
        time_slot_string = f"{now.hour:02d}:{rounded_minute:02d}"

        if time_entry.get() != time_slot_string:
            time_entry.delete(0, tk.END)
            time_entry.insert(0, time_slot_string)

    root.after(5000, update_time_and_session)


def add_record():
    global todays_note
    session = session_var.get()
    time_slot = time_entry.get().strip()
    vip_name = vip_name_entry.get().strip()
    vip_amt = vip_amt_entry.get().strip()
    regular = regular_entry.get().strip()

    note_text = note_entry.get("1.0", tk.END).strip()
    if note_text and not todays_note:
        todays_note = note_text

    # Handle placeholders
    if vip_name == "[VIP Name/Instance]":
        vip_name = ""

    # Field validations
    if not time_slot or not regular:
        messagebox.showwarning(
            "Input Error", "Please fill in Time and Regular Visitor fields!"
        )
        return

    record = {
        "session": session,
        "time": time_slot,
        "vip_name": vip_name,
        "vip_amt": vip_amt if vip_amt else "0",
        "regular": regular,
    }
    daily_records.append(record)
    refresh_preview()

    # Clear amounts for next input, keep the VIP Name placeholder ready
    regular_entry.delete(0, tk.END)
    vip_amt_entry.delete(0, tk.END)
    vip_name_entry.delete(0, tk.END)
    on_vip_focus_out(None)


def build_final_message():
    message = f"{current_date_str}\n"
    message += f"\n{todays_note}\n\n"

    pagi_records = [r for r in daily_records if r["session"] == "Pagi"]
    siang_records = [r for r in daily_records if r["session"] == "Siang"]

    if pagi_records:
        message += "Sesi Pagi:\n"
        for r in pagi_records:
            if r["vip_name"]:
                message += f"  - {r['time']} {r['vip_name']} ({r['vip_amt']}) + ({r['regular']}) :checkmark\n"
            else:
                message += (
                    f"  - {r['time']} No VIP ({r['regular']}) :checkmark\n"
                )

    if siang_records:
        message += "\nSesi Siang:\n"
        for r in siang_records:
            if r["vip_name"]:
                message += f"  - {r['time']} {r['vip_name']} ({r['vip_amt']}) + ({r['regular']}) :checkmark\n"
            else:
                message += (
                    f"  - {r['time']} No VIP ({r['regular']}) :checkmark\n"
                )

    return message


def refresh_preview():
    preview_text.config(state=tk.NORMAL)
    preview_text.delete("1.0", tk.END)
    preview_text.insert(tk.END, build_final_message())
    preview_text.config(state=tk.DISABLED)


def copy_to_clipboard():
    if not daily_records:
        messagebox.showwarning("Empty", "No records added yet today!")
        return

    pyperclip.copy(build_final_message())
    copy_btn.config(text="✨ Entire Day Copied! ✨", bg="#4CAF50")
    root.after(
        2000, lambda: copy_btn.config(text="Copy Entire Day Text", bg="#25D366")
    )


def clear_day():
    global daily_records, todays_note
    if messagebox.askyesno(
        "Reset", "Are you sure you want to clear today's records?"
    ):
        daily_records = []
        todays_note = ""
        note_entry.delete("1.0", tk.END)
        refresh_preview()


# --- Placeholder Logic ---
def on_vip_focus_in(event):
    if vip_name_entry.get() == "[VIP Name/Instance]":
        vip_name_entry.delete(0, tk.END)
        vip_name_entry.config(fg="black")


def on_vip_focus_out(event):
    if not vip_name_entry.get().strip():
        vip_name_entry.insert(0, "[VIP Name/Instance]")
        vip_name_entry.config(fg="grey")


# --- UI Setup ---
root = tk.Tk()
root.title("Compounding Chat Formatter")
root.geometry("480x680")
root.config(padx=15, pady=15)

f_inputs = tk.Frame(root)
f_inputs.pack(fill="x")

# Session
tk.Label(f_inputs, text="Sesi:", font=("Arial", 9, "bold")).grid(
    row=0, column=0, sticky="w"
)
session_var = tk.StringVar(value="Pagi")
tk.Radiobutton(
    f_inputs, text="Sesi Pagi", variable=session_var, value="Pagi"
).grid(row=0, column=1, sticky="w")
tk.Radiobutton(
    f_inputs, text="Sesi Siang", variable=session_var, value="Siang"
).grid(row=0, column=2, sticky="w")

# Time Slot with Freeze Checkbox
tk.Label(f_inputs, text="Masuk Jam:", font=("Arial", 9, "bold")).grid(
    row=1, column=0, sticky="w", pady=5
)
time_entry = tk.Entry(f_inputs, width=10)
time_entry.grid(row=1, column=1, sticky="w", pady=5)

auto_sync_var = tk.IntVar(value=1)
chk_sync = tk.Checkbutton(f_inputs, text="Auto Sync Clock", variable=auto_sync_var)
chk_sync.grid(row=1, column=2, sticky="w", padx=5)

# VIP Section Split
tk.Label(f_inputs, text="Invitation:", font=("Arial", 9, "bold")).grid(
    row=2, column=0, sticky="w", pady=5
)
vip_name_entry = tk.Entry(f_inputs, width=22, fg="grey")
vip_name_entry.insert(0, "Nama Invitation")
vip_name_entry.bind("<FocusIn>", on_vip_focus_in)
vip_name_entry.bind("<FocusOut>", on_vip_focus_out)
vip_name_entry.grid(row=2, column=1, sticky="w", pady=5)

tk.Label(f_inputs, text="Jumlah:", font=("Arial", 9, "bold")).grid(
    row=2, column=2, sticky="e", pady=5, padx=(5, 2)
)
vip_amt_entry = tk.Entry(f_inputs, width=6)
vip_amt_entry.grid(row=2, column=3, sticky="w", pady=5)

# Regular Visitors
tk.Label(f_inputs, text="Regular:", font=("Arial", 9, "bold")).grid(
    row=3, column=0, sticky="w", pady=5
)
regular_entry = tk.Entry(f_inputs, width=10)
regular_entry.grid(row=3, column=1, sticky="w", pady=5)

# Note
tk.Label(f_inputs, text="Today's Note:", font=("Arial", 9, "bold")).grid(
    row=4, column=0, sticky="w", pady=5
)
note_entry = tk.Text(f_inputs, height=8, width=32)
note_entry.grid(row=4, column=1, columnspan=3, sticky="w", pady=5)

# Buttons & Live Preview
tk.Button(
    root,
    text="➕ Add to Today's List",
    bg="#007BFF",
    fg="white",
    font=("Arial", 10, "bold"),
    command=add_record,
).pack(fill="x", pady=10)

tk.Label(root, text="Live WhatsApp Preview:", font=("Arial", 9, "bold")).pack(
    anchor="w"
)
preview_text = tk.Text(
    root, height=12, width=55, bg="#F0F0F0", state=tk.DISABLED
)
preview_text.pack(fill="both", expand=True, pady=5)

copy_btn = tk.Button(
    root,
    text="Copy Entire Day Text",
    bg="#25D366",
    fg="white",
    font=("Arial", 10, "bold"),
    command=copy_to_clipboard,
)
copy_btn.pack(fill="x", pady=(5, 2))

tk.Button(
    root,
    text="🗑️ Clear / Reset Day",
    bg="#DC3545",
    fg="white",
    font=("Arial", 8),
    command=clear_day,
).pack(anchor="e", pady=2)

update_time_and_session()
refresh_preview()
root.mainloop()