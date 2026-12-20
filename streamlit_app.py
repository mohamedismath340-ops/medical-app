medicines = {
    "m001": {"name": "Paracetamol", "price": 10.50, "stock": 90},
    "m002": {"name": "Amoxicillin", "price": 45.00, "stock": 50},
    "m003": {"name": "Azithromycin", "price": 120.00, "stock": 30},
}

while True:
  print("\n--- மெடிக்கல் ஷாப் மெனு ---")
  print("1. மருந்துகளைப் பார்க்க")
  print("2. பில் போட")
  print("3. புதிய மருந்து சேர்க்க")
  print("4. வெளியேற")

  choice = input("உங்கள் விருப்பத்தைத் தேர்ந்தெடுக்கவும் (1-4): ").strip()

  if choice == "1":
    print("\nஉள்ள மருந்துகளின் பட்டியல்:")
    for code, info in medicines.items():
      print(
          f"{code} | {info['name']} | ₹{info['price']} | Stock: {info['stock']}"
      )

  elif choice == "2":
    code = input("Enter medicine code to bill: ").strip()
    if code in medicines:
      qty = int(input("Enter quantity: "))
      if medicines[code]["stock"] >= qty:
        total = medicines[code]["price"] * qty
        medicines[code]["stock"] -= qty
        print(f"Bill Amount: ₹{total:.2f}")
        print(f"Remaining Stock: {medicines[code]['stock']}")
      else:
        print("Stock not available!")
    else:
      print("Medicine not found!")

  elif choice == "3":
    code = input("புதிய மருந்து கோடு (எ.கா. m004): ").strip()
    if code in medicines:
      print("இந்த கோடு ஏற்கனவே உள்ளது!")
    else:
      name = input("மருந்து பெயர்: ").strip()
      price = float(input("விலை (₹): "))
      stock = int(input("ஸ்டாக் எண்ணிக்கை: "))
      medicines[code] = {"name": name, "price": price, "stock": stock}
      print(f"{name} வெற்றிகரமாகச் சேர்க்கப்பட்டது!")

  elif choice == "4":
    print("நன்றி!")
    break

  else:
    print("தவறான தேர்வு, மீண்டும் முயற்சிக்கவும்.")
