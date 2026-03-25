import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ExifTags, ImageTk
import webbrowser
from fpdf import FPDF
import os

# ---------------------------
# EXIT FUNCTION
# ---------------------------
def exit_app():
    if messagebox.askokcancel("Close", "Are you sure you want to Close?"):
        root.destroy()

# ---------------------------
# EXIF + GPS PROCESSING
# ---------------------------
def get_exif_data(image_path):
    try:
        image = Image.open(image_path)
        exif_data = image._getexif()
    except Exception:
        return None

    if not exif_data:
        return None

    exif = {}
    for tag, value in exif_data.items():
        decoded = ExifTags.TAGS.get(tag, tag)
        if decoded == "GPSInfo":
            gps_data = {}
            for t in value:
                sub_decoded = ExifTags.GPSTAGS.get(t, t)
                gps_data[sub_decoded] = value[t]
            exif["GPSInfo"] = gps_data
        else:
            exif[decoded] = value
    return exif

def to_float(x):
    try:
        return float(x)
    except TypeError:
        return float(x[0]) / float(x[1])

def convert_to_degrees(value):
    try:
        d = to_float(value[0])
        m = to_float(value[1])
        s = to_float(value[2])
        return d + (m / 60.0) + (s / 3600.0)
    except Exception:
        try:
            return float(value)
        except Exception:
            return None

def extract_gps(exif_data):
    if not exif_data or "GPSInfo" not in exif_data:
        return None
    gps = exif_data["GPSInfo"]
    try:
        lat = convert_to_degrees(gps.get("GPSLatitude"))
        lon = convert_to_degrees(gps.get("GPSLongitude"))
        if lat is None or lon is None:
            return None
        if gps.get("GPSLatitudeRef", "N") != "N":
            lat = -lat
        if gps.get("GPSLongitudeRef", "E") != "E":
            lon = -lon
        return lat, lon
    except Exception:
        return None

# ---------------------------
# METADATA WINDOW (FIXED)
# ---------------------------
def show_metadata_window():
    if not current_exif:
        messagebox.showwarning("No Metadata", "No EXIF data available.")
        return

    meta_win = tk.Toplevel(root)
    meta_win.title("Image Metadata")
    meta_win.geometry("500x400")

    text_area = tk.Text(meta_win, wrap="word")
    text_area.pack(expand=True, fill="both")

    scrollbar = tk.Scrollbar(text_area)
    scrollbar.pack(side="right", fill="y")

    text_area.config(yscrollcommand=scrollbar.set)
    scrollbar.config(command=text_area.yview)

    for key, value in current_exif.items():

        # ❌ Remove unwanted / binary tags
        if key in (39594,34974,34965,39321,42593, "MakerNote", "UserComment"):
            continue

        # ❌ Skip binary blobs
        if isinstance(value, (bytes, bytearray)):
            continue

        # GPS handling
        if isinstance(value, dict):
            text_area.insert("end", f"\n{key}:\n")
            for sub_key, sub_value in value.items():
                text_area.insert("end", f"   {sub_key}: {sub_value}\n")
        else:
            text_area.insert("end", f"{key}: {value}\n")

# ---------------------------
# PDF REPORT
# ---------------------------
def generate_pdf(image_path, exif_data, coords):
    pdf = FPDF()
    pdf.add_page()

    pdf.set_font("Arial", "B", 16)
    pdf.cell(0, 10, "Image Metadata and GPS Extraction Report", ln=True, align="C")
    pdf.ln(10)

    pdf.image(image_path, w=120)
    pdf.ln(10)

    pdf.set_font("Arial", "", 12)
    pdf.cell(0, 10, "EXIF Metadata:", ln=True)

    for key, value in exif_data.items():
        if key in ("GPSInfo", "UserComment", "MakerNote"):
            continue
        if isinstance(value, (bytes, bytearray)):
            continue
        if str(key) in ("39321", "34974", "34965", "42593", "39594"):
            continue
        pdf.multi_cell(0, 8, f"{key}: {value}")

    if coords:
        lat, lon = coords
        pdf.ln(5)
        pdf.cell(0, 10, f"GPS Coordinates: {lat:.6f}, {lon:.6f}", ln=True)
        pdf.cell(0, 10, f"Google Maps: https://www.google.com/maps?q={lat},{lon}", ln=True)

    pdf_path = os.path.splitext(image_path)[0] + "_report.pdf"
    pdf.output(pdf_path)
    messagebox.showinfo("PDF Generated", f"PDF saved:\n{pdf_path}")

# ---------------------------
# GUI FUNCTIONS
# ---------------------------
current_image_path = None
current_exif = None
current_coords = None
photo_img = None
image_list = []
current_index = 0

def load_image(file_path):
    global current_image_path, current_exif, current_coords, photo_img
    current_image_path = file_path
    current_exif = get_exif_data(file_path)
    current_coords = extract_gps(current_exif)

    image = Image.open(file_path)
    image.thumbnail((300, 250))
    photo_img = ImageTk.PhotoImage(image)
    img_label.config(image=photo_img)

    if current_coords:
        lat, lon = current_coords
        result_text.set(f"GPS: Lat: {lat:.6f},  Log: {lon:.6f}")
    else:
        result_text.set("GPS Coordinates Not available")

    btn_maps.config(state="normal" if current_coords else "disabled")
    btn_pdf.config(state="normal" if current_exif else "disabled")
    btn_metadata.config(state="normal" if current_exif else "disabled")

def open_image():
    global image_list, current_index

    file_path = filedialog.askopenfilename(
        filetypes=[("Image Files", "*.jpg *.jpeg *.png")]
    )
    if not file_path:
        return

    file_path = os.path.abspath(file_path)

    folder = os.path.dirname(file_path)
    image_list = [os.path.abspath(os.path.join(folder, f))
                  for f in os.listdir(folder)
                  if f.lower().endswith((".jpg", ".jpeg", ".png"))]
    image_list.sort()
    current_index = image_list.index(file_path)

    load_image(file_path)
    update_navigation_buttons()

def navigate_image(step):
    global current_index
    if not image_list:
        return
    current_index = (current_index + step) % len(image_list)
    load_image(image_list[current_index])
    update_navigation_buttons()

def update_navigation_buttons():
    btn_prev.config(state="normal" if len(image_list) > 1 else "disabled")
    btn_next.config(state="normal" if len(image_list) > 1 else "disabled")

def open_in_google_maps():
    if current_coords:
        lat, lon = current_coords
        webbrowser.open(f"https://www.google.com/maps?q={lat},{lon}")
    else:
        messagebox.showwarning("No Coordinates", "No GPS coordinates found.")

def generate_report():
    if current_image_path and current_exif:
        generate_pdf(current_image_path, current_exif, current_coords)
    else:
        messagebox.showwarning("No Image", "Load an image first.")

# ---------------------------
# GUI SETUP
# ---------------------------
root = tk.Tk()
root.title("Image Metadata & GPS Extractor")
root.geometry("700x600")
root.resizable(False, False)

root.protocol("WM_DELETE_WINDOW", exit_app)

tk.Label(root, text="Image Metadata & GPS Extractor", font=("Arial", 14)).pack(pady=10)

tk.Button(root, text="Load Image", command=open_image).pack(pady=5)

img_label = tk.Label(root)
img_label.pack(pady=5)

result_text = tk.StringVar()
tk.Label(root, textvariable=result_text, fg="blue").pack(pady=5)

nav_frame = tk.Frame(root)
nav_frame.pack(pady=5)

btn_prev = tk.Button(nav_frame, text="⬅ Previous", command=lambda: navigate_image(-1))
btn_prev.pack(side="left", padx=25)
btn_prev.config(state="disabled")

btn_next = tk.Button(nav_frame, text="Next ➡", command=lambda: navigate_image(1))
btn_next.pack(side="right", padx=25)
btn_next.config(state="disabled")

btn_maps = tk.Button(root, text="Locate on Google Maps", command=open_in_google_maps)
btn_maps.pack(pady=5)
btn_maps.config(state="disabled")

btn_pdf = tk.Button(root, text="Create Report", command=generate_report)
btn_pdf.pack(pady=5)
btn_pdf.config(state="disabled")

# Metadata button
btn_metadata = tk.Button(root, text="View Full Metadata", command=show_metadata_window)
btn_metadata.pack(pady=5)
btn_metadata.config(state="disabled")

# Exit button
tk.Button(root, text="Close", command=exit_app, bg="red", fg="white").pack(pady=10)

root.mainloop()