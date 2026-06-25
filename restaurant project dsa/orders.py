from collections import deque
import time

class OrderQueue:
    """FIFO Queue for order management with auto-completion after 30 seconds"""
    
    def __init__(self):
        self.orders = deque()  # Queue: {"id": 1, "item": "Pizza", "timestamp": 1234567890.5}
        self.order_counter = 0

    def add_order(self, item):
        """Add new order to queue"""
        if not item or not item.strip():
            return None
        
        self.order_counter += 1
        order_data = {
            "id": self.order_counter,
            "item": item.strip(),
            "timestamp": time.time()  # Current epoch timestamp for 30-second auto-completion
        }
        self.orders.append(order_data)
        return order_data

    def check_and_auto_complete(self):
        """
        Auto-complete orders that are 30+ seconds old.
        Returns list of completed order items.
        """
        completed_orders = []
        current_time = time.time()
        
        # Check orders from front of queue (oldest first)
        while self.orders and (current_time - self.orders[0]["timestamp"] >= 30):
            ready_order = self.orders.popleft()  # Remove from queue
            completed_orders.append(ready_order["item"])
        
        return completed_orders

    def get_all_orders(self):
        """Get all pending orders as list"""
        return list(self.orders)

    def get_order_count(self):
        """Get total pending orders count"""
        return len(self.orders)

    def clear_all(self):
        """Clear all pending orders (admin function)"""
        self.orders.clear()

    def get_oldest_order_time(self):
        """Get time in seconds for oldest order"""
        if self.orders:
            return time.time() - self.orders[0]["timestamp"]
        return 0


class Stack:
    """Stack for undo functionality (LIFO)"""
    
    def __init__(self):
        self.stack = []

    def push(self, item):
        """Add item to stack (when item is deleted)"""
        if item:
            self.stack.append(item)

    def pop(self):
        """Remove and return top item"""
        if self.stack:
            return self.stack.pop()
        return None

    def undo(self):
        """Alias for pop - undo last action"""
        return self.pop()

    def peek(self):
        """View top item without removing"""
        if self.stack:
            return self.stack[-1]
        return None

    def is_empty(self):
        """Check if stack is empty"""
        return len(self.stack) == 0

    def size(self):
        """Get stack size"""
        return len(self.stack)

    def clear(self):
        """Clear all items in stack"""
        self.stack.clear()