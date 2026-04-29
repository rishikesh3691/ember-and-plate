# 🍽️ Ember & Plate — Online Food Ordering System

A complete, production-ready food ordering web app built with Django.

---

## ⚡ Quick Start (5 minutes)

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Run migrations

```bash
python manage.py migrate
```

### 3. Seed the database with sample data

```bash
python manage.py seed_data
```

This creates:
- ✅ **Admin user:** `admin` / `admin123`
- ✅ **Demo user:** `demo` / `demo123`
- ✅ 6 categories + 16 menu items ready to order

### 4. Start the server

```bash
python manage.py runserver
```

Open **http://127.0.0.1:8000** in your browser. That's it!

---

## 🔑 Default Accounts

| Role  | Username | Password |
|-------|----------|----------|
| Admin | `admin`  | `admin123` |
| Demo  | `demo`   | `demo123`  |

**Admin panel:** http://127.0.0.1:8000/admin/

---

## 📁 Project Structure

```
foodorder/
├── manage.py
├── requirements.txt
├── db.sqlite3               ← created after migrate
├── media/                   ← uploaded images
│   └── menu_items/
├── foodorder/               ← Django project settings
│   ├── settings.py
│   └── urls.py
└── restaurant/              ← Main app
    ├── models.py            ← MenuItem, Category, Order, OrderItem
    ├── views.py             ← All view logic (no forms.py)
    ├── urls.py
    ├── admin.py
    ├── management/
    │   └── commands/
    │       └── seed_data.py ← Sample data seeder
    └── templates/
        └── restaurant/
            ├── base.html         ← Layout, nav, CSS design system
            ├── index.html        ← Landing page
            ├── menu.html         ← Menu browser with category filter
            ├── login.html
            ├── signup.html
            ├── cart.html         ← Cart with live JS updates
            ├── checkout.html     ← Delivery form + order summary
            ├── order_confirm.html← Post-order confirmation
            ├── order_history.html← All past orders
            └── order_detail.html ← Single order with progress tracker
```

---

## 🛠️ Key Design Decisions

- **No forms.py** — All validation is handled directly in views with `request.POST.get(...)` and manual checks.
- **Session-based cart** — Cart lives in `request.session['cart']` as `{item_id: qty}`, so no login required to browse/add.
- **Atomic order creation** — `django.db.transaction.atomic()` ensures orders and order items are saved together or not at all.
- **Price snapshot** — `OrderItem.unit_price` stores the price at order time so historical orders are never affected by price changes.
- **Pure vanilla JS** — No npm, no build step. All interactivity uses `fetch()` and direct DOM manipulation.

---

## ➕ Adding Menu Items via Admin

1. Go to http://127.0.0.1:8000/admin/
2. Log in as `admin` / `admin123`
3. Click **Menu items → Add Menu Item**
4. Fill in name, description, price, category — optionally upload an image
5. Save and visit the menu page to see it live

---

## 🎨 UI Features

- Dark, warm colour palette (charcoal + amber accent)
- Playfair Display + DM Sans typography pairing
- Sticky nav with live cart count badge
- Animated hero section with staggered fade-ups
- Menu cards with hover lift effects
- Live quantity steppers — update cart without page reload
- Order progress tracker on order detail page
- Fully responsive layout

---

## 🔧 Customisation Tips

- **Change colour scheme** — edit CSS variables in `base.html` (`:root { --accent: ... }`)
- **Add delivery fee** — modify `checkout` view to add a fixed fee to `total`
- **Email confirmations** — add `send_mail()` in the `checkout` view after order creation
- **Online payment** — integrate Stripe by adding a payment intent step before saving the order
- **Real images** — upload via admin or set `image` field on `MenuItem` programmatically
