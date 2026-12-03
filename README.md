# Craft360 — Resin Art Studio

Flask storefront for handmade resin gifts: jewelry, keychains, home décor, and wedding pieces. Customers browse the catalog, add items to a session cart, check out with city-based shipping in Pakistan, and place orders through JazzCash or Easypaisa. Admins manage products and orders from a protected dashboard.

Storefront brand name in the UI is **Craft360**. This repository is [resin-art-studio](https://github.com/Muhammad-aoun-4689/resin-art-studio).

## Features

- Home page with featured products
- Product catalog grouped by category, with detail pages and related items
- Session cart with quantity limits based on stock
- Checkout with customer details, special instructions, and per-city shipping
- JazzCash and Easypaisa payment options (currently simulated redirects)
- PDF invoice download after an order
- Admin login, dashboard (orders, revenue, low stock), order detail, and product create/upload
- SQLite database with Flask-Migrate
- Compiled Tailwind CSS served from `dist/output.css`

## Tech stack

| Layer | Choice |
| --- | --- |
| Backend | Python, Flask 3 |
| Database | SQLite via Flask-SQLAlchemy |
| Migrations | Flask-Migrate (Alembic) |
| Templates | Jinja2 in `src/templates` |
| Styles | Tailwind CSS (prebuilt `dist/output.css`) |
| Mail | Flask-Mail (Gmail SMTP) |
| Invoices | ReportLab |

## Project layout

```text
app.py                 # Application, models, and routes
extensions.py          # SQLAlchemy instance
setup_db.py            # Create tables, admin user, sample catalog
add_products.py        # Seed catalog from upload images
run_local.py           # Optional local font download + start server
start_local.bat        # Windows helper for the venv + run_local.py
requirements.txt
src/templates/         # Store and admin HTML
src/input.css          # Tailwind source
dist/output.css        # Built CSS used by the app
static/assets/         # Brand and hero images
static/uploads/        # Product photos and generated invoices
instance/              # Local SQLite file (not committed)
migrations/            # Alembic history
```

## Prerequisites

- Python 3.11+ (3.13 is fine)
- pip
- A Gmail account only if you want order/email sending (optional for local browsing)

## Quick start

```bash
git clone https://github.com/Muhammad-aoun-4689/resin-art-studio.git
cd resin-art-studio
python -m venv resin-venv
```

Activate the virtualenv:

- Windows (PowerShell): `.\resin-venv\Scripts\Activate.ps1`
- Windows (CMD): `resin-venv\Scripts\activate.bat`
- macOS / Linux: `source resin-venv/bin/activate`

```bash
pip install -r requirements.txt
```

Create a `.env` file in the project root (see below), then initialize data and run:

```bash
python setup_db.py
python app.py
```

Open [http://localhost:5000](http://localhost:5000).

On Windows you can also run `start_local.bat`, which activates `resin-venv` and starts `run_local.py` (downloads Google Fonts locally, then runs `app.py`).

## Environment variables

Copy this into `.env` and replace placeholders. Do not commit `.env`.

```env
FLASK_DEBUG=True
SECRET_KEY=change-me-to-a-long-random-string

ADMIN_USERNAME=admin
ADMIN_EMAIL=admin@example.com
ADMIN_PASSWORD=choose-a-strong-password

MAIL_USERNAME=yourgmail@gmail.com
MAIL_PASSWORD=your_app_password
MAIL_DEFAULT_SENDER=yourgmail@gmail.com

JAZZCASH_MERCHANT_ID=
JAZZCASH_PASSWORD=
JAZZCASH_INTEGRITY_SALT=
JAZZCASH_RETURN_URL=http://localhost:5000/payment-response

EASYPASA_API_KEY=
EASYPASA_MERCHANT_ID=
EASYPASA_RETURN_URL=http://localhost:5000/payment-response
```

Notes:

- Admin login at `/admin/login` uses **`ADMIN_USERNAME` and `ADMIN_PASSWORD` from `.env`**, not the hashed `User` row created by `setup_db.py`.
- `SECRET_KEY` signs the session cookie. Change it outside local development.
- Mail credentials are optional until you wire real notifications. Gmail requires an [app password](https://support.google.com/accounts/answer/185833), not your normal account password.
- JazzCash / Easypaisa keys are reserved for a live gateway. Checkout currently **simulates** those redirects.

## Database

The app uses `instance/resinart.db`. Tables are created on startup (`db.create_all()`).

| Script | Purpose |
| --- | --- |
| `python setup_db.py` | Create tables, seed an admin `User`, insert sample products |
| `python add_products.py` | Upsert products using images under `static/uploads/` (prices in PKR) |
| `flask db upgrade` | Apply Alembic migrations if you are using the `migrations/` history |

Product images live in `static/uploads/`. Uploads through the admin form are limited to 5 MB (`png`, `jpg`, `jpeg`, `gif`, `webp`).

## Store routes

| Path | Description |
| --- | --- |
| `/` | Featured products |
| `/products` | Full catalog by category |
| `/product/<id>` | Product detail |
| `/cart` | Session cart |
| `/checkout` | Delivery, city shipping, payment method |
| `/payment-success` `/payment-pending` `/payment-failed` | Payment result pages |
| `/invoice/<order_id>` | PDF invoice (admin, or the placing customer) |
| `/admin/login` | Admin sign-in |
| `/admin/dashboard` | Orders, revenue, low-stock alerts |
| `/admin/order/<order_id>` | Order detail |
| `/admin/product/add` | Create a product and upload an image |

Cart endpoints also support `?json=1` for add/remove without a full page reload.

## Shipping

Checkout adds a city rate (PKR) before the order total:

| City | Rate |
| --- | ---: |
| Karachi | 300 |
| Gujranwala | 300 |
| Hyderabad | 310 |
| Lahore | 280 |
| Rawalpindi, Faisalabad | 320 |
| Sialkot, Sargodha | 330 |
| Multan | 340 |
| Islamabad | 350 |
| Bahawalpur | 360 |
| Peshawar | 380 |
| Other | 400 |
| Quetta | 450 |

Rates are defined in `SHIPPING_RATES` in `app.py`.

## Payments

JazzCash and Easypaisa are offered on checkout. The current `/jazzcash/<order_id>` and `/easypaisa/<order_id>` routes flash a simulated redirect and do not charge a live wallet. Wire the merchant env vars and replace those handlers before production. Cash on delivery is not offered.

## Admin

1. Set `ADMIN_USERNAME` and `ADMIN_PASSWORD` in `.env`.
2. Visit `/admin/login`.
3. Use the dashboard for recent orders, monthly charts, and products under the low-stock limit (fewer than 5 units).
4. `/admin/change-password` currently reminds you to update `.env` rather than writing a new password to disk.

## Styles

Templates load `/dist/output.css`. A built file is already in the repo, so you do not need Node to run the shop.

Source is `src/input.css` (`@import "tailwindcss"`). If you change utility classes, rebuild that CSS with your Tailwind v4 toolchain and replace `dist/output.css`.

## License

MIT. See [LICENSE](LICENSE).
