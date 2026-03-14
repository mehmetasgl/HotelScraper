import tkinter as tk
from tkinter import ttk, messagebox
import webbrowser
import requests
from bs4 import BeautifulSoup
import pandas as pd
from datetime import datetime
from tkcalendar import DateEntry
import os
import sys

# Language dictionaries
texts = {
    'English': {
        'select_city': 'Select City:',
        'checkin_date': 'Check-in Date:',
        'checkout_date': 'Check-out Date:',
        'currency': 'Currency:',
        'search_hotels': 'Search Hotels',
        'info': 'Info',
        'network_error': 'Network Error',
        'failed_fetch': 'Failed to fetch data:',
        'error': 'Error',
        'fill_fields': 'Please fill all fields.',
        'invalid_date': 'Invalid date format. Please use YYYY-MM-DD.',
        'no_hotels': 'No hotels found or failed to fetch data.',
        'please_select_city': 'Please select a city.',
        'language': 'Language:',
        'checkin_checkout_future': 'Check-in and Check-out dates must be future dates.',
        'checkout_after_checkin': 'Check-out date must be after check-in date.',
    },
    'Turkish': {
        'select_city': 'Şehir Seçin:',
        'checkin_date': 'Giriş Tarihi:',
        'checkout_date': 'Çıkış Tarihi:',
        'currency': 'Para Birimi:',
        'search_hotels': 'Otel Ara',
        'info': 'Bilgi',
        'network_error': 'Ağ Hatası',
        'failed_fetch': 'Veri alınamadı:',
        'error': 'Hata',
        'fill_fields': 'Lütfen tüm alanları doldurun.',
        'invalid_date': 'Geçersiz tarih formatı. Lütfen YYYY-AA-GG kullanın.',
        'no_hotels': 'Hiçbir otel bulunamadı veya veri alınamadı.',
        'please_select_city': 'Lütfen bir şehir seçin.',
        'language': 'Dil:',
        'checkin_checkout_future': 'Giriş ve çıkış tarihleri gelecek tarihler olmalıdır.',
        'checkout_after_checkin': 'Çıkış tarihi giriş tarihinden sonra olmalıdır.',
    }
}

# Default language
current_language = 'English'

# Function to change language
def change_language(*args):
    global current_language
    current_language = language_var.get()
    update_texts()

# Function to update texts based on selected language
def update_texts():
    city_label.config(text=texts[current_language]['select_city'])
    checkin_label.config(text=texts[current_language]['checkin_date'])
    checkout_label.config(text=texts[current_language]['checkout_date'])
    currency_label.config(text=texts[current_language]['currency'])
    search_button.config(text=texts[current_language]['search_hotels'])
    info_button.config(text=texts[current_language]['info'])
    language_label.config(text=texts[current_language]['language'])

# Function to scrape hotel data from Booking.com
def scrape_hotels(city, checkin, checkout):
    try:
        url = f'https://www.booking.com/searchresults.html?ss={city}&checkin={checkin}&checkout={checkout}&group_adults=2&no_rooms=1&group_children=0&selected_currency=EUR'
        headers = {
            'User-Agent': 'Mozilla/5.0 (X11; CrOS x86_64 8172.45.0) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/51.0.2704.64 Safari/537.36',
            'Accept-Language': 'en-US, en;q=0.5'
        }
        response = requests.get(url, headers=headers)
        response.raise_for_status()
    except requests.RequestException as e:
        messagebox.showerror(texts[current_language]['network_error'], f"{texts[current_language]['failed_fetch']} {e}")
        return []

    soup = BeautifulSoup(response.text, 'html.parser')
    hotels = soup.findAll('div', {'data-testid': 'property-card'})
    hotels_data = []

    for hotel in hotels[:10]:
        title_element = hotel.find('div', {'data-testid': 'title'})
        title = title_element.text.strip() if title_element else "NOT GIVEN"

        address_element = hotel.find('span', {'data-testid': 'address'})
        address = address_element.text.strip() if address_element else "NOT GIVEN"

        distance_element = hotel.find('span', {'data-testid': 'distance'})
        distance = distance_element.text.strip() if distance_element else "NOT GIVEN"

        rating_element = hotel.find('div', {'data-testid': 'review-score'})
        rating = rating_element.text.strip() if rating_element else "NOT GIVEN"

        price_element = hotel.find('span', {'data-testid': 'price-and-discounted-price'})
        price = price_element.text.strip() if price_element else "NOT GIVEN"

        hotels_data.append({
            'title': title,
            'address': address,
            'distance': distance,
            'rating': rating,
            'price': price
        })

    return hotels_data

# Function to fetch and display hotels in the GUI
def fetch_hotels():
    city = city_var.get()
    checkin = checkin_entry.get_date().strftime("%Y-%m-%d")
    checkout = checkout_entry.get_date().strftime("%Y-%m-%d")
    currency = currency_var.get()

    if not city or not checkin or not checkout:
        messagebox.showerror(texts[current_language]['error'], texts[current_language]['fill_fields'])
        return

    try:
        checkin_date = datetime.strptime(checkin, "%Y-%m-%d")
        checkout_date = datetime.strptime(checkout, "%Y-%m-%d")
        current_date = datetime.now()

        if checkin_date < current_date or checkout_date < current_date:
            messagebox.showerror(texts[current_language]['error'], texts[current_language]['checkin_checkout_future'])
            return
        if checkout_date <= checkin_date:
            messagebox.showerror(texts[current_language]['error'], texts[current_language]['checkout_after_checkin'])
            return
    except ValueError:
        messagebox.showerror(texts[current_language]['error'], texts[current_language]['invalid_date'])
        return

    hotels_data = scrape_hotels(city, checkin, checkout)

    if not hotels_data:
        messagebox.showerror(texts[current_language]['error'], texts[current_language]['no_hotels'])
        return

    hotels_data = [hotel for hotel in hotels_data if hotel['rating'] != "NOT GIVEN"]
    hotels_data.sort(key=lambda x: x['rating'], reverse=True)

    if currency == "TL":
        for hotel in hotels_data:
            if hotel['price'] != "NOT GIVEN":
                try:
                    price_in_euro = float(hotel['price'].replace("€", "").replace(",", ""))
                    hotel['price'] = f"{price_in_euro * 30:.2f} TL"
                except ValueError:
                    hotel['price'] = "NOT GIVEN"

    hotel_textbox.config(state=tk.NORMAL)
    hotel_textbox.delete(1.0, tk.END)
    for hotel in hotels_data[:5]:
        hotel_textbox.insert(tk.END, f"Title: {hotel['title']}\n")
        hotel_textbox.insert(tk.END, f"Address: {hotel['address']}\n")
        hotel_textbox.insert(tk.END, f"Distance to City Center: {hotel['distance']}\n")
        hotel_textbox.insert(tk.END, f"Rating: {hotel['rating']}\n")
        hotel_textbox.insert(tk.END, f"Price: {hotel['price']}\n")

        location_button = tk.Button(hotel_textbox, text="Location", command=lambda title=hotel['title']: open_location(title))
        hotel_textbox.window_create(tk.END, window=location_button)
        hotel_textbox.insert(tk.END, "\n" + "-" * 50 + "\n")

    hotel_textbox.config(state=tk.DISABLED)

    # Save all hotel data to a CSV file
    df = pd.DataFrame(hotels_data)
    csv_path = os.path.join(os.path.dirname(sys.executable), "hotels.csv")
    df.to_csv(csv_path, index=False)

    messagebox.showinfo("Success", "Hotel information saved to hotels.csv")

def open_location(title):
    url = f"https://www.google.com/maps/search/?api=1&query={title.replace(' ', '+')}"
    webbrowser.open(url)

def open_wikipedia():
    city = city_var.get()
    if city:
        url = f"https://en.wikipedia.org/wiki/{city.replace(' ', '_')}"
        webbrowser.open(url)
    else:
        messagebox.showerror(texts[current_language]['error'], texts[current_language]['please_select_city'])

root = tk.Tk()
root.title("Best Hotels for You")

# Language selection
language_label = tk.Label(root, text=texts[current_language]['language'])
language_label.grid(row=1, column=0, padx=10, pady=10)
language_var = tk.StringVar(value='English')
language_menu = ttk.Combobox(root, textvariable=language_var, values=['English', 'Turkish'])
language_menu.grid(row=1, column=1, padx=10, pady=10, sticky="w")
language_var.trace('w', change_language)

# City selection
city_label = tk.Label(root, text=texts[current_language]['select_city'])
city_label.grid(row=2, column=0, padx=10, pady=10)
cities = ["Amsterdam", "Berlin", "London", "Paris", "Rome", "Madrid", "Vienna", "Prague", "Lisbon", "Barcelona"]
city_var = tk.StringVar()
city_menu = ttk.Combobox(root, textvariable=city_var, values=cities)
city_menu.grid(row=2, column=1, padx=10, pady=10, sticky="w")

# Date selection
checkin_label = tk.Label(root, text=texts[current_language]['checkin_date'])
checkin_label.grid(row=3, column=0, padx=10, pady=10)
checkin_entry = DateEntry(root, date_pattern='y-mm-dd', width=12, background='darkblue', foreground='white', borderwidth=2)
checkin_entry.grid(row=3, column=1, padx=10, pady=10, sticky="w")

checkout_label = tk.Label(root, text=texts[current_language]['checkout_date'])
checkout_label.grid(row=4, column=0, padx=10, pady=10)
checkout_entry = DateEntry(root, date_pattern='y-mm-dd', width=12, background='darkblue', foreground='white', borderwidth=2)
checkout_entry.grid(row=4, column=1, padx=10, pady=10, sticky="w")

# Currency toggle
currency_var = tk.StringVar(value="Euro")
currency_label = tk.Label(root, text=texts[current_language]['currency'])
currency_label.grid(row=5, column=0, padx=10, pady=10)
euro_radio = tk.Radiobutton(root, text="Euro", variable=currency_var, value="Euro")
euro_radio.grid(row=5, column=1, padx=10, pady=10, sticky="w")
tl_radio = tk.Radiobutton(root, text="TL", variable=currency_var, value="TL")
tl_radio.grid(row=5, column=2, padx=10, pady=10, sticky="w")

# Display area for hotels
display_frame = tk.Frame(root)
display_frame.grid(row=6, column=0, columnspan=3, padx=10, pady=10)
hotel_textbox = tk.Text(display_frame, width=80, height=20)
hotel_textbox.pack()

# Search button
search_button = tk.Button(root, text=texts[current_language]['search_hotels'], command=fetch_hotels)
search_button.grid(row=7, column=0, columnspan=3, padx=10, pady=10)

# Info button
info_button = tk.Button(root, text=texts[current_language]['info'], command=open_wikipedia)
info_button.grid(row=7, column=2, padx=10, pady=10)

# Run the GUI
root.mainloop()
