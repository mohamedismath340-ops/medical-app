import importlib
import csv
from datetime import datetime, timedelta
import json
import os
import re
import shutil
import sqlite3
import traceback
import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog, ttk
import urllib.parse

# 🟢 MOBILE API SERVER BACKGROUND EXECUTION 🟢
import subprocess
import sys
import atexit

server_process = None

def start_mobile_server():
    global server_process
    try:
        CREATE_NO_WINDOW = 0x08000000
        server_process = subprocess.Popen(
            ["python", "mobile_server.py"],
            creationflags=CREATE_NO_WINDOW
        )
        print("🟢 Mobile API Server Started Successfully in Background!")
    except Exception as e:
        print(f"Error starting Mobile Server: {e}")

def stop_mobile_server():
    global server_process
    if server_process:
        server_process.terminate()
        print("🔴 Mobile API Server Stopped!")

atexit.register(stop_mobile_server)
# ----------------------------------------------------

from database import init_db, get_db_connection
from login import LoginWindow
from tabs.pos import build_pos_tab
from tabs.returns import build_return_tab
from tabs.purchase import build_purchase_tab, save_entire_mp_invoice
from tabs.products import build_product_tab
from tabs.stock import build_stock_tab
from tabs.customer_history import build_customer_history_tab
from tabs.wanted_list import build_wanted_tab
from tabs.ai_support import build_ai_support_tab
from tabs.daily_register import build_daily_register_tab
from tabs.settings import build_settings_tab
from tabs.reports import build_reports_tab
from tabs import auto_updater
from tabs.expiry_reports import build_expiry_tab
from tabs.whatsapp_reminders import build_whatsapp_reminders_tab
from tabs.daily_cash import build_daily_cash_tab
from tabs.counter_sale_tab import build_counter_sale_tab

# --- 3. MAIN APPLICATION ---
class MediBillApp:

  def load_daily_register_data(self):
        try:
            if hasattr(self, 'daily_register_tree'):
                for row in self.daily_register_tree.get_children():
                    self.daily_register_tree.delete(row)
                
                conn = sqlite3.connect("medibill.db", timeout=30.0)
                cursor = conn.cursor()
                today_str = datetime.now().strftime("%Y-%m-%d")
                cursor.execute("SELECT id, bill_date, customer_name, total_amount, doctor_name FROM sales WHERE bill_date LIKE ?", (f"{today_str}%",))
                rows = cursor.fetchall()
                conn.close()
                
                for r in rows:
                    self.daily_register_tree.insert("", "end", values=(r[0], r[1], r[2], r[3], r[4]))
        except Exception as e:
            print(f"Error loading daily register data: {e}")

  def __init__(self, root, username, role):
    self.root = root
    self.username = username
    self.role = role
    self.root.title(
        f"MediBill - Marg ERP Layout [{username} - {role}] (Mobile Server Active)"
    )
    self.root.geometry("1900x980")
    self.root.config(bg="#d4d0c8")

    self.held_bills = {}
    self.attached_rx_path = ""

    # 🟢 BULLETPROOF DB CHECK FOR UPI AMOUNT COLUMN 🟢
    try:
        conn = sqlite3.connect("medibill.db", timeout=30.0)
        cursor = conn.cursor()
        cursor.execute("PRAGMA table_info(sales)")
        cols = [c[1] for c in cursor.fetchall()]
        if "upi_amount" not in cols:
            cursor.execute("ALTER TABLE sales ADD COLUMN upi_amount REAL DEFAULT 0.0")
        conn.commit()
        conn.close()
    except:
        pass

    top_bar = tk.Frame(root, bg="#c0c0c0", height=25)
    top_bar.pack(fill="x", side="top")
    self.lbl_summary = tk.Label(
        top_bar,
        text=(
            " Today Purchase: ₹0.00     Today Sales: ₹0.00     Cash Sales:"
            " ₹0.00     Credit Sales: ₹0.00     UPI Amount: ₹0.00"
        ),
        bg="#c0c0c0",
        fg="#000080",
        font=("Arial", 9, "bold"),
    )
    self.lbl_summary.pack(side="left", padx=10, pady=2)

    tk.Label(top_bar, text="📱 Mobile Server: ACTIVE", fg="darkgreen", bg="#c0c0c0", font=("Arial", 9, "bold")).pack(side="left", padx=20)

    tk.Button(
        top_bar,
        text="⚠️ Reset Data",
        bg="darkred",
        fg="white",
        font=("Arial", 8, "bold"),
        command=self.prompt_secure_reset_data,
    ).pack(side="right", padx=10, pady=1)

    self.alert_banner = tk.Label(
        root,
        text="⚠️ ALERTS: Checking stock and expiry status...",
        bg="#ffffe0",
        fg="#cc0000",
        font=("Arial", 10, "bold"),
        bd=1,
        relief="solid",
    )
    self.alert_banner.pack(fill="x", side="top", padx=2, pady=1)

    shortcut_bar = tk.Frame(root, bg="#333333", height=55, bd=3, relief="raised")
    shortcut_bar.pack(fill="x", side="bottom")

    btn_configs = [
        ("F1\nNew Bill", self.new_bill, "#000080"),
        ("F2\nClear Cart", self.clear_cart, "#800000"),
        ("F7\nHold Bill", self.hold_current_bill, "#800080"),
        ("F8\nResume Bill", self.resume_held_bill, "#005555"),
        ("F10\nSave Pur", lambda: save_entire_mp_invoice(self), "#550055"),
        ("F12\nComplete Bill", self.complete_sale, "#006600"),
        ("👁️ View PDF", self.view_latest_pdf, "#005588"),
        ("F11\nReprint", lambda: messagebox.showinfo("Reprint", "Reprint triggered"), "#555555"),
        ("F9\nCounter", self.open_counter_sale_tab, "#006666"),
    ]
    for text, cmd, bg_col in btn_configs:
      tk.Button(
          shortcut_bar, text=text, bg=bg_col, fg="white", font=("Arial", 9, "bold"),
          width=12, height=2, command=cmd,
      ).pack(side="left", padx=6, pady=4)

    tab_nav_frame = tk.Frame(root, bg="#c0c0c0")
    tab_nav_frame.pack(fill="x", padx=2, pady=2)
    
    content_frame = tk.Frame(root, bd=2, relief="sunken")
    content_frame.pack(fill="both", expand=True, padx=2, pady=2)
    content_frame.grid_rowconfigure(0, weight=1)
    content_frame.grid_columnconfigure(0, weight=1)

    self.new_sale_frame = ttk.Frame(content_frame)
    self.return_frame = ttk.Frame(content_frame)
    self.purchase_frame = ttk.Frame(content_frame)
    self.product_frame = ttk.Frame(content_frame)
    self.stock_frame = ttk.Frame(content_frame)
    self.wanted_frame = ttk.Frame(content_frame)
    self.reports_frame = ttk.Frame(content_frame)
    self.h_register_frame = ttk.Frame(content_frame)
    self.daily_reg_frame = ttk.Frame(content_frame)
    self.daily_cash_frame = ttk.Frame(content_frame)
    self.cust_history_frame = ttk.Frame(content_frame)
    self.ai_support_frame = ttk.Frame(content_frame)
    self.settings_frame = ttk.Frame(content_frame)
    self.expiry_frame = ttk.Frame(content_frame)
    self.whatsapp_frame = ttk.Frame(content_frame)
    self.counter_sale_frame = ttk.Frame(content_frame)

    tabs_info = [
        ("🧾 POS / New Sale", self.new_sale_frame),
        ("🔄 Returns", self.return_frame),
        ("📥 Purchase", self.purchase_frame),
        ("💊 Products Master", self.product_frame),
        ("📦 Stock Inventory", self.stock_frame),
        ("📌 Wanted List", self.wanted_frame),
        ("📊 Reports & A/c", self.reports_frame),
        ("📖 H1-Register", self.h_register_frame),
        ("📅 Daily Register", self.daily_reg_frame),
        ("💵 Daily Cash", self.daily_cash_frame),
        ("👥 Cust History", self.cust_history_frame),
        ("🤖 AI Support", self.ai_support_frame),
        ("⚙️ Settings", self.settings_frame),
        ("⏳ Expiry Alerts", self.expiry_frame),
        ("💬 WhatsApp", self.whatsapp_frame),
        ("🏪 Counter/Stat", self.counter_sale_frame),
    ]

    self.tab_buttons = []
    
    def switch_tab(frame, active_btn):
        for f in [t[1] for t in tabs_info]:
            f.grid_remove() 
        for b in self.tab_buttons:
            b.config(bg="#e0e0e0", fg="black", relief="raised")
        frame.grid(row=0, column=0, sticky="nsew") 
        active_btn.config(bg="#005588", fg="white", relief="sunken") 

    self._switch_tab = switch_tab

    for idx, (txt, frm) in enumerate(tabs_info):
        r = 0 if idx < 8 else 1 
        c = idx if idx < 8 else idx - 8
        
        btn = tk.Button(
            tab_nav_frame, text=txt, font=("Arial", 10, "bold"), 
            bg="#e0e0e0", fg="black", padx=5, pady=4, cursor="hand2"
        )
        btn.config(command=lambda f=frm, b=btn: switch_tab(f, b))
        btn.grid(row=r, column=c, padx=2, pady=2, sticky="ew")
        tab_nav_frame.grid_columnconfigure(c, weight=1)
        self.tab_buttons.append(btn)

    tabs_to_load = [
        ("POS / New Sale", self.setup_new_sale_tab),
        ("Returns", self.setup_return_tab),
        ("Purchase", self.setup_purchase_tab),
        ("Products Master", self.setup_product_tab),
        ("Stock Inventory", self.setup_stock_tab),
        ("Wanted List", self.setup_wanted_tab),
        ("Reports", self.setup_reports_tab),
        ("H1 Register", self.setup_h_register_tab),
        ("Customer History", self.setup_customer_history_tab),
        ("AI Support", self.setup_ai_support_tab),
        ("Settings", self.setup_settings_tab),
        ("Expiry Reports", lambda: build_expiry_tab(self)),
        ("Daily Register", self.setup_daily_register_tab),
        ("Daily Cash Management", self.setup_daily_cash_tab),
        ("WhatsApp Reminders", lambda: build_whatsapp_reminders_tab(self)),
        ("Counter & Stationery", self.setup_counter_sale_tab),
    ]

    for tab_name, setup_func in tabs_to_load:
        try:
            setup_func()
        except Exception as e:
            err_msg = traceback.format_exc()
            print(f"Error loading {tab_name} tab:\n{err_msg}")
            messagebox.showerror(
                f"🔥 Error Found in {tab_name} Tab!",
                f"அண்ணா, பிழை இங்கே தான் உள்ளது!\n\nFile & Error Details:\n{err_msg}"
            )
            
    switch_tab(self.new_sale_frame, self.tab_buttons[0])

    self.update_top_summary()
    self.check_live_alerts()
    
    self.root.bind("<F1>", lambda event: self.new_bill())
    self.root.bind("<F2>", lambda event: self.clear_cart())
    self.root.bind("<F7>", lambda event: self.hold_current_bill())
    self.root.bind("<F8>", lambda event: self.resume_held_bill())
    self.root.bind("<F9>", lambda event: self.open_counter_sale_tab())
    self.root.bind("<F10>", lambda event: save_entire_mp_invoice(self)) 
    self.root.bind("<F12>", lambda event: self.complete_sale())

  def open_counter_sale_tab(self):
      self._switch_tab(self.counter_sale_frame, self.tab_buttons[-1])

  def setup_counter_sale_tab(self):
      build_counter_sale_tab(self, self.counter_sale_frame)

  def setup_daily_cash_tab(self):
      build_daily_cash_tab(self)

  def get_setting(self, key):
    try:
      conn = sqlite3.connect("medibill.db", timeout=30.0)
      cursor = conn.cursor()
      cursor.execute("SELECT value FROM settings WHERE key = ?", (key,))
      val = cursor.fetchone()
      conn.close()
      return val[0] if val else ""
    except:
      return ""

  def save_setting(self, key, value):
    try:
      conn = sqlite3.connect("medibill.db", timeout=30.0)
      cursor = conn.cursor()
      cursor.execute(
          "INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)",
          (key, value),
      )
      conn.commit()
      conn.close()
    except Exception as ex:
      messagebox.showerror("Error", str(ex))

  def get_next_bill_id(self):
    try:
      conn = sqlite3.connect("medibill.db", timeout=30.0)
      cursor = conn.cursor()
      cursor.execute("SELECT MAX(id) FROM sales")
      res = cursor.fetchone()
      conn.close()
      if res and res[0]:
        return str(res[0] + 1)
      return "1"
    except:
      return "1"

  def update_top_summary(self):
    try:
      conn = sqlite3.connect("medibill.db", timeout=30.0)
      cursor = conn.cursor()
      today_str = datetime.now().strftime("%Y-%m-%d")

      cursor.execute(
          """
                SELECT SUM(total_amount), SUM(cash_amount), SUM(credit_amount), SUM(upi_amount) 
                FROM sales 
                WHERE date(bill_date) = date(?) AND status='ACTIVE'
            """,
          (today_str,),
      )
      res = cursor.fetchone()
      tot_sales = res[0] or 0.0
      cash_sales = res[1] or 0.0
      credit_sales = res[2] or 0.0
      upi_sales = res[3] or 0.0

      cursor.execute(
          "SELECT SUM(total_amount) FROM purchases WHERE date(purchase_date) ="
          " date(?)",
          (today_str,),
      )
      tot_pur = cursor.fetchone()[0] or 0.0

      self.lbl_summary.config(
          text=(
              f" Today Purchase: ₹{tot_pur:.2f}     Today Sales: ₹{tot_sales:.2f}     "
              f"Cash Sales: ₹{cash_sales:.2f}     Credit Sales: ₹{credit_sales:.2f}     "
              f"UPI Amount: ₹{upi_sales:.2f}"
          )
      )
      conn.close()
    except:
      pass

  def get_license_expiry(self):
    try:
      import os
      if not os.path.exists("license.key"):
        return "Lifetime"
      with open("license.key", "r") as f:
        key_str = f.read().strip()
      
      clean_key = key_str.replace("-", "").strip().upper()
      if len(clean_key) != 16:
        return "Invalid Key"
          
      obfuscated_date = clean_key[:8]
      date_str = obfuscated_date[::-1] 
      
      if date_str == "20991231":
        return "Lifetime"
      else:
        return f"{date_str[6:8]}-{date_str[4:6]}-{date_str[:4]}"
    except:
      return "Lifetime"

  def check_live_alerts(self):
    try:
      conn = sqlite3.connect("medibill.db", timeout=30.0)
      cursor = conn.cursor()
      today_str = datetime.now().strftime("%Y-%m-%d")
      near_date = (datetime.now() + timedelta(days=90)).strftime("%Y-%m-%d")

      cursor.execute(
          "SELECT COUNT(*) FROM batches WHERE stock_qty <= 5 AND expiry_date >"
          " ?",
          (today_str,),
      )
      low_count = cursor.fetchone()[0] or 0

      cursor.execute(
          "SELECT COUNT(*) FROM batches WHERE expiry_date <= ?", (today_str,)
      )
      exp_count = cursor.fetchone()[0] or 0

      cursor.execute(
          "SELECT COUNT(*) FROM batches WHERE expiry_date BETWEEN ? AND ?",
          (today_str, near_date),
      )
      near_count = cursor.fetchone()[0] or 0
      conn.close()

      license_exp = self.get_license_expiry()

      alert_text = (
          f"🔔 LIVE ALERTS -> Low Stock Items: {low_count} | Expired Items:"
          f" {exp_count} | Near Expiry (90 Days): {near_count}   |   🛡️ License Valid Till: {license_exp}"
      )
      self.alert_banner.config(text=alert_text)
    except:
      pass

  def new_bill(self):
    self.clear_cart()
    next_id = self.get_next_bill_id()
    if "Bill No:" in self.marg_entries:
      self.marg_entries["Bill No:"].delete(0, tk.END)
      self.marg_entries["Bill No:"].insert(0, next_id)
    if "Mobile:" in self.marg_entries:
      self.marg_entries["Mobile:"].delete(0, tk.END)
    if "Name:" in self.marg_entries:
      self.marg_entries["Name:"].delete(0, tk.END)
      self.marg_entries["Name:"].insert(0, "")
    if "Drug:" in self.item_entries:
      self.item_entries["Drug:"].focus()

  def clear_cart(self):
    if hasattr(self, "cart_tree"):
      for i in self.cart_tree.get_children():
        self.cart_tree.delete(i)
    self.update_marg_totals()
    if "Drug:" in self.item_entries:
      self.item_entries["Drug:"].focus()

  def prompt_secure_reset_data(self):
    sec_win = tk.Toplevel(self.root)
    sec_win.title("Security Verification - Reset Data")
    sec_win.geometry("360x200")
    sec_win.config(bg="#d4d0c8")

    tk.Label(
        sec_win,
        text="⚠️ WARNING: All Data Will Be Erased!",
        font=("Arial", 10, "bold"),
        bg="#d4d0c8",
        fg="red",
    ).pack(pady=10)

    tk.Label(
        sec_win,
        text="Enter Admin Security Code / Password:",
        font=("Arial", 9, "bold"),
        bg="#d4d0c8",
    ).pack(pady=5)

    code_ent = tk.Entry(sec_win, width=22, font=("Arial", 11), show="*")
    code_ent.pack(pady=5)
    code_ent.focus()

    def verify_and_clear():
      entered_code = code_ent.get().strip()
      if entered_code in ["CLEAR123", "admin123"]:
        sec_win.destroy()
        self.execute_database_reset()
      else:
        messagebox.showerror("Access Denied", "Incorrect Security Code!")

    code_ent.bind("<Return>", lambda e: verify_and_clear())

    tk.Button(
        sec_win,
        text="🗑️ Confirm Clear All Data",
        bg="red",
        fg="white",
        font=("Arial", 10, "bold"),
        command=verify_and_clear,
    ).pack(pady=10)

  def execute_database_reset(self):
    try:
      conn = sqlite3.connect("medibill.db", timeout=30.0)
      cursor = conn.cursor()
      tables_to_clear = [
          "sale_items",
          "sales",
          "purchase_items",
          "purchases",
          "batches",
          "products",
          "damaged_stock",
          "expiry_returns",
          "wanted_list",
          "saved_wanted_orders",
          "audit_trail",
      ]
      for t in tables_to_clear:
        cursor.execute(f"DELETE FROM {t}")
      conn.commit()
      conn.close()

      self.log_audit_trail(
          "DATABASE_RESET",
          f"All database records were wiped by user {self.username}",
      )
      messagebox.showinfo(
          "Success",
          "Database has been completely cleared and reset successfully!",
      )

      self.new_bill()
      self.update_top_summary()
      self.check_live_alerts()
      self.load_daily_register_data()
      self.load_h_register_data()
    except Exception as ex:
      messagebox.showerror("Error", str(ex))

  def log_audit_trail(self, action, details):
    try:
      conn = sqlite3.connect("medibill.db", timeout=30.0)
      cursor = conn.cursor()
      cursor.execute(
          "INSERT INTO audit_trail (username, action, details, action_time) VALUES (?, ?, ?, ?)",
          (
              self.username,
              action,
              details,
              datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
          ),
      )
      conn.commit()
      conn.close()
    except:
      pass

  def setup_wanted_tab(self):
    build_wanted_tab(self)

  def setup_ai_support_tab(self):
    build_ai_support_tab(self)

  def get_all_doctors_from_db(self):
    try:
      conn = sqlite3.connect("medibill.db", timeout=30.0)
      cursor = conn.cursor()
      cursor.execute("SELECT doctor_name FROM doctors ORDER BY doctor_name ASC")
      res = [r[0] for r in cursor.fetchall()]
      conn.close()
      if not res:
        res = ["Dr. Kumar MBBS", "Dr. Selvam MS", "Dr. Priya MD"]
      return res
    except:
      return ["Dr. Kumar MBBS", "Dr. Selvam MS", "Dr. Priya MD"]

  def setup_settings_tab(self):
    build_settings_tab(self)

  def setup_new_sale_tab(self):
    build_pos_tab(self)
      
  def search_customer_and_last_doctor_by_mobile(self, event):
    mobile = self.marg_entries["Mobile:"].get().strip()
    if not mobile:
      return
    try:
      conn = sqlite3.connect("medibill.db", timeout=30.0)
      cursor = conn.cursor()
      cursor.execute("SELECT name FROM customers WHERE mobile = ?", (mobile,))
      res = cursor.fetchone()
      if res:
        cust_name = res[0]
        self.marg_entries["Name:"].delete(0, tk.END)
        self.marg_entries["Name:"].insert(0, cust_name)
      else:
        new_name = simpledialog.askstring(
            "New Customer",
            f"Mobile {mobile} not found. Enter Customer Name:",
            initialvalue="Customer",
        )
        if new_name:
          cursor.execute(
              "INSERT INTO customers (name, mobile) VALUES (?, ?)",
              (new_name, mobile),
          )
          conn.commit()
          self.marg_entries["Name:"].delete(0, tk.END)
          self.marg_entries["Name:"].insert(0, new_name)

      cursor.execute(
          "SELECT doctor_name FROM sales WHERE mobile = ? ORDER BY id DESC LIMIT 1",
          (mobile,),
      )
      doc_res = cursor.fetchone()
      if doc_res and doc_res[0]:
        self.doc_var.set(doc_res[0])

      conn.close()
      self.item_entries["Drug:"].focus()
    except Exception as ex:
      messagebox.showerror("பிழை", str(ex))
    return "break"

  def focus_qty_from_drug(self, event):
    if hasattr(self, "suggestion_box") and self.suggestion_box:
      try:
        self.suggestion_box.destroy()
      except:
        pass
    drug_name = self.item_entries["Drug:"].get().strip()
    if drug_name:
      self.auto_fill_item_details(drug_name)
    self.item_entries["Qty:"].focus_set()
    self.item_entries["Qty:"].select_range(0, tk.END)
    return "break"

  def attach_prescription_file(self):
    file_path = filedialog.askopenfilename(
        title="Select Prescription Image or PDF",
        filetypes=[
            ("Image & PDF Files", "*.jpg *.jpeg *.png *.pdf"),
            ("All Files", "*.*"),
        ],
    )
    if file_path:
      self.attached_rx_path = file_path
      messagebox.showinfo(
          "Success",
          f"Prescription attached successfully:\n{os.path.basename(file_path)}",
      )

  def hold_current_bill(self):
    children = self.cart_tree.get_children()
    if not children:
      messagebox.showwarning("எச்சரிக்கை", "ஹோல்ட் செய்ய கார்ட் காலியாக உள்ளது!")
      return
    c_name = self.marg_entries["Name:"].get()
    mob = self.marg_entries["Mobile:"].get()
    rx_no = self.marg_entries["Rx No:"].get()

    items = []
    for child in children:
      items.append(
          (
              self.cart_tree.item(child, "values"),
              self.cart_tree.item(child, "tags"),
          )
      )

    hold_id = f"Hold_{datetime.now().strftime('%H%M%S')}"
    self.held_bills[hold_id] = {
        "customer": c_name,
        "mobile": mob,
        "rx_no": rx_no,
        "items": items,
    }
    self.log_audit_trail(
        "HOLD_BILL", f"Bill held with ID {hold_id} by {self.username}"
    )
    messagebox.showinfo(
        "Bill Held", f"Bill successfully held with ID: {hold_id}"
    )
    self.clear_cart()

  def resume_held_bill(self):
    if not self.held_bills:
      messagebox.showwarning("எச்சரிக்கை", "ஹோல்ட் செய்யப்பட்ட பில் எதுவும் இல்லை!")
      return

    resume_win = tk.Toplevel(self.root)
    resume_win.title("Resume Held Bills")
    resume_win.geometry("450x300")
    resume_win.config(bg="#d4d0c8")

    tk.Label(
        resume_win,
        text="Select Held Bill to Resume:",
        font=("Arial", 11, "bold"),
        bg="#d4d0c8",
    ).pack(pady=10)

    lb = tk.Listbox(resume_win, font=("Arial", 10), width=50, height=10)
    lb.pack(padx=10, pady=5)

    for hid, data in self.held_bills.items():
      lb.insert(
          "end",
          f"{hid} - Customer: {data['customer']} (Items: {len(data['items'])})",
      )

    def load_bill():
      sel = lb.curselection()
      if not sel:
        return
      val = lb.get(sel[0])
      hid = val.split(" - ")[0]
      bdata = self.held_bills.pop(hid)

      self.marg_entries["Name:"].delete(0, tk.END)
      self.marg_entries["Name:"].insert(0, bdata["customer"])
      self.marg_entries["Mobile:"].delete(0, tk.END)
      self.marg_entries["Mobile:"].insert(0, bdata["mobile"])
      self.marg_entries["Rx No:"].delete(0, tk.END)
      self.marg_entries["Rx No:"].insert(0, bdata["rx_no"])

      for item_vals, item_tags in bdata["items"]:
        self.cart_tree.insert("", "end", values=item_vals, tags=item_tags)

      self.update_marg_totals()
      resume_win.destroy()
      self.log_audit_trail(
          "RESUME_BILL", f"Resumed held bill {hid} by {self.username}"
      )
      messagebox.showinfo("Resumed", f"Successfully resumed bill {hid}")

    tk.Button(
        resume_win,
        text="📥 Resume Selected Bill",
        bg="green",
        fg="white",
        font=("Arial", 10, "bold"),
        command=load_bill,
    ).pack(pady=10)

  def focus_disc_field(self, event):
    self.item_entries["Dis %:"].focus()
    self.item_entries["Dis %:"].select_range(0, tk.END)
    return "break"

  def focus_qty_field(self, event):
    self.item_entries["Qty:"].focus()
    self.item_entries["Qty:"].select_range(0, tk.END)
    return "break"

  def calculate_manual_total(self, event=None):
    try:
      rate_str = self.item_entries["Rate:"].get().strip() or "0"
      disc_str = self.item_entries["Dis %:"].get().strip() or "0"
      qty_str = self.item_entries["Qty:"].get().strip() or "1"

      rate = float(rate_str)
      disc_pct = float(disc_str)
      qty = int(float(qty_str))

      net_rate = rate - (rate * disc_pct / 100)
      tot = net_rate * qty

      self.item_entries["Total:"].delete(0, tk.END)
      self.item_entries["Total:"].insert(0, f"{tot:.2f}")
    except:
      pass

  def show_cart_context_menu(self, event):
    item = self.cart_tree.identify_row(event.y)
    if item:
      self.cart_tree.selection_set(item)
      self.cart_menu.tk_popup(event.x_root, event.y_root)

  def delete_selected_cart_item(self, event):
    self.remove_selected_item()

  def remove_selected_item(self):
    selected_items = self.cart_tree.selection()
    if not selected_items:
      messagebox.showwarning(
          "எச்சரிக்கை", "தயவுசெய்து நீக்க வேண்டிய மருந்தை தேர்ந்தெடுக்கவும்!"
      )
      return
    for item in selected_items:
      self.cart_tree.delete(item)
    self.reindex_cart()
    self.update_marg_totals()

  def reindex_cart(self):
    for idx, child in enumerate(self.cart_tree.get_children(), start=1):
      curr_vals = list(self.cart_tree.item(child, "values"))
      curr_vals[0] = str(idx)
      self.cart_tree.item(child, values=curr_vals)

  def show_drug_suggestions(self, event):
    if event.keysym in ("Up", "Down", "Return", "Tab"):
      return

    q = self.item_entries["Drug:"].get().strip()
    if len(q) < 1:
      if hasattr(self, "suggestion_box") and self.suggestion_box:
        self.suggestion_box.destroy()
      return

    try:
      conn = sqlite3.connect("medibill.db", timeout=30.0)
      cursor = conn.cursor()
      cursor.execute(
          """
                SELECT DISTINCT p.product_name, p.barcode, p.company_name, p.strength, p.dosage_form 
                FROM products p 
                JOIN batches b ON p.id = b.product_id
                WHERE (LOWER(p.product_name) LIKE LOWER(?) OR LOWER(p.barcode) LIKE LOWER(?) OR LOWER(p.brand) LIKE LOWER(?))
                AND b.stock_qty > 0
                LIMIT 10
            """,
          (f"%{q}%", f"%{q}%", f"%{q}%"),
      )
      res = cursor.fetchall()
      conn.close()

      if not res:
        if hasattr(self, "suggestion_box") and self.suggestion_box:
          self.suggestion_box.destroy()
        return

      if hasattr(self, "suggestion_box") and self.suggestion_box:
        self.suggestion_box.destroy()

      self.suggestion_box = tk.Toplevel(self.root)
      self.suggestion_box.overrideredirect(True)
      x = self.item_entries["Drug:"].winfo_rootx()
      y = (
          self.item_entries["Drug:"].winfo_rooty()
          + self.item_entries["Drug:"].winfo_height()
      )
      self.suggestion_box.geometry(f"340x150+{x}+{y}")

      self.suggestion_lb = tk.Listbox(
          self.suggestion_box, font=("Arial", 10), bg="#ffffe0"
      )
      self.suggestion_lb.pack(fill="both", expand=True)

      for r in res:
        self.suggestion_lb.insert(
            "end", f"{r[0]} [{r[2]} - {r[3]} {r[4]}] (Code: {r[1]})"
        )

      def select_item(e=None):
        selection = self.suggestion_lb.curselection()
        if selection:
          val = self.suggestion_lb.get(selection[0])
          drug_name = val.split(" [")[0]
          self.item_entries["Drug:"].delete(0, tk.END)
          self.item_entries["Drug:"].insert(0, drug_name)
          if hasattr(self, "suggestion_box") and self.suggestion_box:
            self.suggestion_box.destroy()
          self.auto_fill_item_details(drug_name)

      self.suggestion_lb.bind("<Double-Button-1>", select_item)
      self.suggestion_lb.bind("<Return>", select_item)
    except:
      pass

  def focus_suggestion_list(self, event):
    if hasattr(self, "suggestion_lb") and self.suggestion_lb and self.suggestion_lb.winfo_exists():
      self.suggestion_lb.focus_set()
      self.suggestion_lb.selection_set(0)
    return "break"

  def auto_fill_item_details(self, drug_name):
        try:
            conn = sqlite3.connect("medibill.db", timeout=30.0)
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT p.mrp, p.schedule_type, p.rack_no, b.batch_no, b.expiry_date, b.stock_qty, b.id
                FROM products p
                LEFT JOIN batches b ON p.id = b.product_id AND b.stock_qty > 0
                WHERE LOWER(p.product_name) = LOWER(?) OR p.barcode = ?
                ORDER BY b.expiry_date ASC LIMIT 1
            """, (drug_name, drug_name))
            res = cursor.fetchone()
            
            if not res:
                cursor.execute("""
                    SELECT p.mrp, p.schedule_type, p.rack_no, b.batch_no, b.expiry_date, b.stock_qty, b.id
                    FROM products p
                    LEFT JOIN batches b ON p.id = b.product_id AND b.stock_qty > 0
                    WHERE LOWER(p.product_name) LIKE LOWER(?)
                    ORDER BY b.expiry_date ASC LIMIT 1
                """, (f"%{drug_name}%",))
                res = cursor.fetchone()
                
            conn.close()

            if res:
                mrp, sched, rack, batch, exp, stock, bid = res
                
                if rack is not None:
                    self.item_entries["Rack:"].delete(0, tk.END)
                    self.item_entries["Rack:"].insert(0, str(rack))
                if mrp is not None:
                    self.item_entries["Rate:"].delete(0, tk.END)
                    self.item_entries["Rate:"].insert(0, f"{mrp:.2f}")
                    self.item_entries["Total:"].delete(0, tk.END)
                    self.item_entries["Total:"].insert(0, f"{mrp:.2f}")
                
                self.item_entries["Dis %:"].delete(0, tk.END)
                self.item_entries["Dis %:"].insert(0, "0.00")

                s_val = "General"
                if sched:
                    s_upper = str(sched).strip().upper()
                    if "H1" in s_upper:
                        s_val = "Schedule H1"
                    elif "X" in s_upper:
                        s_val = "Schedule X"
                    elif "H" in s_upper:
                        s_val = "Schedule H"

                if hasattr(self, "sale_sched_var"):
                    self.sale_sched_var.set(s_val)
                
                if "Schedule H:" in self.item_entries:
                    cb = self.item_entries["Schedule H:"]
                    cb.config(state="normal")
                    cb.delete(0, tk.END)
                    cb.insert(0, s_val)
                    cb.config(state="readonly")

                if batch and stock and stock > 0:
                    self.item_entries["Batch:"].delete(0, tk.END)
                    self.item_entries["Batch:"].insert(0, str(batch))
                    self.item_entries["Expiry:"].delete(0, tk.END)
                    self.item_entries["Expiry:"].insert(0, str(exp))
                    self.item_entries["Stock:"].delete(0, tk.END)
                    self.item_entries["Stock:"].insert(0, str(stock))
                    self.current_batch_id = bid
                else:
                    messagebox.showwarning("Out of Stock", f"⚠️ '{drug_name}' தற்போது ஸ்டாக்கில் இல்லை (Stock is 0)!")
                    self.item_entries["Drug:"].delete(0, tk.END)
                    self.item_entries["Batch:"].delete(0, tk.END)
                    self.item_entries["Expiry:"].delete(0, tk.END)
                    self.item_entries["Rate:"].delete(0, tk.END)
                    self.item_entries["Rate:"].insert(0, "0.00")
                    self.item_entries["Total:"].delete(0, tk.END)
                    self.item_entries["Total:"].insert(0, "0.00")
                    self.item_entries["Stock:"].delete(0, tk.END)
                    self.item_entries["Stock:"].insert(0, "0")
                    self.current_batch_id = None
        except Exception as ex:
            print(f"Auto fill error: {ex}")

  def add_to_cart(self, event):
    drug_name = self.item_entries["Drug:"].get().strip()
    bno = self.item_entries["Batch:"].get().strip()
    exp = self.item_entries["Expiry:"].get().strip()
    qs = self.item_entries["Qty:"].get().strip() or "1"
    rate_str = self.item_entries["Rate:"].get().strip() or "0"
    disc_str = self.item_entries["Dis %:"].get().strip() or "0"

    if not drug_name:
      return

    if getattr(self, "current_batch_id", None) is None:
      messagebox.showwarning("எச்சரிக்கை", f"⚠️ '{drug_name}' ஸ்டாக்கில் இல்லை! பில்லில் சேர்க்க முடியாது.")
      self.item_entries["Drug:"].delete(0, tk.END)
      self.item_entries["Drug:"].focus()
      return "break"

    try:
      q_sell = int(float(qs))
      rate = float(rate_str)
      disc_pct = float(disc_str)
    except:
      messagebox.showerror("பிழை", "தயவுசெய்து சரியான எண்களை உள்ளிடவும்!")
      return

    net_rate = rate - (rate * disc_pct / 100)
    tot = net_rate * q_sell

    sno = len(self.cart_tree.get_children()) + 1
    self.cart_tree.insert(
        "",
        "end",
        values=(
            sno,
            drug_name,
            bno if bno else "-",
            exp if exp else "2028-12-31",
            q_sell,
            f"{net_rate:.2f}",
            f"{tot:.2f}",
        ),
        tags=(
            str(getattr(self, "current_batch_id", 0)),
            str(tot),
        ),
    )

    for k in self.item_entries:
      if k not in ["SGST:", "CGST:", "Discount:", "Schedule H:"]:
        self.item_entries[k].delete(0, tk.END)
    self.item_entries["Qty:"].insert(0, "1")
    self.item_entries["Dis %:"].insert(0, "0.00")
    self.item_entries["Drug:"].focus()
    self.update_marg_totals()

  def update_marg_totals(self):
    tot_sum = 0
    tot_items = 0
    for child in self.cart_tree.get_children():
      tags = self.cart_tree.item(child, "tags")
      v = self.cart_tree.item(child, "values")
      if tags and len(tags) > 1:
        tot_sum += float(tags[1])
      else:
        tot_sum += float(v[4]) * float(v[5])
      tot_items += int(v[4])
    self.lbl_sub_total.config(text=f"{tot_sum:.2f}")
    self.lbl_tot_items.config(text=str(tot_items))

  def complete_sale(self, event=None):
    children = self.cart_tree.get_children()
    if not children:
      messagebox.showwarning("எச்சரிக்கை", "கார்ட் காலியாக உள்ளது!")
      return

    sub_tot = float(self.lbl_sub_total.cget("text"))
    c_mob = self.marg_entries["Mobile:"].get().strip()
    c_name = self.marg_entries["Name:"].get().strip()

    old_balance = 0.0
    if c_mob:
        try:
            conn = sqlite3.connect("medibill.db", timeout=30.0)
            cursor = conn.cursor()
            cursor.execute("SELECT balance FROM customers WHERE mobile = ?", (c_mob,))
            res = cursor.fetchone()
            if res and res[0]:
                old_balance = float(res[0])
            conn.close()
        except:
            pass

    pay_win = tk.Toplevel(self.root)
    pay_win.title("Payment Settlement (Enter to next)")
    pay_win.geometry("450x450")
    pay_win.config(bg="#d4d0c8")

    tk.Label(
        pay_win,
        text=f"Total Bill Amount: ₹{sub_tot:.2f}",
        font=("Arial", 14, "bold"),
        bg="#d4d0c8",
        fg="darkblue",
    ).pack(pady=5)

    if old_balance > 0:
        tk.Label(
            pay_win,
            text=f"⚠️ Old Due Balance (பழைய பாக்கி): ₹{old_balance:.2f}",
            font=("Arial", 11, "bold"),
            bg="#d4d0c8",
            fg="red",
        ).pack(pady=2)

    f = tk.Frame(pay_win, bg="#d4d0c8")
    f.pack(pady=5)

    tk.Label(f, text="Payment Mode:", font=("Arial", 10, "bold"), bg="#d4d0c8").grid(row=0, column=0, sticky="w", pady=5)
    pay_mode_var = tk.StringVar(value="Cash")
    pay_combo = ttk.Combobox(f, textvariable=pay_mode_var, values=["Cash", "UPI", "Credit", "Split Payment"], width=18, state="readonly")
    pay_combo.grid(row=0, column=1, pady=5, padx=5)

    tk.Label(f, text="Cash Paid (₹):", font=("Arial", 10, "bold"), bg="#d4d0c8").grid(row=1, column=0, sticky="w", pady=5)
    cash_ent = tk.Entry(f, width=20, font=("Arial", 10))
    cash_ent.grid(row=1, column=1, pady=5, padx=5)
    cash_ent.insert(0, f"{sub_tot:.2f}")

    tk.Label(f, text="UPI Paid (₹):", font=("Arial", 10, "bold"), bg="#d4d0c8").grid(row=2, column=0, sticky="w", pady=5)
    upi_ent = tk.Entry(f, width=20, font=("Arial", 10))
    upi_ent.grid(row=2, column=1, pady=5, padx=5)
    upi_ent.insert(0, "0.00")

    tk.Label(f, text="New Due Balance (₹):", font=("Arial", 10, "bold"), bg="#d4d0c8").grid(row=3, column=0, sticky="w", pady=5)
    credit_ent = tk.Entry(f, width=20, font=("Arial", 11, "bold"), fg="red")
    credit_ent.grid(row=3, column=1, pady=5, padx=5)
    credit_ent.insert(0, "0.00")

    def auto_calc_due(event=None):
        try:
            c = float(cash_ent.get().strip() or "0")
            u = float(upi_ent.get().strip() or "0")
            due = sub_tot - (c + u)
            credit_ent.delete(0, tk.END)
            credit_ent.insert(0, f"{due if due > 0 else 0:.2f}")
            if due > 0 and pay_mode_var.get() in ["Cash", "UPI"]:
                pay_mode_var.set("Split Payment")
        except:
            pass

    cash_ent.bind("<KeyRelease>", auto_calc_due)
    upi_ent.bind("<KeyRelease>", auto_calc_due)

    def on_payment_mode_change(event=None):
      mode = pay_mode_var.get()
      if mode == "Cash":
        cash_ent.delete(0, tk.END)
        cash_ent.insert(0, f"{sub_tot:.2f}")
        upi_ent.delete(0, tk.END)
        upi_ent.insert(0, "0.00")
        credit_ent.delete(0, tk.END)
        credit_ent.insert(0, "0.00")
      elif mode == "UPI":
        cash_ent.delete(0, tk.END)
        cash_ent.insert(0, "0.00")
        upi_ent.delete(0, tk.END)
        upi_ent.insert(0, f"{sub_tot:.2f}")
        credit_ent.delete(0, tk.END)
        credit_ent.insert(0, "0.00")
      elif mode == "Credit":
        cash_ent.delete(0, tk.END)
        cash_ent.insert(0, "0.00")
        upi_ent.delete(0, tk.END)
        upi_ent.insert(0, "0.00")
        credit_ent.delete(0, tk.END)
        credit_ent.insert(0, f"{sub_tot:.2f}")

    pay_combo.bind("<<ComboboxSelected>>", on_payment_mode_change)

    pay_combo.bind("<Return>", lambda e: (cash_ent.focus_set(), cash_ent.select_range(0, tk.END)))
    cash_ent.bind("<Return>", lambda e: (upi_ent.focus_set(), upi_ent.select_range(0, tk.END)))
    upi_ent.bind("<Return>", lambda e: (credit_ent.focus_set(), credit_ent.select_range(0, tk.END)))
    credit_ent.bind("<Return>", lambda e: confirm_btn.focus_set())

    def process_final_settlement(event=None):
      pm = pay_mode_var.get()
      doc = self.doc_var.get().strip() if hasattr(self, 'doc_var') else ""
      
      try:
          rx_no = self.marg_entries["Rx No:"].get()
      except:
          rx_no = "RX-001"
          
      sched = getattr(self, "sale_sched_var", tk.StringVar(value="General")).get()
      
      selected_cust_type = self.cust_type_var.get().strip() if hasattr(self, 'cust_type_var') else "Regular"
      if not selected_cust_type:
          selected_cust_type = "Regular"
      
      try:
          refill_val = int(self.marg_entries["Refill Days:"].get().strip())
      except:
          refill_val = 30
          
      try:
        c_amt = float(cash_ent.get().strip() or "0")
        u_amt = float(upi_ent.get().strip() or "0")
        cr_amt = float(credit_ent.get().strip() or "0")
      except:
        c_amt, u_amt, cr_amt = sub_tot, 0.0, 0.0

      if pm == "UPI" and u_amt == 0 and c_amt > 0:
        u_amt = c_amt
        c_amt = 0.0
      elif pm == "Credit" and cr_amt == 0 and c_amt > 0:
        cr_amt = c_amt
        c_amt = 0.0

      try:
        conn = sqlite3.connect("medibill.db", timeout=30.0)
        cursor = conn.cursor()
        b_tot = 0
        tot_profit = 0

        cursor.execute("INSERT OR IGNORE INTO doctors (doctor_name) VALUES (?)", (doc,))

        if c_mob:
            cursor.execute("PRAGMA table_info(customers)")
            cust_cols = [c[1] for c in cursor.fetchall()]
            if "cust_type" not in cust_cols:
                cursor.execute("ALTER TABLE customers ADD COLUMN cust_type TEXT DEFAULT 'Regular'")
            if "doctor_name" not in cust_cols:
                cursor.execute("ALTER TABLE customers ADD COLUMN doctor_name TEXT DEFAULT ''")
            
            cursor.execute("SELECT mobile FROM customers WHERE mobile = ?", (c_mob,))
            if cursor.fetchone():
                cursor.execute("""
                    UPDATE customers 
                    SET name = ?, cust_type = ?, doctor_name = ? 
                    WHERE mobile = ?
                """, (c_name if c_name else "Customer", selected_cust_type, doc, c_mob))
            else:
                cursor.execute("""
                    INSERT INTO customers (mobile, name, cust_type, doctor_name) 
                    VALUES (?, ?, ?, ?)
                """, (c_mob, c_name if c_name else "Customer", selected_cust_type, doc))

        cursor.execute(
            """
                    INSERT INTO sales (bill_date, customer_name, mobile, doctor_name, rx_no, rx_path,  
                                       total_amount, cash_amount, upi_amount, credit_amount,  
                                       gst_amount, profit_amount, payment_mode, status, refill_days)  
                    VALUES (?, ?, ?, ?, ?, ?, 0.0, ?, ?, ?, 0.0, 0.0, ?, 'ACTIVE', ?)
                """,
            (
                datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                c_name if c_name else "Cash Customer",
                c_mob if c_mob else "9876543210",
                doc,
                rx_no,
                self.attached_rx_path,
                c_amt,
                u_amt,
                cr_amt,
                pm,
                refill_val
            ),
        )
        bid = cursor.lastrowid

        for child in children:
          v = self.cart_tree.item(child, "values")
          tags = self.cart_tree.item(child, "tags")
          b_id = int(tags[0]) if tags and tags[0].isdigit() else 0
          name = v[1]
          bno = v[2]
          exp = v[3]
          sq = int(v[4])
          mrp = float(v[5])
          itot = float(tags[1]) if (tags and len(tags) > 1) else (mrp * sq)

          b_tot += itot
          if b_id > 0:
            cursor.execute(
                "SELECT purchase_price FROM products WHERE id = (SELECT product_id FROM batches WHERE id = ?)", (b_id,)
            )
            pp = cursor.fetchone()
            pprice = pp[0] if pp and pp[0] else mrp * 0.8
            cursor.execute("UPDATE batches SET stock_qty = stock_qty - ? WHERE id = ?", (sq, b_id))
          else:
            pprice = mrp * 0.8

          tot_profit += (mrp - pprice) * sq

          cursor.execute(
              "INSERT INTO sale_items (bill_id, batch_id, medicine_name, batch_no, expiry_date, schedule_type, qty, mrp, total) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
              (bid, b_id if b_id > 0 else None, name, bno, exp, sched, sq, mrp, itot)
          )

        cursor.execute("UPDATE sales SET total_amount=?, profit_amount=? WHERE id=?", (b_tot, tot_profit, bid))
        
        if cr_amt > 0 and c_mob:
            cursor.execute("""CREATE TABLE IF NOT EXISTS customer_ledger (id INTEGER PRIMARY KEY AUTOINCREMENT, customer_mobile TEXT, customer_name TEXT, transaction_date TEXT, transaction_type TEXT, amount REAL, payment_mode TEXT, remarks TEXT)""")
            cursor.execute("SELECT mobile FROM customers WHERE mobile = ?", (c_mob,))
            if not cursor.fetchone():
                cursor.execute("INSERT INTO customers (mobile, name, balance) VALUES (?, ?, 0.0)", (c_mob, c_name))
            cursor.execute("UPDATE customers SET balance = balance + ? WHERE mobile = ?", (cr_amt, c_mob))
            cursor.execute(
                "INSERT INTO customer_ledger (customer_mobile, customer_name, transaction_date, transaction_type, amount, payment_mode, remarks) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (c_mob, c_name, datetime.now().strftime("%Y-%m-%d"), "Add Credit / Debit (+)", cr_amt, "Bill Credit", f"POS Bill #{bid} Due Balance")
            )

        conn.commit()
        conn.close()

        self.log_audit_trail("COMPLETE_SALE", f"Bill #{bid} completed with total ₹{b_tot:.2f} via {pm} by {self.username}")
        pay_win.destroy()
        self.show_print_preview(bid, c_name if c_name else "Cash Customer", doc, total=b_tot)

        if "Mobile:" in self.marg_entries:
          self.marg_entries["Mobile:"].delete(0, tk.END)
        if "Name:" in self.marg_entries:
          self.marg_entries["Name:"].delete(0, tk.END)
          self.marg_entries["Name:"].insert(0, "")

        self.new_bill()
        self.update_top_summary()
        self.check_live_alerts()
        self.load_daily_register_data()
        self.load_h_register_data()
      except Exception as ex:
        messagebox.showerror("பிழை", str(ex))

    confirm_btn = tk.Button(pay_win, text="✅ Confirm & Print Bill [F12]", bg="green", fg="white", font=("Arial", 11, "bold"), command=process_final_settlement)
    confirm_btn.pack(pady=15)
    confirm_btn.bind("<Return>", process_final_settlement)

    pay_combo.focus_set()

  def show_print_preview(self, bid, cname, doc, total):
    store = self.get_setting("store_name")
    address = self.get_setting("store_address")
    phone = self.get_setting("phone")
    dl_no = self.get_setting("dl_no")

    preview_win = tk.Toplevel(self.root)
    preview_win.title(f"Print Preview - Bill #{bid}")
    preview_win.geometry("550x720")
    preview_win.config(bg="white")

    text_area = tk.Text(
        preview_win, font=("Courier New", 10), bg="white", fg="black"
    )
    text_area.pack(fill="both", expand=True, padx=10, pady=10)

    line_len = 70
    
    bill_text = "=" * line_len + "\n"
    bill_text += f" {store}\n"
    bill_text += f" {address}\n"
    bill_text += f" Phone: {phone} | DL.No: {dl_no}\n"
    bill_text += "=" * line_len + "\n"
    bill_text += (
        f"Bill No: {bid:<25} Date: {datetime.now().strftime('%d/%m/%Y')}\n"
    )
    bill_text += f"Customer: {cname:<24} Doctor: {doc}\n"
    bill_text += "-" * line_len + "\n"
    
    bill_text += (
        f"{'S.No':<4} {'Drug Name':<22} {'Batch':<13} {'Exp':<11} {'Qty':<5} {'Amt':>10}\n"
    )
    bill_text += "-" * line_len + "\n"

    for child in self.cart_tree.get_children():
      v = self.cart_tree.item(child, "values")
      tags = self.cart_tree.item(child, "tags")
      
      sno = str(v[0])[:4]
      name = str(v[1])[:21]
      bno = str(v[2])[:12]
      exp = str(v[3])[:10]
      qty = str(v[4])[:4]
      
      rate = v[5]
      amt = (
          f"{float(tags[1]):.2f}"
          if (tags and len(tags) > 1)
          else f"{float(qty)*float(rate):.2f}"
      )
      
      bill_text += (
          f"{sno:<4} {name:<22} {bno:<13} {exp:<11} {qty:<5} {amt:>10}\n"
      )

    bill_text += "-" * line_len + "\n"
    bill_text += f"{'TOTAL AMOUNT: Rs. ' + f'{total:.2f}':>{line_len}}\n"
    bill_text += "=" * line_len + "\n\n"
    
    bill_text += f"{'----------------------------------------':^{line_len}}\n"
    bill_text += f"{'PHARMACIST SIGNATURE':^{line_len}}\n"
    bill_text += f"{'----------------------------------------':^{line_len}}\n"
    bill_text += f"{'GET WELL SOON! — THANK YOU':^{line_len}}\n"

    text_area.insert("1.0", bill_text)
    text_area.config(state="disabled")

    def print_bill():
      pdf_filename = f"Invoice_{bid}.txt"
      with open(pdf_filename, "w", encoding="utf-8") as f:
        f.write(bill_text)
      try:
        messagebox.showinfo(
            "Landscape Setting Reminder",
            "பிரிண்ட் விண்டோ திறந்தவுடன் ப்ரிண்டர் பிராபர்ட்டிஸில் (Printer"
            " Properties) 'Landscape'-ஐத் தேர்ந்தெடுக்கவும்.",
        )
        os.startfile(pdf_filename, "print")
        messagebox.showinfo("Success", "Sent to printer successfully!")
      except Exception as ex:
        messagebox.showinfo("Printed", f"Invoice saved as {pdf_filename}")
      preview_win.destroy()

    btn_f = tk.Frame(preview_win, bg="white")
    btn_f.pack(pady=10)

    tk.Button(
        btn_f,
        text="🖨️ Print Invoice",
        bg="green",
        fg="white",
        font=("Arial", 10, "bold"),
        command=print_bill,
    ).pack(side="left", padx=10)
    tk.Button(
        btn_f,
        text="❌ Close",
        bg="gray",
        fg="white",
        font=("Arial", 10, "bold"),
        command=preview_win.destroy,
    ).pack(side="left", padx=10)

  def view_latest_pdf(self):
    files = [
        f
        for f in os.listdir(".")
        if f.startswith("Invoice_") and f.endswith(".txt")
    ]
    if not files:
      messagebox.showwarning("எச்சரிக்கை", "தயாரான இன்வாய்ஸ்கள் எதுவும் இல்லை!")
      return
    latest_file = max(files, key=os.path.getmtime)
    try:
      os.startfile(latest_file)
    except Exception as ex:
      messagebox.showerror("பிழை", str(ex))

  def setup_return_tab(self):
    build_return_tab(self)

  def setup_purchase_tab(self):
    build_purchase_tab(self)

  def setup_reports_tab(self):
    build_reports_tab(self)

  def setup_h_register_tab(self):
    f = ttk.Frame(self.h_register_frame)
    f.pack(fill="both", expand=True, padx=10, pady=10)

    tk.Label(
        f,
        text="📖 Schedule H & H1 Drug Register (Date Range & Landscape Print)",
        font=("Arial", 14, "bold"),
        fg="darkblue",
    ).pack(pady=5)

    filter_f = tk.Frame(f, bg="#e0e0e0", bd=2, relief="groove")
    filter_f.pack(fill="x", padx=5, pady=5)

    tk.Label(
        filter_f, text="From (YYYY-MM-DD):", font=("Arial", 9, "bold"), bg="#e0e0e0"
    ).pack(side="left", padx=5, pady=5)
    self.h_from_ent = tk.Entry(filter_f, width=12, font=("Arial", 10))
    self.h_from_ent.pack(side="left", padx=5, pady=5)
    self.h_from_ent.insert(
        0, (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d")
    )

    tk.Label(
        filter_f, text="To (YYYY-MM-DD):", font=("Arial", 9, "bold"), bg="#e0e0e0"
    ).pack(side="left", padx=5, pady=5)
    self.h_to_ent = tk.Entry(filter_f, width=12, font=("Arial", 10))
    self.h_to_ent.pack(side="left", padx=5, pady=5)
    self.h_to_ent.insert(0, datetime.now().strftime("%Y-%m-%d"))

    tk.Button(
        filter_f,
        text="🔍 Filter Date",
        bg="teal",
        fg="white",
        font=("Arial", 9, "bold"),
        command=self.load_h_register_by_date,
    ).pack(side="left", padx=10, pady=5)

    tk.Button(
        filter_f,
        text="🖨️ Print Landscape (A4)",
        bg="green",
        fg="white",
        font=("Arial", 9, "bold"),
        command=self.print_h1_register,
    ).pack(side="right", padx=10, pady=5)

    self.h_tree = ttk.Treeview(
        f,
        columns=(
            "SaleItemID",
            "Bill ID",
            "Date",
            "Customer",
            "Doctor",
            "Medicine",
            "Batch",
            "Qty",
            "Expiry",
            "Sign",
        ),
        show="headings",
        height=18,
    )
    col_w = [0, 65, 100, 130, 130, 160, 95, 50, 95, 90]
    for idx, c in enumerate([
        "SaleItemID",
        "Bill ID",
        "Date",
        "Customer",
        "Doctor",
        "Medicine",
        "Batch",
        "Qty",
        "Expiry",
        "Sign",
    ]):
      self.h_tree.heading(c, text=c)
      self.h_tree.column(c, width=col_w[idx], anchor="center")
    self.h_tree.pack(fill="both", expand=True, padx=5, pady=5)

    self.h_tree.bind("<Delete>", self.delete_h_register_item)
    self.h_tree.bind("<Double-Button-1>", self.delete_h_register_item)

    self.load_h_register_data()

  def delete_h_register_item(self, event=None):
    selected = self.h_tree.selection()
    if not selected:
      messagebox.showwarning(
          "எச்சரிக்கை", "நீக்க வேண்டிய பதிவைத் தேர்ந்தெடுக்கவும்!"
      )
      return
    vals = self.h_tree.item(selected[0], "values")
    sale_item_id = vals[0]
    med_name = vals[5]
    if messagebox.askyesno(
        "உறுதிப்படுத்தல்",
        f"இந்த மருந்துப் பதிவை ({med_name}) நீக்க வேண்டுமா?",
    ):
      try:
        conn = sqlite3.connect("medibill.db", timeout=30.0)
        cursor = conn.cursor()
        cursor.execute("DELETE FROM sale_items WHERE id = ?", (sale_item_id,))
        conn.commit()
        conn.close()
        self.load_h_register_data()
        messagebox.showinfo("வெற்றி", "பதிவு வெற்றிகரமாக நீக்கப்பட்டது!")
      except Exception as ex:
        messagebox.showerror("பிழை", str(ex))

  def load_h_register_data(self):
    for i in self.h_tree.get_children():
      self.h_tree.delete(i)
    try:
      conn = sqlite3.connect("medibill.db", timeout=30.0)
      cursor = conn.cursor()
      cursor.execute("""
                SELECT si.id, s.id, s.bill_date, s.customer_name, s.doctor_name, si.medicine_name, si.batch_no, si.qty, si.expiry_date 
                FROM sales s JOIN sale_items si ON s.id = si.bill_id 
                WHERE si.schedule_type IN ('Schedule H', 'Schedule H1', 'Schedule X')
                ORDER BY s.id DESC
            """)
      for row in cursor.fetchall():
        b_dt = row[2]
        try:
          parsed_date = datetime.strptime(b_dt.split()[0], "%Y-%m-%d")
          b_dt_fmt = parsed_date.strftime("%d/%m/%Y")
        except:
          b_dt_fmt = b_dt

        d_name = row[4]
        if d_name and len(d_name) > 16:
          d_name = d_name[:14] + ".."

        formatted_row = (
            row[0],
            row[1],
            b_dt_fmt,
            row[3],
            d_name,
            row[5],
            row[6],
            row[7],
            row[8],
            "",
        )
        self.h_tree.insert("", "end", values=formatted_row)
      conn.close()
    except:
      pass

  def load_h_register_by_date(self):
    f_date = self.h_from_ent.get().strip()
    t_date = self.h_to_ent.get().strip()
    if not f_date or not t_date:
      messagebox.showwarning("Warning", "Enter both From and To dates!")
      return

    for i in self.h_tree.get_children():
      self.h_tree.delete(i)
    try:
      conn = sqlite3.connect("medibill.db", timeout=30.0)
      cursor = conn.cursor()
      cursor.execute(
          """
                SELECT si.id, s.id, s.bill_date, s.customer_name, s.doctor_name, si.medicine_name, si.batch_no, si.qty, si.expiry_date 
                FROM sales s JOIN sale_items si ON s.id = si.bill_id 
                WHERE si.schedule_type IN ('Schedule H', 'Schedule H1', 'Schedule X')
                AND date(s.bill_date) BETWEEN date(?) AND date(?)
                ORDER BY s.id DESC
            """,
          (f_date, t_date),
      )
      for row in cursor.fetchall():
        b_dt = row[2]
        try:
          parsed_date = datetime.strptime(b_dt.split()[0], "%Y-%m-%d")
          b_dt_fmt = parsed_date.strftime("%d/%m/%Y")
        except:
          b_dt_fmt = b_dt

        d_name = row[4]
        if d_name and len(d_name) > 16:
          d_name = d_name[:14] + ".."

        formatted_row = (
            row[0],
            row[1],
            b_dt_fmt,
            row[3],
            d_name,
            row[5],
            row[6],
            row[7],
            row[8],
            "",
        )
        self.h_tree.insert("", "end", values=formatted_row)
      conn.close()
    except Exception as ex:
      messagebox.showerror("Error", str(ex))

  def print_h1_register(self):
    children = self.h_tree.get_children()
    if not children:
      messagebox.showwarning("எச்சரிக்கை", "பிரிண்ட் செய்ய டேட்டா எதுவும் இல்லை!")
      return

    store_name = self.get_setting("store_name")
    store_addr = self.get_setting("store_address")
    dl_no = self.get_setting("dl_no")
    f_date = self.h_from_ent.get().strip()
    t_date = self.h_to_ent.get().strip()

    preview_win = tk.Toplevel(self.root)
    preview_win.title("Print Preview - Landscape A4")
    preview_win.geometry("900x650")
    preview_win.config(bg="white")

    text_area = tk.Text(
        preview_win, font=("Courier New", 9), bg="white", fg="black", wrap="none"
    )
    text_area.pack(fill="both", expand=True, padx=10, pady=10)

    report_text = "=" * 145 + "\n"
    report_text += f" {store_name}\n"
    report_text += f" {store_addr}\n"
    report_text += f" DL.No: {dl_no}\n"
    report_text += (
        f" From: {f_date} - To: {t_date} | SCHEDULE H & H1 DRUG REGISTER"
        " (LANDSCAPE)\n"
    )
    report_text += "=" * 145 + "\n"

    cols = [
        "Bill ID",
        "Date",
        "Customer Name",
        "Doctor Name",
        "Medicine Name",
        "Batch No",
        "Qty",
        "Expiry",
        "Pharmacist Sign",
    ]
    widths = [8, 12, 22, 22, 25, 14, 5, 13, 20]

    header_line = "".join([f"{cols[i]:<{widths[i]}}" for i in range(len(cols))])
    report_text += header_line + "\n"
    report_text += "-" * 145 + "\n"

    for child in children:
      vals = self.h_tree.item(child, "values")
      print_vals = [
          vals[1],
          vals[2],
          vals[3],
          vals[4],
          vals[5],
          vals[6],
          vals[7],
          vals[8],
          "",
      ]
      row_line = "".join(
          [f"{str(print_vals[i]):<{widths[i]}}" for i in range(len(print_vals))]
      )
      report_text += row_line + "\n"

    report_text += "=" * 145 + "\n"

    text_area.insert("1.0", report_text)
    text_area.config(state="disabled")

    def trigger_print():
      filename = "H1_Register_Landscape_Print.txt"
      with open(filename, "w", encoding="utf-8") as f:
        f.write(report_text)
      try:
        messagebox.showinfo(
            "Landscape Setting Reminder",
            "பிரிண்ட் விண்டோ திறந்தவுடன் ப்ரிண்டர் பிராபர்ட்டிஸில் (Printer"
            " Properties) 'Landscape'-ஐத் தேர்ந்தெடுக்கவும்.",
        )
        os.startfile(filename, "print")
        preview_win.destroy()
      except Exception as ex:
        messagebox.showerror("பிழை", str(ex))

    btn_f = tk.Frame(preview_win, bg="white")
    btn_f.pack(pady=10)

    tk.Button(
        btn_f,
        text="🖨️ Print to Landscape A4",
        bg="green",
        fg="white",
        font=("Arial", 11, "bold"),
        command=trigger_print,
    ).pack(side="left", padx=10)
    tk.Button(
        btn_f,
        text="❌ Close",
        bg="gray",
        fg="white",
        font=("Arial", 11, "bold"),
        command=preview_win.destroy,
    ).pack(side="left", padx=10)

  def setup_product_tab(self):
    build_product_tab(self)

  def setup_stock_tab(self):
    build_stock_tab(self)

  def setup_daily_register_tab(self):
    build_daily_register_tab(self, self.daily_reg_frame)

  def setup_customer_history_tab(self):
    build_customer_history_tab(self)

def launch_main_app(username, role):
    start_mobile_server()  # 🟢 இங்கே சர்வர் ஸ்டார்ட் ஆகும்
    main_root = tk.Tk()
    app = MediBillApp(main_root, username, role)
    main_root.mainloop()

if __name__ == "__main__":
    login_root = tk.Tk()
    LoginWindow(login_root, launch_main_app)
    login_root.mainloop()
