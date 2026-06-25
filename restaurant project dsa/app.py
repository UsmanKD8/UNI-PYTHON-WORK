from flask import Flask, render_template, request, jsonify, redirect, url_for, session
from menu import Menu
from orders import OrderQueue, UndoStack
from billing import Billing
import datetime
import secrets

app = Flask(__name__)
app.secret_key = secrets.token_hex(32)

menu = Menu()
orders = OrderQueue()
undo = UndoStack()
billing_system = {}
theme_preferences = {}

users_db = {
    "owner@pos.com": {"password": "admin123", "role": "owner", "name": "Admin Owner"},
    "customer@pos.com": {"password": "user123", "role": "customer", "name": "Regular Customer"},
    "staff@pos.com": {"password": "staff123", "role": "staff", "name": "Kitchen Staff"},
    "test@pos.com": {"password": "test123", "role": "customer", "name": "Test User"}
}

weekly_schedule = {day: [] for day in ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]}

sales_analytics = {
    "total_revenue": 0,
    "total_orders_processed": 0,
    "popular_items": {}
}

# ============ AUTH ============

@app.route('/')
def login_page():
    if 'user_email' in session:
        return redirect(url_for('dashboard', role=session['role']))
    return render_template('login.html')

@app.route('/signup-page')
def signup_page():
    if 'user_email' in session:
        return redirect(url_for('dashboard', role=session['role']))
    return render_template('signup.html')

@app.route('/auth', methods=['POST'])
def authenticate():
    email = request.form.get('email', '').strip()
    password = request.form.get('password', '').strip()
    if email in users_db and users_db[email]['password'] == password:
        session['user_email'] = email
        session['role'] = users_db[email]['role']
        session['name'] = users_db[email]['name']
        if email not in billing_system:
            billing_system[email] = Billing()
        return jsonify({"status": "success", "role": users_db[email]['role'],
                        "message": f"Welcome {users_db[email]['name']}!"})
    return jsonify({"status": "error", "message": "Invalid Email or Password!"})

@app.route('/register', methods=['POST'])
def register_user():
    email = request.form.get('email', '').strip()
    password = request.form.get('password', '').strip()
    role = request.form.get('role', 'customer').strip()
    if not email or not password:
        return jsonify({"status": "error", "message": "Email and password required!"})
    if len(password) < 6:
        return jsonify({"status": "error", "message": "Password must be at least 6 characters!"})
    if email in users_db:
        return jsonify({"status": "error", "message": "User already exists!"})
    users_db[email] = {"password": password, "role": role, "name": email.split('@')[0].title()}
    return jsonify({"status": "success", "message": "Account created! Please login."})

@app.route('/logout')
def logout():
    email = session.get('user_email')
    if email in billing_system:
        billing_system[email].clear()
    session.clear()
    return redirect(url_for('login_page'))

# ============ THEME ============

@app.route('/set-theme', methods=['POST'])
def set_theme():
    if 'user_email' not in session:
        return jsonify({"status": "error"}), 401
    theme = request.form.get('theme', 'dark')
    theme_preferences[session['user_email']] = theme
    return jsonify({"status": "success", "theme": theme})

@app.route('/get-theme')
def get_theme():
    if 'user_email' not in session:
        return jsonify({"theme": "dark"})
    return jsonify({"theme": theme_preferences.get(session['user_email'], "dark")})

# ============ OWNER ============

@app.route('/owner')
def owner_dashboard():
    if 'user_email' not in session or session.get('role') != 'owner':
        return redirect(url_for('login_page'))
    menu.load_daily_menu()
    current_day = datetime.datetime.now().strftime("%A")
    email = session['user_email']
    if email not in billing_system:
        billing_system[email] = Billing()
    return render_template('owner.html',
                           user_name=session.get('name', 'Owner'),
                           current_day=current_day,
                           all_menu_items=menu.get_all_items(),
                           menu_items=menu.display(),
                           weekly_schedule=weekly_schedule,
                           pending_orders=orders.get_all_orders(),
                           total_bill=billing_system[email].total(),
                           analytics=sales_analytics)

@app.route('/schedule-menu', methods=['POST'])
def schedule_menu():
    if 'user_email' not in session or session.get('role') != 'owner':
        return jsonify({"status": "error", "message": "Unauthorized!"})
    day = request.form.get('day', '').strip()
    items = request.form.getlist('items[]')
    if day not in weekly_schedule:
        return jsonify({"status": "error", "message": "Invalid day!"})
    weekly_schedule[day] = items
    return jsonify({"status": "success", "message": f"✅ Menu scheduled for {day}!"})

@app.route('/get-schedule')
def get_schedule():
    if 'user_email' not in session or session.get('role') != 'owner':
        return jsonify({"status": "error"}), 401
    return jsonify({"schedule": weekly_schedule})

# ============ STAFF ============

@app.route('/staff')
def staff_terminal():
    if 'user_email' not in session or session.get('role') != 'staff':
        return redirect(url_for('login_page'))
    pending_orders = orders.get_all_orders()
    return render_template('staff.html',
                           user_name=session.get('name', 'Staff'),
                           active_orders=pending_orders[:3],
                           pending_count=len(pending_orders))

@app.route('/update-order-status', methods=['POST'])
def update_order_status():
    if 'user_email' not in session:
        return jsonify({"status": "error"}), 401
    order_id = request.form.get('order_id')
    order_status = request.form.get('status')
    return jsonify({"status": "success", "message": f"Order #{order_id} is {order_status}", "notification": True})

# ============ CUSTOMER ============

@app.route('/dashboard/<role>')
def dashboard(role):
    if 'user_email' not in session:
        return redirect(url_for('login_page'))
    if role != session.get('role'):
        return redirect(url_for('dashboard', role=session.get('role')))
    if role == 'owner':
        return redirect(url_for('owner_dashboard'))
    if role == 'staff':
        return redirect(url_for('staff_terminal'))
    menu.load_daily_menu()
    current_day = datetime.datetime.now().strftime("%A")
    email = session['user_email']
    user_billing = billing_system.get(email, Billing())
    billing_system[email] = user_billing
    return render_template('index.html',
                           role=role,
                           user_name=session.get('name', 'User'),
                           current_day=current_day,
                           menu_items=menu.display(),
                           pending_orders=orders.get_all_orders(),
                           total_bill=user_billing.total(),
                           analytics=sales_analytics)

# ============ ORDERS ============

@app.route('/order', methods=['POST'])
def order_food():
    if 'user_email' not in session:
        return jsonify({"status": "error", "message": "Please login first!"})
    item_name = request.form.get('item_name', '').strip()
    if not item_name:
        return jsonify({"status": "error", "message": "Please select an item!"})
    price = menu.search(item_name)
    if price:
        new_order = orders.add_order(item_name)
        email = session['user_email']
        if email not in billing_system:
            billing_system[email] = Billing()
        billing_system[email].add(price)
        return jsonify({"status": "success", "message": f"✅ {item_name} added!",
                        "order": new_order, "notification": True})
    return jsonify({"status": "error", "message": "❌ Item not found!"})

@app.route('/kitchen-heartbeat')
def kitchen_heartbeat():
    if 'user_email' not in session:
        return jsonify({"status": "error"}), 401
    completed_list = orders.check_and_auto_complete()
    for item in completed_list:
        sales_analytics["total_orders_processed"] += 1
        price = menu.search(item) or 0
        sales_analytics["total_revenue"] += price
        sales_analytics["popular_items"][item] = sales_analytics["popular_items"].get(item, 0) + 1
    email = session['user_email']
    user_billing = billing_system.get(email, Billing())
    return jsonify({
        "status": "success",
        "completed": completed_list,
        "pending_count": len(orders.get_all_orders()),
        "pending_list": orders.get_all_orders(),
        "total_bill": user_billing.total(),
        "analytics": sales_analytics,
        "notification": len(completed_list) > 0
    })

@app.route('/delete', methods=['POST'])
def delete_item():
    if 'user_email' not in session or session.get('role') != 'owner':
        return jsonify({"status": "error", "message": "Unauthorized!"})
    item_name = request.form.get('item_name', '').strip()
    if not item_name:
        return jsonify({"status": "error", "message": "Please enter item name!"})
    removed = menu.remove(item_name)
    if removed:
        undo.push(removed)
        return jsonify({"status": "success", "message": f"✅ {item_name} removed."})
    return jsonify({"status": "error", "message": f"❌ {item_name} not found!"})

@app.route('/undo', methods=['POST'])
def undo_delete():
    if 'user_email' not in session or session.get('role') != 'owner':
        return jsonify({"status": "error", "message": "Unauthorized!"})
    item = undo.undo()
    if item:
        menu.add_item(item[0], item[1])
        return jsonify({"status": "success", "message": f"✅ Restored {item[0]}."})
    return jsonify({"status": "error", "message": "❌ Nothing to undo!"})

@app.route('/clear-bill', methods=['POST'])
def clear_bill():
    if 'user_email' not in session:
        return jsonify({"status": "error", "message": "Please login first!"})
    email = session['user_email']
    if email in billing_system:
        billing_system[email].clear()
    return jsonify({"status": "success", "message": "✅ Cart cleared!"})

# ============ ERRORS ============

@app.errorhandler(404)
def not_found(error):
    return redirect(url_for('login_page'))

@app.errorhandler(500)
def server_error(error):
    return jsonify({"status": "error", "message": "Server error!"}), 500

if __name__ == '__main__':
    app.run(debug=True, host='127.0.0.1', port=5000)