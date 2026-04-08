import os
import csv


def get_csv_files(root_folder):
    csv_files = []
    
    for foldername, subfolders, filenames in os.walk(root_folder):
        for filename in filenames:
            if filename.lower().endswith(".csv"):
                full_path = os.path.join(foldername, filename)
                csv_files.append(full_path)

    return csv_files


class Price:
    def __init__(self, product_number, up_to_quantity, price, filename):
        self.product_number = product_number
        self.up_to_quantity = up_to_quantity
        self.price = price
        self.filename = filename
    
    def calculate_net_price(self):
        vat_rate = 19
        vat_decimal = vat_rate / 100
        net_price = round(float(self.price.replace(",", ".")) / (1 + vat_decimal), 2)
        return net_price
    
    def get_net_price_formatted(self):
        net_price = self.calculate_net_price()
        return f"{self.calculate_net_price():.2f}".replace(".", ",")

    def __repr__(self):
        basename = os.path.basename(self.filename)
        net_price = self.get_net_price_formatted()
        return f"{basename} | {self.product_number} | {self.price} | ({net_price} net) | {self.up_to_quantity}"


def get_prices():
    prices = []
    csv_files = get_csv_files("files")
    for csv_file in csv_files:
        try:
            with open(csv_file, newline = "", encoding = "utf-8") as f:
                reader = csv.DictReader(f, delimiter = ";")

                for row_number, row in enumerate(reader, start = 1):
                    price = Price(
                        product_number = row["ProductNumber"],
                        up_to_quantity = row["Staffel bis"],
                        price = row["Price"],
                        filename = csv_file
                    )
                    prices.append(price)
        except Exception as e:
            print(f"Error reading {csv_file}: {e}")

    return prices

def get_prices_with_filename(filename):
    prices = get_prices()
    if len(filename) == 0:
        return prices
    else:
        new_prices = []
        for price in prices:
            if os.path.basename(price.filename) == filename:
                new_prices.append(price)
        return new_prices

def get_filtered_prices(search, filename, product_number):
    prices = get_prices_with_filename(filename)
    if len(product_number) > 0:
        new_prices = []
        for price in prices:
            if price.product_number == product_number:
                new_prices.append(price)
        prices = new_prices
    
    if search is None or search == "" or search == "*":
        return prices

    filtered_prices = []
    for price in prices:
        if price.price == search or price.get_net_price_formatted() == search:
            filtered_prices.append(price)
    return filtered_prices

def print_header():
    print(f"Filename | Product Number | Price | Net Price | Up To Quantity")

def print_prices(prices):
    if not prices or len(prices) == 0:
        print("No prices found")
        return

    print_header()
    for price in prices:
        print(price)


filename = ""
product_number = ""

while True:
    print("Commands: ")
    print("- <price> to search")
    print("- filename to search only specific file")
    print("- product_number to search only specific product number")
    print("- exit to quit")
    search_input = input("Enter command: ")

    cmd = search_input.lower()
    if cmd == "exit":
        break
    elif cmd == "filename":
        new_filename = input("Enter filename: ")
        if os.path.exists(filename):
            filename = new_filename
            print(f"Prices will be shown only from file: {filename}")
        else:
            print("Filename does not exist")
    elif cmd == "product_number":
        product_number = input("Enter product number: ")
        print(f"Prices will be shown only for product number: {product_number}")
    elif cmd == "*":
        print_prices(get_filtered_prices("*", filename, product_number))
    else:
        print_prices(get_filtered_prices(cmd, filename, product_number))
