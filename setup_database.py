import sqlite3
import pandas as pd
import os

DB_NAME = "shop.db"
IMPORT_FOLDER = "import"

if os.path.exists(DB_NAME):
    os.remove(DB_NAME)

def create_database():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("PRAGMA foreign_keys = ON;")

    # ROLES
    cursor.execute("""
    CREATE TABLE roles (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT UNIQUE
    );
    """)

    # USERS
    cursor.execute("""
    CREATE TABLE users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        full_name TEXT,
        login TEXT UNIQUE,
        password TEXT,
        role_id INTEGER,
        FOREIGN KEY(role_id) REFERENCES roles(id)
    );
    """)

    # CATEGORIES
    cursor.execute("""
    CREATE TABLE categories (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT UNIQUE
    );
    """)

    # SUPPLIERS
    cursor.execute("""
    CREATE TABLE suppliers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT UNIQUE
    );
    """)

    # MANUFACTURERS
    cursor.execute("""
    CREATE TABLE manufacturers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT UNIQUE
    );
    """)

    # PRODUCTS
    cursor.execute("""
    CREATE TABLE products (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        article TEXT UNIQUE,
        name TEXT,
        unit TEXT,
        price REAL,
        supplier_id INTEGER,
        manufacturer_id INTEGER,
        category_id INTEGER,
        discount INTEGER,
        stock_quantity INTEGER,
        description TEXT,
        image_path TEXT,
        FOREIGN KEY(supplier_id) REFERENCES suppliers(id),
        FOREIGN KEY(manufacturer_id) REFERENCES manufacturers(id),
        FOREIGN KEY(category_id) REFERENCES categories(id)
    );
    """)

    # PICKUP POINTS
    cursor.execute("""
    CREATE TABLE pickup_points (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        postal_code TEXT,
        address TEXT
    );
    """)

    # ORDERS
    cursor.execute("""
    CREATE TABLE orders (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        order_number INTEGER,
        order_date TEXT,
        delivery_date TEXT,
        pickup_point_id INTEGER,
        user_id INTEGER,
        receive_code TEXT,
        status TEXT,
        FOREIGN KEY(pickup_point_id) REFERENCES pickup_points(id),
        FOREIGN KEY(user_id) REFERENCES users(id)
    );
    """)

    # ORDER ITEMS
    cursor.execute("""
    CREATE TABLE order_items (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        order_id INTEGER,
        product_id INTEGER,
        quantity INTEGER,
        FOREIGN KEY(order_id) REFERENCES orders(id),
        FOREIGN KEY(product_id) REFERENCES products(id)
    );
    """)

    # Заполнение ролей
    roles = ["Администратор", "Менеджер", "Авторизированный клиент"]
    for role in roles:
        cursor.execute("INSERT INTO roles(name) VALUES(?)", (role,))

    conn.commit()
    conn.close()
    print("БД создана.")


def import_users():
    df = pd.read_excel(os.path.join(IMPORT_FOLDER, "user_import.xlsx"))

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    for _, row in df.iterrows():
        role_name = row["Роль сотрудника"]

        cursor.execute("SELECT id FROM roles WHERE name=?", (role_name,))
        role_id = cursor.fetchone()[0]

        cursor.execute("""
        INSERT INTO users(full_name, login, password, role_id)
        VALUES (?, ?, ?, ?)
        """, (
            row["ФИО"],
            row["Логин"],
            row["Пароль"],
            role_id
        ))

    conn.commit()
    conn.close()
    print("Пользователи импортированы.")


def import_products():
    df = pd.read_excel(os.path.join(IMPORT_FOLDER, "Tovar.xlsx"))

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    for _, row in df.iterrows():

        # категория
        cursor.execute("INSERT OR IGNORE INTO categories(name) VALUES(?)", (row["Категория товара"],))
        cursor.execute("SELECT id FROM categories WHERE name=?", (row["Категория товара"],))
        category_id = cursor.fetchone()[0]

        # поставщик
        cursor.execute("INSERT OR IGNORE INTO suppliers(name) VALUES(?)", (row["Поставщик"],))
        cursor.execute("SELECT id FROM suppliers WHERE name=?", (row["Поставщик"],))
        supplier_id = cursor.fetchone()[0]

        # производитель
        cursor.execute("INSERT OR IGNORE INTO manufacturers(name) VALUES(?)", (row["Производитель"],))
        cursor.execute("SELECT id FROM manufacturers WHERE name=?", (row["Производитель"],))
        manufacturer_id = cursor.fetchone()[0]

        cursor.execute("""
        INSERT INTO products(
            article, name, unit, price,
            supplier_id, manufacturer_id, category_id,
            discount, stock_quantity, description, image_path
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            row["Артикул"],
            row["Наименование товара"],
            row["Единица измерения"],
            row["Цена"],
            supplier_id,
            manufacturer_id,
            category_id,
            row["Действующая скидка"],
            row["Кол-во на складе"],
            row["Описание товара"],
            row["Фото"]
        ))

    conn.commit()
    conn.close()
    print("Товары импортированы.")

def import_pickup_points():
    df = pd.read_excel(os.path.join(IMPORT_FOLDER, "Пункты выдачи_import.xlsx"), header=None)

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    for _, row in df.iterrows():
        full_address = row[0]
        parts = full_address.split(",", 1)

        postal_code = parts[0].strip()
        address = parts[1].strip() if len(parts) > 1 else ""

        cursor.execute("""
        INSERT INTO pickup_points(postal_code, address)
        VALUES (?, ?)
        """, (postal_code, address))

    conn.commit()
    conn.close()
    print("Пункты выдачи импортированы.")

def convert_date(value):
    if pd.isna(value):
        return None
    try:
        return pd.to_datetime(value).strftime("%Y-%m-%d")
    except:
        return str(value)

def import_orders():
    df = pd.read_excel(os.path.join(IMPORT_FOLDER, "Заказ_import.xlsx"))

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    for _, row in df.iterrows():

        # пользователь
        cursor.execute("SELECT id FROM users WHERE full_name=?", (row["ФИО авторизированного клиента"],))
        user = cursor.fetchone()
        if not user:
            continue
        user_id = user[0]

        order_date = convert_date(row["Дата заказа"])
        delivery_date = convert_date(row["Дата доставки"])

        cursor.execute("""
        INSERT INTO orders(
            order_number, order_date, delivery_date,
            pickup_point_id, user_id, receive_code, status
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            row["Номер заказа"],
            order_date,
            delivery_date,
            row["Адрес пункта выдачи"],
            user_id,
            str(row["Код для получения"]),
            row["Статус заказа"]
        ))

        order_id = cursor.lastrowid

        # разбор состава заказа
        items = str(row["Артикул заказа"]).split(",")
        for i in range(0, len(items), 2):
            article = items[i].strip()
            quantity = int(items[i + 1])

            cursor.execute("SELECT id FROM products WHERE article=?", (article,))
            product = cursor.fetchone()
            if not product:
                continue
            product_id = product[0]

            cursor.execute("""
            INSERT INTO order_items(order_id, product_id, quantity)
            VALUES (?, ?, ?)
            """, (order_id, product_id, quantity))

    conn.commit()
    conn.close()
    print("Заказы импортированы.")

if __name__ == "__main__":
    create_database()
    import_users()
    import_products()
    import_pickup_points()
    import_orders()
    print("ВСЕ ДАННЫЕ УСПЕШНО ЗАГРУЖЕНЫ.")