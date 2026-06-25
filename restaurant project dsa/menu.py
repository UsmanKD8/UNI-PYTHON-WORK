import datetime

class Node:
    """Linked List Node"""
    def __init__(self, name, price, category="food"):
        self.name = name
        self.price = price
        self.category = category  # "food" or "drink"
        self.next = None

class Menu:
    """Menu with Food/Drinks separation (max 5 drinks)"""
    
    def __init__(self):
        self.head = None
        
        # 7-Day Rotating Menu
        self.weekly_database = {
            "Monday": [
                ("Chicken Alfredo Pasta", 1200), ("Club Sandwich", 650), ("Margherita Pizza", 1400),
                ("Chicken Manchurian", 950), ("Fried Rice", 600), ("Beef Burger", 850),
                ("Loaded Fries", 550), ("Chicken Nugget Platter", 700), ("Caesar Salad", 600),
                ("Tomato Basil Soup", 450), ("Chicken Shawarma Wrap", 400), ("Grilled Chicken Steak", 1600),
                ("Fish and Chips", 1300), ("Molten Lava Cake", 750)
            ],
            "Tuesday": [
                ("Beef Steak", 1800), ("Chicken Cheese Burger", 750), ("Pepperoni Pizza", 1500),
                ("Kung Pao Chicken", 1100), ("Chow Mein", 700), ("Zinger Burger", 650),
                ("Cheese Fries", 600), ("Onion Rings", 350), ("Greek Salad", 650),
                ("Corn Soup", 450), ("Beef Shawarma", 500), ("Tarragon Chicken", 1550),
                ("Fried Prawns", 1600), ("Brownie with Ice Cream", 550)
            ],
            "Wednesday": [
                ("White Sauce Pasta", 1150), ("Subway Sandwich", 800), ("BBQ Chicken Pizza", 1550),
                ("Black Pepper Chicken", 1050), ("Egg Fried Rice", 650), ("Mushroom Burger", 900),
                ("Masala Fries", 400), ("Garlic Bread", 400), ("Russian Salad", 550),
                ("Mushroom Soup", 500), ("Chicken Paratha Roll", 350), ("Moroccan Chicken", 1650),
                ("Fish Tikka", 1400), ("New York Cheesecake", 850)
            ],
            "Thursday": [
                ("Fajita Pizza", 1450), ("Crispy Chicken Strip", 800), ("Jalapeno Burger", 800),
                ("Beef Chili Dry", 1250), ("Garlic Rice", 600), ("Panini Sandwich", 750),
                ("Pizza Fries", 750), ("Chicken Wings", 650), ("Chef Salad", 700),
                ("Hot and Sour Soup", 480), ("Malai Boti Roll", 400), ("Mushroom Steak", 1750),
                ("Grilled Prawns", 1800), ("Apple Pie", 600)
            ],
            "Friday": [
                ("Lasagna", 1300), ("Smoked Salmon Sandwich", 1400), ("Tex-Mex Pizza", 1600),
                ("Sweet and Sour Chicken", 1100), ("Singaporean Rice", 1150), ("Double Patty Burger", 1100),
                ("BBQ Fries", 600), ("Mozzarella Sticks", 650), ("Avocado Salad", 900),
                ("Seafood Chowder", 650), ("Kabab Roll", 450), ("Penny Pasta", 950),
                ("Fish Cracker Platter", 800), ("Tiramisu", 800)
            ],
            "Saturday": [
                ("Mac and Cheese", 1100), ("Turkey Sandwich", 950), ("Four Cheese Pizza", 1650),
                ("Szechuan Chicken", 1150), ("Vegetable Rice", 550), ("Crunchy Zinger", 700),
                ("Sweet Potato Fries", 500), ("Potato Skins", 450), ("Fruit Salad", 500),
                ("Clear Chicken Soup", 400), ("Mayo Garlic Roll", 380), ("BBQ Ribs", 2200),
                ("Finger Fish", 1350), ("Red Velvet Cake", 700)
            ],
            "Sunday": [
                ("Spaghetti Carbonara", 1250), ("Club Max Sandwich", 850), ("Supreme Meat Pizza", 1700),
                ("Thai Green Curry", 1300), ("Jasmine Rice", 700), ("Monster Beef Burger", 1300),
                ("Ultimate Nachos", 850), ("Calamari Rings", 950), ("Mediterranean Salad", 750),
                ("Lentil Soup", 400), ("Bihari Boti Roll", 450), ("Ribeye Steak", 2400),
                ("Prawn Tempura", 1700), ("Waffles with Nutella", 650)
            ]
        }
        
        # Drinks (Max 5 per menu)
        self.drink_options = [
            ("Mineral Water", 150), ("Coca Cola", 200), ("Sprite", 200),
            ("Mango Shake", 300), ("Cold Coffee", 450)
        ]
        
        self.load_daily_menu()

    def load_daily_menu(self):
        """Load today's menu into linked list"""
        self.head = None
        current_day = datetime.datetime.now().strftime("%A")
        
        daily_items = self.weekly_database.get(current_day, self.weekly_database["Monday"])
        
        # Add food items
        for name, price in daily_items:
            self.add_item(name, price, "food")
        
        # Add drinks (max 5)
        for name, price in self.drink_options[:5]:
            self.add_item(name, price, "drink")

    def add_item(self, name, price, category="food"):
        """Add item to beginning of linked list"""
        new_node = Node(name, price, category)
        new_node.next = self.head
        self.head = new_node

    def display(self):
        """Return all items grouped by category"""
        temp = self.head
        food_list = []
        drink_list = []
        
        while temp:
            item = {"name": temp.name, "price": temp.price, "category": temp.category}
            if temp.category == "drink":
                drink_list.append(item)
            else:
                food_list.append(item)
            temp = temp.next
        
        return {"food": food_list, "drinks": drink_list}

    def get_all_items(self):
        """Get all items as simple list for admin"""
        temp = self.head
        items_list = []
        while temp:
            items_list.append({"name": temp.name, "price": temp.price, "category": temp.category})
            temp = temp.next
        return items_list

    def search(self, name):
        """Search for item by name and return price"""
        if not name:
            return None
        
        temp = self.head
        while temp:
            if temp.name.lower() == name.lower():
                return temp.price
            temp = temp.next
        return None

    def remove(self, name):
        """Remove item from menu"""
        if not name:
            return None
        
        temp = self.head
        previous = None
        
        while temp:
            if temp.name.lower() == name.lower():
                deleted = (temp.name, temp.price, temp.category)
                if previous:
                    previous.next = temp.next
                else:
                    self.head = temp.next
                return deleted
            previous = temp
            temp = temp.next
        
        return None

    def get_menu_size(self):
        """Get total items in menu"""
        count = 0
        temp = self.head
        while temp:
            count += 1
            temp = temp.next
        return count