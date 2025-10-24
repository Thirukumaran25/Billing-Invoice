import customtkinter as ctk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime
import sqlite3
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
import os
import platform
import subprocess

# -------------------- APP CONFIG --------------------
ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")
ctk.set_widget_scaling(1.2) 

app = ctk.CTk()
app.title("🧾 Modern Billing & Invoice Management System")
app.geometry("1000x700")

# -------------------- TABLE FONT STYLE --------------------
style = ttk.Style()
style.configure("Treeview", font=("Helvetica", 14))  
style.configure("Treeview.Heading", font=("Helvetica", 15, "bold"),
                foreground="red", background="#3498db")    
style.map("Treeview.Heading", background=[('active', '#2980b9')])
style.configure("Treeview", rowheight=32) 

# -------------------- DATABASE --------------------
conn = sqlite3.connect("billing_system.db")
c = conn.cursor()

c.execute('''CREATE TABLE IF NOT EXISTS invoices (
    invoice_no TEXT PRIMARY KEY,
    customer_name TEXT,
    date TEXT,
    subtotal REAL,
    gst REAL,
    total REAL
)''')

c.execute('''CREATE TABLE IF NOT EXISTS items (
    invoice_no TEXT,
    item_name TEXT,
    quantity INTEGER,
    price REAL,
    amount REAL
)''')
conn.commit()

# -------------------- VARIABLES --------------------
invoice_no = ctk.StringVar(value=f"INV{datetime.now().strftime('%Y%m%d%H%M%S')}")
customer_name = ctk.StringVar()
date_var = ctk.StringVar(value=datetime.now().strftime("%Y-%m-%d"))
item_name = ctk.StringVar()
quantity = ctk.IntVar(value=0)
price = ctk.DoubleVar(value=0)
subtotal = ctk.DoubleVar(value=0)
gst = ctk.DoubleVar(value=0)
total = ctk.DoubleVar(value=0)
items_list = []

# -------------------- FUNCTIONS --------------------
def add_item():
    if not item_name.get() or quantity.get() <= 0 or price.get() <= 0:
        messagebox.showerror("Error", "Enter valid item details.")
        return
    amount = quantity.get() * price.get()
    items_list.append((item_name.get(), quantity.get(), price.get(), amount))
    update_table()
    item_name.set("")
    quantity.set(0)
    price.set(0)
    update_totals()


def update_table():
    for row in item_table.get_children():
        item_table.delete(row)
    for item in items_list:
        item_table.insert("", "end", values=item)


def update_totals():
    sub = sum(i[3] for i in items_list)
    gst_amt = sub * 0.18
    total_amt = sub + gst_amt
    subtotal.set(round(sub, 2))
    gst.set(round(gst_amt, 2))
    total.set(round(total_amt, 2))


def generate_pdf(file_path):
    """Generate professional invoice PDF."""
    shop_name = "ABC Traders Pvt. Ltd."
    shop_address = "123 Main Road, City Center, Mumbai - 400001"
    shop_contact = "Phone: +91 98765 43210 | Email: info@abctraders.in"
    shop_gstin = "GSTIN: 27ABCDE1234F1Z5"

    cpdf = canvas.Canvas(file_path, pagesize=A4)
    width, height = A4

    # Header
    cpdf.setFont("Helvetica-Bold", 18)
    cpdf.drawCentredString(width / 2, height - 50, shop_name)
    cpdf.setFont("Helvetica", 10)
    cpdf.drawCentredString(width / 2, height - 65, shop_address)
    cpdf.drawCentredString(width / 2, height - 80, shop_contact)
    cpdf.drawCentredString(width / 2, height - 95, shop_gstin)
    cpdf.line(40, height - 105, width - 40, height - 105)

    # Invoice details
    cpdf.setFont("Helvetica-Bold", 14)
    cpdf.drawString(50, height - 130, "TAX INVOICE")

    cpdf.setFont("Helvetica", 11)
    cpdf.drawString(50, height - 150, f"Invoice No: {invoice_no.get()}")
    cpdf.drawString(300, height - 150, f"Date: {date_var.get()}")
    cpdf.drawString(50, height - 165, f"Customer: {customer_name.get()}")
    cpdf.line(40, height - 175, width - 40, height - 175)

    # Table header
    y = height - 195
    cpdf.setFont("Helvetica-Bold", 11)
    cpdf.drawString(50, y, "Item")
    cpdf.drawString(280, y, "Qty")
    cpdf.drawString(340, y, "Price")
    cpdf.drawString(420, y, "Amount")
    cpdf.line(40, y - 5, width - 40, y - 5)
    y -= 20

    # Table items
    cpdf.setFont("Helvetica", 10)
    for item in items_list:
        cpdf.drawString(50, y, item[0])
        cpdf.drawRightString(320, y, str(item[1]))
        cpdf.drawRightString(390, y, f"{item[2]:.2f}")
        cpdf.drawRightString(500, y, f"{item[3]:.2f}")
        y -= 18
        if y < 100:
            cpdf.showPage()
            y = height - 100

    cpdf.line(40, y - 5, width - 40, y - 5)
    y -= 25

    # Totals
    cpdf.setFont("Helvetica-Bold", 11)
    cpdf.drawRightString(420, y, "Subtotal:")
    cpdf.setFont("Helvetica", 10)
    cpdf.drawRightString(500, y, f"{subtotal.get():.2f}")
    y -= 15
    cpdf.setFont("Helvetica-Bold", 11)
    cpdf.drawRightString(420, y, "GST (18%):")
    cpdf.setFont("Helvetica", 10)
    cpdf.drawRightString(500, y, f"{gst.get():.2f}")
    y -= 15
    cpdf.setFont("Helvetica-Bold", 12)
    cpdf.drawRightString(420, y, "TOTAL AMOUNT:")
    cpdf.setFont("Helvetica-Bold", 12)
    cpdf.drawRightString(500, y, f"₹ {total.get():.2f}")
    y -= 25
    cpdf.line(40, y, width - 40, y)
    y -= 30

    # Footer
    cpdf.setFont("Helvetica-Oblique", 9)
    cpdf.drawCentredString(width / 2, y, "Thank you for shopping with us!")
    cpdf.drawCentredString(width / 2, y - 12, "This is a computer-generated invoice and does not require a signature.")
    cpdf.save()

    # Auto-open
    try:
        if platform.system() == "Windows":
            os.startfile(file_path)
        elif platform.system() == "Darwin":
            subprocess.call(["open", file_path])
        else:
            subprocess.call(["xdg-open", file_path])
    except Exception as e:
        messagebox.showwarning("Warning", f"PDF saved but could not open automatically.\n{e}")


def save_invoice():
    if not customer_name.get() or not items_list:
        messagebox.showerror("Error", "Please enter customer name and add at least one item.")
        return

    file_path = filedialog.asksaveasfilename(
        defaultextension=".pdf",
        initialfile=f"{invoice_no.get()}.pdf",
        filetypes=[("PDF files", "*.pdf")],
        title="Save Invoice As"
    )
    if not file_path:
        return

    # Save data
    c.execute("INSERT INTO invoices VALUES (?, ?, ?, ?, ?, ?)",
              (invoice_no.get(), customer_name.get(), date_var.get(),
               subtotal.get(), gst.get(), total.get()))
    for item in items_list:
        c.execute("INSERT INTO items VALUES (?, ?, ?, ?, ?)",
                  (invoice_no.get(), item[0], item[1], item[2], item[3]))
    conn.commit()

    generate_pdf(file_path)
    messagebox.showinfo("Success", f"Invoice saved and PDF generated:\n{os.path.basename(file_path)}")
    reset_form()


def reset_form():
    global items_list
    invoice_no.set(f"INV{datetime.now().strftime('%Y%m%d%H%M%S')}")
    customer_name.set("")
    items_list = []
    update_table()
    update_totals()


def show_report(period):
    """Show daily or monthly report in a popup window with table format."""
    if period == "daily":
        title = "Daily Sales Report"
        today = datetime.now().strftime("%Y-%m-%d")
        c.execute("SELECT * FROM invoices WHERE date=?", (today,))
    elif period == "monthly":
        title = "Monthly Sales Report"
        month = datetime.now().strftime("%Y-%m")
        c.execute("SELECT * FROM invoices WHERE date LIKE ?", (f"{month}%",))
    else:
        return

    rows = c.fetchall()

    report_win = ctk.CTkToplevel(app)
    report_win.title(title)
    report_win.geometry("850x450")

    ctk.CTkLabel(report_win, text=title, font=ctk.CTkFont(size=22, weight="bold")).pack(pady=10)

    table_frame = ctk.CTkFrame(report_win)
    table_frame.pack(fill="both", expand=True, padx=10, pady=10)

    columns = ("Invoice No", "Customer", "Date", "Subtotal", "GST", "Total")
    report_table = ttk.Treeview(table_frame, columns=columns, show="headings", height=10)
    for col in columns:
        report_table.heading(col, text=col)
        report_table.column(col, width=130, anchor="center")
    report_table.pack(fill="both", expand=True, side="left")

    scroll_y = ttk.Scrollbar(table_frame, orient="vertical", command=report_table.yview)
    report_table.configure(yscrollcommand=scroll_y.set)
    scroll_y.pack(side="right", fill="y")

    for row in rows:
        report_table.insert("", "end", values=row)

    total_sales = sum(r[5] for r in rows) if rows else 0
    ctk.CTkLabel(report_win, text=f"Total Sales: ₹{total_sales:.2f}",
                 font=ctk.CTkFont(size=16, weight="bold"), text_color="#2ecc71").pack(pady=5)

    if not rows:
        ctk.CTkLabel(report_win, text="No records found.", text_color="red").pack(pady=5)


# -------------------- UI LAYOUT --------------------
header = ctk.CTkLabel(app, text="🧾 Billing & Invoice Management System",
                      font=ctk.CTkFont(size=28, weight="bold"))
header.pack(pady=15)

frame_top = ctk.CTkFrame(app, corner_radius=10)
frame_top.pack(fill="x", padx=20, pady=10)
ctk.CTkLabel(frame_top, text="Invoice No", font=ctk.CTkFont(size=15)).grid(row=0, column=0, padx=10, pady=5)
ctk.CTkEntry(frame_top, textvariable=invoice_no, width=150, state="readonly", font=ctk.CTkFont(size=14)).grid(row=0, column=1)
ctk.CTkLabel(frame_top, text="Customer Name", font=ctk.CTkFont(size=15)).grid(row=0, column=2, padx=10)
ctk.CTkEntry(frame_top, textvariable=customer_name, width=200, font=ctk.CTkFont(size=14)).grid(row=0, column=3)
ctk.CTkLabel(frame_top, text="Date", font=ctk.CTkFont(size=15)).grid(row=0, column=4, padx=10)
ctk.CTkEntry(frame_top, textvariable=date_var, width=120, state="readonly", font=ctk.CTkFont(size=14)).grid(row=0, column=5)

frame_item = ctk.CTkFrame(app, corner_radius=10)
frame_item.pack(fill="x", padx=20, pady=10)
ctk.CTkLabel(frame_item, text="Item Name", font=ctk.CTkFont(size=15)).grid(row=0, column=0, padx=10)
ctk.CTkEntry(frame_item, textvariable=item_name, width=200, font=ctk.CTkFont(size=14)).grid(row=0, column=1)
ctk.CTkLabel(frame_item, text="Quantity", font=ctk.CTkFont(size=15)).grid(row=0, column=2, padx=10)
ctk.CTkEntry(frame_item, textvariable=quantity, width=100, font=ctk.CTkFont(size=14)).grid(row=0, column=3)
ctk.CTkLabel(frame_item, text="Price", font=ctk.CTkFont(size=15)).grid(row=0, column=4, padx=10)
ctk.CTkEntry(frame_item, textvariable=price, width=100, font=ctk.CTkFont(size=14)).grid(row=0, column=5)
ctk.CTkButton(frame_item, text="Add Item ➕", command=add_item, width=130, font=ctk.CTkFont(size=14)).grid(row=0, column=6, padx=15)

frame_table = ctk.CTkFrame(app)
frame_table.pack(fill="both", expand=True, padx=20, pady=10)
columns = ("Item", "Quantity", "Price", "Amount")
item_table = ttk.Treeview(frame_table, columns=columns, show="headings", height=8)
for col in columns:
    item_table.heading(col, text=col)
    item_table.column(col, width=180)
item_table.pack(fill="both", expand=True)

frame_summary = ctk.CTkFrame(app)
frame_summary.pack(fill="x", padx=20, pady=10)
ctk.CTkLabel(frame_summary, text="Subtotal", font=ctk.CTkFont(size=15)).grid(row=0, column=0, padx=10)
ctk.CTkEntry(frame_summary, textvariable=subtotal, width=100, state="readonly", font=ctk.CTkFont(size=14)).grid(row=0, column=1)
ctk.CTkLabel(frame_summary, text="GST (18%)", font=ctk.CTkFont(size=15)).grid(row=0, column=2, padx=10)
ctk.CTkEntry(frame_summary, textvariable=gst, width=100, state="readonly", font=ctk.CTkFont(size=14)).grid(row=0, column=3)
ctk.CTkLabel(frame_summary, text="Total", font=ctk.CTkFont(size=15)).grid(row=0, column=4, padx=10)
ctk.CTkEntry(frame_summary, textvariable=total, width=100, state="readonly", font=ctk.CTkFont(size=14)).grid(row=0, column=5)

frame_btn = ctk.CTkFrame(app)
frame_btn.pack(pady=15)
ctk.CTkButton(frame_btn, text="💾 Save & Generate PDF", command=save_invoice, fg_color="#2ecc71", width=200, font=ctk.CTkFont(size=15)).grid(row=0, column=0, padx=10)
ctk.CTkButton(frame_btn, text="📅 Daily Report", command=lambda: show_report("daily"), fg_color="#3498db", width=160, font=ctk.CTkFont(size=15)).grid(row=0, column=1, padx=10)
ctk.CTkButton(frame_btn, text="📆 Monthly Report", command=lambda: show_report("monthly"), fg_color="#2980b9", width=160, font=ctk.CTkFont(size=15)).grid(row=0, column=2, padx=10)
ctk.CTkButton(frame_btn, text="♻️ Reset", command=reset_form, fg_color="#7f8c8d", width=120, font=ctk.CTkFont(size=15)).grid(row=0, column=3, padx=10)

app.mainloop()
