class Billing:
    """Billing system for managing cart and total calculation"""
    
    def __init__(self):
        self.items = []  # List of prices added to cart
        self.tax_rate = 0.05  # 5% tax rate

    def add(self, price):
        """Add item price to bill"""
        if price and price > 0:
            self.items.append(float(price))
            return True
        return False

    def total(self):
        """Calculate total bill amount"""
        return round(sum(self.items), 2)

    def total_with_tax(self):
        """Calculate total with tax included"""
        subtotal = self.total()
        tax = round(subtotal * self.tax_rate, 2)
        return round(subtotal + tax, 2)

    def get_tax(self):
        """Get tax amount on current bill"""
        return round(self.total() * self.tax_rate, 2)

    def get_subtotal(self):
        """Get subtotal without tax"""
        return self.total()

    def item_count(self):
        """Get number of items in cart"""
        return len(self.items)

    def clear(self):
        """Clear entire bill/cart"""
        self.items.clear()

    def get_items(self):
        """Get list of all item prices"""
        return self.items.copy()

    def remove_last_item(self):
        """Remove last added item from bill"""
        if self.items:
            removed_price = self.items.pop()
            return removed_price
        return None

    def is_empty(self):
        """Check if cart is empty"""
        return len(self.items) == 0

    def set_tax_rate(self, rate):
        """Set custom tax rate (0.05 = 5%)"""
        if 0 <= rate <= 1:
            self.tax_rate = rate
            return True
        return False