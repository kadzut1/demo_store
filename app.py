import sys
import sqlite3
import os
from datetime import datetime

from PyQt6.QtWidgets import *
from PyQt6.QtGui import QPixmap, QFont, QIcon, QColor, QPalette
from PyQt6.QtCore import Qt, QSize, QTimer

DB_NAME = "shop.db"
IMAGE_FOLDER = "import"  # Папка с изображениями

def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def authenticate(login, password):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT users.id, users.full_name, roles.name as role
        FROM users
        JOIN roles ON users.role_id = roles.id
        WHERE login=? AND password=?
    """, (login, password))
    user = cursor.fetchone()
    conn.close()
    return user

MODERN_STYLE = """
/* Главное окно */
QMainWindow, QDialog, QWidget {
    background-color: #f5f5f7;
    font-family: 'Segoe UI', Arial, sans-serif;
}

QLabel {
    color: #2c3e50;
    font-size: 13px;
}

/* Заголовки */
QLabel[heading="true"] {
    font-size: 24px;
    font-weight: bold;
    color: #1a237e;
    padding: 10px;
}

/* Поля ввода */
QLineEdit, QTextEdit, QComboBox, QSpinBox, QDoubleSpinBox {
    background-color: white;
    border: 2px solid #e0e0e0;
    border-radius: 8px;
    padding: 10px;
    font-size: 13px;
    color: #2c3e50;
    selection-background-color: #3f51b5;
}

QLineEdit:focus, QTextEdit:focus, QComboBox:focus {
    border-color: #3f51b5;
    outline: none;
}

QLineEdit:hover, QTextEdit:hover, QComboBox:hover {
    border-color: #9fa8da;
}

/* Кнопки */
QPushButton {
    background-color: #3f51b5;
    color: white;
    border: none;
    border-radius: 8px;
    padding: 10px 20px;
    font-size: 13px;
    font-weight: bold;
}

QPushButton:hover {
    background-color: #5c6bc0;
}

QPushButton:pressed {
    background-color: #283593;
}

QPushButton:disabled {
    background-color: #bdbdbd;
}

/* Кнопка "Как гость" */
QPushButton#guestButton {
    background-color: #757575;
}

QPushButton#guestButton:hover {
    background-color: #9e9e9e;
}

/* Карточки товаров */
QFrame#productCard {
    background-color: white;
    border-radius: 12px;
    border: 1px solid #e0e0e0;
}

QFrame#productCard:hover {
    border-color: #3f51b5;
    box-shadow: 0 4px 12px rgba(0,0,0,0.1);
}

QLabel#productName {
    font-size: 14px;
    font-weight: bold;
    color: #1a237e;
}

QLabel#productPrice {
    font-size: 16px;
    color: #2e7d32;
    font-weight: bold;
}

QLabel#productStock {
    font-size: 13px;
    color: #666;
}

QLabel#productOldPrice {
    font-size: 12px;
    color: #c62828;
    text-decoration: line-through;
}

/* Строка поиска */
QLineEdit#searchField {
    background-color: white;
    border: 2px solid #e0e0e0;
    border-radius: 20px;
    padding: 12px 20px;
    font-size: 14px;
}

/* Таблицы */
QTableWidget {
    background-color: white;
    border: 1px solid #e0e0e0;
    border-radius: 8px;
    gridline-color: #f0f0f0;
}

QTableWidget::item {
    padding: 8px;
    border-bottom: 1px solid #f0f0f0;
}

QTableWidget::item:selected {
    background-color: #e8eaf6;
    color: #1a237e;
}

QHeaderView::section {
    background-color: #f8f9fa;
    padding: 12px;
    border: none;
    border-bottom: 2px solid #3f51b5;
    font-weight: bold;
    color: #1a237e;
}

/* Скроллбары */
QScrollBar:vertical {
    background-color: #f0f0f0;
    width: 12px;
    border-radius: 6px;
}

QScrollBar::handle:vertical {
    background-color: #bdbdbd;
    border-radius: 6px;
    min-height: 20px;
}

QScrollBar::handle:vertical:hover {
    background-color: #9e9e9e;
}

/* Сообщения */
QMessageBox {
    background-color: white;
}

QMessageBox QLabel {
    color: #2c3e50;
    font-size: 13px;
}
"""

class LoginWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Обувной магазин - Вход")
        self.setFixedSize(400, 500)
        self.setup_ui()

    def setup_ui(self):
        # Центральный виджет с градиентом
        main_layout = QVBoxLayout()
        main_layout.setSpacing(20)
        main_layout.setContentsMargins(40, 40, 40, 40)

        # Логотип
        logo_label = QLabel("👞")
        logo_label.setStyleSheet("""
            QLabel {
                font-size: 64px;
                background-color: #3f51b5;
                color: white;
                border-radius: 50px;
                padding: 20px;
                margin: 20px;
            }
        """)
        logo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(logo_label)

        # Заголовок
        title = QLabel("Добро пожаловать!")
        title.setProperty("heading", True)
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(title)

        subtitle = QLabel("Войдите в систему или продолжите как гость")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle.setStyleSheet("color: #666; margin-bottom: 20px;")
        main_layout.addWidget(subtitle)

        # Форма входа
        form_layout = QVBoxLayout()
        form_layout.setSpacing(15)

        self.login_input = QLineEdit()
        self.login_input.setPlaceholderText("Логин")
        self.login_input.setMinimumHeight(45)

        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Пароль")
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_input.setMinimumHeight(45)

        form_layout.addWidget(self.login_input)
        form_layout.addWidget(self.password_input)

        main_layout.addLayout(form_layout)

        # Кнопки
        button_layout = QVBoxLayout()
        button_layout.setSpacing(10)

        login_btn = QPushButton("Войти")
        login_btn.setMinimumHeight(45)
        login_btn.clicked.connect(self.login)

        guest_btn = QPushButton("Войти как гость")
        guest_btn.setObjectName("guestButton")
        guest_btn.setMinimumHeight(45)
        guest_btn.clicked.connect(self.guest)

        button_layout.addWidget(login_btn)
        button_layout.addWidget(guest_btn)

        main_layout.addLayout(button_layout)

        # Привязка Enter
        self.password_input.returnPressed.connect(self.login)

        self.setLayout(main_layout)

    def login(self):
        login = self.login_input.text().strip()
        password = self.password_input.text().strip()

        if not login or not password:
            QMessageBox.warning(
                self,
                "Предупреждение",
                "Пожалуйста, заполните все поля"
            )
            return

        user = authenticate(login, password)

        if user:
            self.main_window = MainWindow(user["id"], user["role"], user["full_name"])
            self.main_window.show()
            self.close()
        else:
            QMessageBox.critical(
                self,
                "Ошибка",
                "Неверный логин или пароль\n\nПроверьте введенные данные"
            )

    def guest(self):
        self.main_window = MainWindow(None, "Гость", "Гость")
        self.main_window.show()
        self.close()

class ProductCard(QFrame):
    def __init__(self, product_data, role, parent=None):
        super().__init__(parent)
        self.product_data = product_data
        self.role = role
        self.setObjectName("productCard")
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout()
        layout.setSpacing(10)
        layout.setContentsMargins(15, 15, 15, 15)

        # Изображение товара
        image_label = QLabel()
        image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        image_label.setMinimumSize(200, 150)
        image_label.setMaximumSize(200, 150)
        image_label.setStyleSheet("background-color: #f5f5f5; border-radius: 8px;")

        # Поиск изображения по ID товара
        img_path = self.find_product_image(self.product_data["id"])

        if img_path and os.path.exists(img_path):
            pixmap = QPixmap(img_path)
            if not pixmap.isNull():
                scaled_pixmap = pixmap.scaled(
                    180, 130,
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation
                )
                image_label.setPixmap(scaled_pixmap)
            else:
                image_label.setText("📷")
                image_label.setStyleSheet("font-size: 48px; color: #999;")
        else:
            # Заглушка
            image_label.setText("📷")
            image_label.setStyleSheet("font-size: 48px; color: #999;")

        layout.addWidget(image_label)

        # Название
        name_label = QLabel(self.product_data["name"])
        name_label.setObjectName("productName")
        name_label.setWordWrap(True)
        name_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(name_label)

        # Категория и производитель
        info_label = QLabel(f"{self.product_data['category']} | {self.product_data['manufacturer']}")
        info_label.setStyleSheet("color: #666; font-size: 11px;")
        info_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(info_label)

        # Цена
        price_layout = QHBoxLayout()
        price_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        discount = self.product_data["discount"] or 0

        if discount > 0:
            # Старая цена
            old_price = QLabel(f"{self.product_data['price']:.0f} ₽")
            old_price.setObjectName("productOldPrice")
            price_layout.addWidget(old_price)

            # Новая цена
            new_price_val = self.product_data["price"] * (100 - discount) / 100
            new_price = QLabel(f"{new_price_val:.0f} ₽")
            new_price.setObjectName("productPrice")
            price_layout.addWidget(new_price)
        else:
            price = QLabel(f"{self.product_data['price']:.0f} ₽")
            price.setObjectName("productPrice")
            price_layout.addWidget(price)

        layout.addLayout(price_layout)

        # Остаток
        stock_label = QLabel(f"📦 В наличии: {self.product_data['stock_quantity']} {self.product_data['unit']}")
        stock_label.setObjectName("productStock")
        stock_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(stock_label)

        # Скидка
        if discount > 0:
            discount_label = QLabel(f"🔥 Скидка {discount}%")
            discount_label.setStyleSheet("""
                QLabel {
                    background-color: #ff6b6b;
                    color: white;
                    padding: 4px;
                    border-radius: 4px;
                    font-weight: bold;
                    font-size: 11px;
                }
            """)
            discount_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            layout.addWidget(discount_label)

        self.setLayout(layout)

        # Определение цвета фона в зависимости от условий
        bg_color = "white"
        if self.product_data["stock_quantity"] == 0:
            bg_color = "#e3f2fd"  # голубой для отсутствующих
        elif discount > 15:
            bg_color = "#c8e6c9"  # зеленый для большой скидки

        self.setStyleSheet(f"""
            QFrame#productCard {{
                background-color: {bg_color};
                border: 1px solid #e0e0e0;
                border-radius: 12px;
            }}
            QFrame#productCard:hover {{
                border-color: #3f51b5;
                box-shadow: 0 4px 12px rgba(0,0,0,0.1);
            }}
        """)

        # Для администратора - двойной клик
        if self.role == "Администратор":
            self.mouseDoubleClickEvent = self.edit_product

    def find_product_image(self, product_id):
        """Поиск изображения по ID товара"""
        for ext in ['jpg', 'png', 'jpeg', 'JPG', 'PNG']:
            # Проверяем прямое совпадение с ID
            path = os.path.join(IMAGE_FOLDER, f"{product_id}.{ext}")
            if os.path.exists(path):
                return path

            # Проверяем с ведущими нулями (01.jpg, 02.jpg и т.д.)
            path = os.path.join(IMAGE_FOLDER, f"{product_id:02d}.{ext}")
            if os.path.exists(path):
                return path

        # Если не нашли, ищем в подпапках
        for root, dirs, files in os.walk(IMAGE_FOLDER):
            for file in files:
                if file.startswith(str(product_id)) and file.split('.')[-1].lower() in ['jpg', 'png', 'jpeg']:
                    return os.path.join(root, file)

        return None

    def edit_product(self, event):
        """Редактирование товара"""
        dialog = ProductEditDialog(self.product_data["id"], self)
        if dialog.exec():
            # Обновить родительский виджет
            parent = self.parent()
            while parent and not isinstance(parent, ProductsWidget):
                parent = parent.parent()
            if parent:
                parent.load_products()

class ProductsWidget(QWidget):
    def __init__(self, role, full_name):
        super().__init__()
        self.role = role
        self.full_name = full_name
        self.setup_ui()
        self.load_products()

    def setup_ui(self):
        main_layout = QVBoxLayout()
        main_layout.setSpacing(15)
        main_layout.setContentsMargins(20, 20, 20, 20)

        # Верхняя панель
        top_panel = QHBoxLayout()

        # Заголовок
        title = QLabel("Каталог товаров")
        title.setProperty("heading", True)
        top_panel.addWidget(title)

        # Информация о пользователе
        if self.full_name:
            user_info = QLabel(f"👤 {self.full_name}")
            user_info.setStyleSheet("""
                QLabel {
                    background-color: #3f51b5;
                    color: white;
                    padding: 8px 15px;
                    border-radius: 20px;
                    font-weight: bold;
                }
            """)
            top_panel.addWidget(user_info, alignment=Qt.AlignmentFlag.AlignRight)

        main_layout.addLayout(top_panel)

        # Панель поиска и фильтров (для менеджера и администратора)
        if self.role in ["Менеджер", "Администратор"]:
            filter_panel = QHBoxLayout()

            # Поиск
            self.search_input = QLineEdit()
            self.search_input.setObjectName("searchField")
            self.search_input.setPlaceholderText("🔍 Поиск по названию, категории, производителю...")
            self.search_input.textChanged.connect(self.load_products)
            filter_panel.addWidget(self.search_input)

            # Фильтр по поставщику
            self.supplier_filter = QComboBox()
            self.supplier_filter.addItem("Все поставщики")
            self.load_suppliers()
            self.supplier_filter.currentTextChanged.connect(self.load_products)
            filter_panel.addWidget(self.supplier_filter)

            # Сортировка
            self.sort_combo = QComboBox()
            self.sort_combo.addItems([
                "По названию (А-Я)",
                "По названию (Я-А)",
                "По цене (возр.)",
                "По цене (убыв.)",
                "По количеству (возр.)",
                "По количеству (убыв.)"
            ])
            self.sort_combo.currentTextChanged.connect(self.load_products)
            filter_panel.addWidget(self.sort_combo)

            main_layout.addLayout(filter_panel)

        # Кнопка добавления для администратора
        if self.role == "Администратор":
            add_btn = QPushButton("+ Добавить товар")
            add_btn.setMinimumHeight(45)
            add_btn.clicked.connect(self.add_product)
            main_layout.addWidget(add_btn)

        # Область с карточками
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setStyleSheet("border: none; background-color: transparent;")

        self.container = QWidget()
        self.container.setStyleSheet("background-color: transparent;")

        self.grid_layout = QGridLayout()
        self.grid_layout.setSpacing(15)
        self.container.setLayout(self.grid_layout)

        self.scroll_area.setWidget(self.container)
        main_layout.addWidget(self.scroll_area)

        self.setLayout(main_layout)

    def load_suppliers(self):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM suppliers ORDER BY name")
        suppliers = [row["name"] for row in cursor.fetchall()]
        conn.close()
        self.supplier_filter.addItems(suppliers)

    def load_products(self):
        # Очистка
        while self.grid_layout.count():
            item = self.grid_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        conn = get_connection()
        cursor = conn.cursor()

        query = """
            SELECT 
                p.id,
                p.article,
                p.name,
                p.price,
                p.stock_quantity,
                p.discount,
                p.unit,
                c.name as category,
                m.name as manufacturer,
                s.name as supplier
            FROM products p
            LEFT JOIN categories c ON p.category_id = c.id
            LEFT JOIN manufacturers m ON p.manufacturer_id = m.id
            LEFT JOIN suppliers s ON p.supplier_id = s.id
            WHERE 1=1
        """
        params = []

        # Поиск (для менеджера и администратора)
        if self.role in ["Менеджер", "Администратор"] and hasattr(self, 'search_input'):
            search_text = self.search_input.text().strip()
            if search_text:
                query += """ AND (
                    p.name LIKE ? OR 
                    c.name LIKE ? OR 
                    m.name LIKE ? OR 
                    s.name LIKE ? OR 
                    p.description LIKE ?
                )"""
                search_pattern = f"%{search_text}%"
                params.extend([search_pattern] * 5)

        # Фильтр по поставщику
        if self.role in ["Менеджер", "Администратор"] and hasattr(self, 'supplier_filter'):
            supplier = self.supplier_filter.currentText()
            if supplier and supplier != "Все поставщики":
                query += " AND s.name = ?"
                params.append(supplier)

        # Сортировка
        if self.role in ["Менеджер", "Администратор"] and hasattr(self, 'sort_combo'):
            sort_order = {
                "По названию (А-Я)": "p.name ASC",
                "По названию (Я-А)": "p.name DESC",
                "По цене (возр.)": "p.price ASC",
                "По цене (убыв.)": "p.price DESC",
                "По количеству (возр.)": "p.stock_quantity ASC",
                "По количеству (убыв.)": "p.stock_quantity DESC"
            }
            query += " ORDER BY " + sort_order.get(self.sort_combo.currentText(), "p.name ASC")
        else:
            query += " ORDER BY p.name"

        cursor.execute(query, params)
        products = cursor.fetchall()
        conn.close()

        # Отображение карточками
        row, col = 0, 0
        for product in products:
            card = ProductCard(dict(product), self.role)
            self.grid_layout.addWidget(card, row, col)

            col += 1
            if col >= 3:  # 3 карточки в ряд
                col = 0
                row += 1

    def add_product(self):
        dialog = ProductEditDialog(None, self)
        if dialog.exec():
            self.load_products()


class OrdersWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.setup_ui()
        self.load_orders()

    def setup_ui(self):
        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)

        # Заголовок
        title = QLabel("Управление заказами")
        title.setProperty("heading", True)
        layout.addWidget(title)

        # Таблица заказов
        self.table = QTableWidget()
        self.table.setAlternatingRowColors(True)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)

        layout.addWidget(self.table)

        self.setLayout(layout)

    def load_orders(self):
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT 
                o.order_number,
                o.order_date,
                o.delivery_date,
                u.full_name as client,
                p.address as pickup_point,
                o.status,
                o.receive_code
            FROM orders o
            JOIN users u ON o.user_id = u.id
            JOIN pickup_points p ON o.pickup_point_id = p.id
            ORDER BY o.order_date DESC
        """)

        orders = cursor.fetchall()
        conn.close()

        headers = ["№ заказа", "Дата заказа", "Дата доставки", "Клиент",
                   "Пункт выдачи", "Статус", "Код получения"]

        self.table.setColumnCount(len(headers))
        self.table.setRowCount(len(orders))
        self.table.setHorizontalHeaderLabels(headers)

        for row, order in enumerate(orders):
            for col, value in enumerate(order):
                item = QTableWidgetItem(str(value or ""))
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.table.setItem(row, col, item)

        self.table.resizeColumnsToContents()
        self.table.horizontalHeader().setStretchLastSection(True)

class ProductEditDialog(QDialog):
    def __init__(self, product_id=None, parent=None):
        super().__init__(parent)
        self.product_id = product_id
        self.image_path = None
        self.setWindowTitle("Редактирование товара" if product_id else "Добавление товара")
        self.setFixedSize(600, 700)
        self.setup_ui()
        self.load_reference_data()

        if product_id:
            self.load_product_data()

    def setup_ui(self):
        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)

        # Изображение
        image_frame = QFrame()
        image_frame.setStyleSheet("""
            QFrame {
                background-color: #f5f5f5;
                border-radius: 10px;
                padding: 10px;
            }
        """)

        image_layout = QVBoxLayout()

        self.image_label = QLabel()
        self.image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.image_label.setMinimumSize(300, 200)
        self.image_label.setMaximumSize(300, 200)
        self.image_label.setStyleSheet("border: 1px dashed #999; border-radius: 5px;")
        image_layout.addWidget(self.image_label)

        load_image_btn = QPushButton("Загрузить изображение")
        load_image_btn.clicked.connect(self.load_image)
        image_layout.addWidget(load_image_btn)

        image_frame.setLayout(image_layout)
        layout.addWidget(image_frame)

        # Поля ввода
        fields_frame = QFrame()
        fields_layout = QGridLayout()
        fields_layout.setSpacing(10)

        # Создание полей
        self.fields = {}
        row = 0

        field_configs = [
            ("Артикул:", "article", QLineEdit, True),
            ("Наименование:", "name", QLineEdit, True),
            ("Категория:", "category", QComboBox, True),
            ("Производитель:", "manufacturer", QComboBox, True),
            ("Поставщик:", "supplier", QComboBox, True),
            ("Цена:", "price", QDoubleSpinBox, True),
            ("Единица измерения:", "unit", QComboBox, True),
            ("Количество:", "stock", QSpinBox, True),
            ("Скидка %:", "discount", QSpinBox, False)
        ]

        for label, key, widget_type, required in field_configs:
            # Метка
            label_text = label
            if required:
                label_text += " *"

            label_widget = QLabel(label_text)
            label_widget.setStyleSheet("font-weight: bold; color: #333;")
            fields_layout.addWidget(label_widget, row, 0)

            # Поле
            if widget_type == QComboBox:
                widget = QComboBox()
                widget.setEditable(True)
            elif widget_type == QSpinBox:
                widget = QSpinBox()
                widget.setRange(0, 999999)
                if key == "discount":
                    widget.setRange(0, 100)
                    widget.setSuffix("%")
                else:
                    widget.setSuffix(" шт")
            elif widget_type == QDoubleSpinBox:
                widget = QDoubleSpinBox()
                widget.setRange(0, 999999)
                widget.setDecimals(2)
                widget.setSuffix(" ₽")
            else:
                widget = QLineEdit()

            widget.setMinimumHeight(35)
            fields_layout.addWidget(widget, row, 1)

            self.fields[key] = widget
            row += 1

        # Описание
        desc_label = QLabel("Описание:")
        desc_label.setStyleSheet("font-weight: bold; color: #333;")
        fields_layout.addWidget(desc_label, row, 0)

        self.description = QTextEdit()
        self.description.setMaximumHeight(100)
        fields_layout.addWidget(self.description, row, 1)

        fields_frame.setLayout(fields_layout)
        layout.addWidget(fields_frame)

        # Кнопки
        button_layout = QHBoxLayout()

        save_btn = QPushButton("Сохранить")
        save_btn.clicked.connect(self.save_product)

        cancel_btn = QPushButton("Отмена")
        cancel_btn.clicked.connect(self.reject)

        if self.product_id:
            delete_btn = QPushButton("Удалить")
            delete_btn.setStyleSheet("background-color: #dc3545;")
            delete_btn.clicked.connect(self.delete_product)
            button_layout.addWidget(delete_btn)

        button_layout.addWidget(save_btn)
        button_layout.addWidget(cancel_btn)

        layout.addLayout(button_layout)

        self.setLayout(layout)

        # Загрузка заглушки
        self.load_default_image()

    def load_default_image(self):
        try:
            pixmap = QPixmap("picture.png")
            if not pixmap.isNull():
                scaled = pixmap.scaled(280, 180, Qt.AspectRatioMode.KeepAspectRatio)
                self.image_label.setPixmap(scaled)
            else:
                self.image_label.setText("📷 Нет изображения")
        except:
            self.image_label.setText("📷 Нет изображения")

    def load_image(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Выберите изображение",
            "",
            "Images (*.png *.jpg *.jpeg *.bmp *.gif)"
        )

        if file_path:
            pixmap = QPixmap(file_path)
            if not pixmap.isNull():
                scaled = pixmap.scaled(280, 180, Qt.AspectRatioMode.KeepAspectRatio)
                self.image_label.setPixmap(scaled)
                self.image_path = file_path

    def load_reference_data(self):
        conn = get_connection()
        cursor = conn.cursor()

        # Категории
        cursor.execute("SELECT name FROM categories ORDER BY name")
        categories = [row["name"] for row in cursor.fetchall()]
        if categories:
            self.fields["category"].addItems(categories)

        # Производители
        cursor.execute("SELECT name FROM manufacturers ORDER BY name")
        manufacturers = [row["name"] for row in cursor.fetchall()]
        if manufacturers:
            self.fields["manufacturer"].addItems(manufacturers)

        # Поставщики
        cursor.execute("SELECT name FROM suppliers ORDER BY name")
        suppliers = [row["name"] for row in cursor.fetchall()]
        if suppliers:
            self.fields["supplier"].addItems(suppliers)

        # Единицы измерения
        self.fields["unit"].addItems(["пар", "шт"])

        conn.close()

    def load_product_data(self):
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT 
                p.article,
                p.name,
                c.name,
                m.name,
                s.name,
                p.price,
                p.unit,
                p.stock_quantity,
                p.discount,
                p.description,
                p.image_path
            FROM products p
            LEFT JOIN categories c ON p.category_id = c.id
            LEFT JOIN manufacturers m ON p.manufacturer_id = m.id
            LEFT JOIN suppliers s ON p.supplier_id = s.id
            WHERE p.id = ?
        """, (self.product_id,))

        product = cursor.fetchone()
        conn.close()

        if product:
            self.fields["article"].setText(product["article"] or "")
            self.fields["name"].setText(product["name"] or "")

            # Выбор в комбобоксах
            self.set_combo_value(self.fields["category"], product[2])
            self.set_combo_value(self.fields["manufacturer"], product[3])
            self.set_combo_value(self.fields["supplier"], product[4])

            self.fields["price"].setValue(float(product["price"] or 0))
            self.set_combo_value(self.fields["unit"], product["unit"])
            self.fields["stock"].setValue(int(product["stock_quantity"] or 0))
            self.fields["discount"].setValue(int(product["discount"] or 0))
            self.description.setText(product["description"] or "")

            # Загрузка изображения
            if product["image_path"] and os.path.exists(product["image_path"]):
                pixmap = QPixmap(product["image_path"])
                if not pixmap.isNull():
                    scaled = pixmap.scaled(280, 180, Qt.AspectRatioMode.KeepAspectRatio)
                    self.image_label.setPixmap(scaled)
                    self.image_path = product["image_path"]

    def set_combo_value(self, combo, value):
        index = combo.findText(value)
        if index >= 0:
            combo.setCurrentIndex(index)

    def get_or_create_id(self, table, name):
        if not name:
            return None

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(f"SELECT id FROM {table} WHERE name = ?", (name,))
        result = cursor.fetchone()

        if result:
            id_value = result["id"]
        else:
            cursor.execute(f"INSERT INTO {table}(name) VALUES(?)", (name,))
            id_value = cursor.lastrowid
            conn.commit()

        conn.close()
        return id_value

    def save_product(self):
        # Валидация
        required = ["article", "name", "category", "manufacturer", "supplier"]
        for field in required:
            if isinstance(self.fields[field], QComboBox):
                value = self.fields[field].currentText().strip()
            else:
                value = self.fields[field].text().strip()

            if not value:
                QMessageBox.warning(self, "Ошибка", f"Поле обязательно для заполнения")
                return

        conn = get_connection()
        cursor = conn.cursor()

        try:
            # Получение ID из справочников
            category_id = self.get_or_create_id("categories", self.fields["category"].currentText())
            manufacturer_id = self.get_or_create_id("manufacturers", self.fields["manufacturer"].currentText())
            supplier_id = self.get_or_create_id("suppliers", self.fields["supplier"].currentText())

            if self.product_id:  # Обновление
                cursor.execute("""
                    UPDATE products SET
                        article = ?,
                        name = ?,
                        unit = ?,
                        price = ?,
                        supplier_id = ?,
                        manufacturer_id = ?,
                        category_id = ?,
                        discount = ?,
                        stock_quantity = ?,
                        description = ?,
                        image_path = ?
                    WHERE id = ?
                """, (
                    self.fields["article"].text(),
                    self.fields["name"].text(),
                    self.fields["unit"].currentText(),
                    self.fields["price"].value(),
                    supplier_id,
                    manufacturer_id,
                    category_id,
                    self.fields["discount"].value(),
                    self.fields["stock"].value(),
                    self.description.toPlainText(),
                    self.image_path,
                    self.product_id
                ))
            else:  # Добавление
                cursor.execute("""
                    INSERT INTO products(
                        article, name, unit, price, supplier_id,
                        manufacturer_id, category_id, discount,
                        stock_quantity, description, image_path
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    self.fields["article"].text(),
                    self.fields["name"].text(),
                    self.fields["unit"].currentText(),
                    self.fields["price"].value(),
                    supplier_id,
                    manufacturer_id,
                    category_id,
                    self.fields["discount"].value(),
                    self.fields["stock"].value(),
                    self.description.toPlainText(),
                    self.image_path
                ))

            conn.commit()
            QMessageBox.information(self, "Успех", "Товар успешно сохранен")
            self.accept()

        except sqlite3.IntegrityError:
            QMessageBox.critical(self, "Ошибка", "Товар с таким артикулом уже существует")
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось сохранить товар: {str(e)}")
        finally:
            conn.close()

    def delete_product(self):
        reply = QMessageBox.question(
            self,
            "Подтверждение",
            "Вы действительно хотите удалить этот товар?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            conn = get_connection()
            cursor = conn.cursor()

            try:
                # Проверка наличия в заказах
                cursor.execute(
                    "SELECT COUNT(*) FROM order_items WHERE product_id = ?",
                    (self.product_id,)
                )
                count = cursor.fetchone()[0]

                if count > 0:
                    QMessageBox.critical(
                        self,
                        "Ошибка",
                        "Нельзя удалить товар, который присутствует в заказах"
                    )
                    return

                cursor.execute("DELETE FROM products WHERE id = ?", (self.product_id,))
                conn.commit()

                QMessageBox.information(self, "Успех", "Товар удален")
                self.accept()

            except Exception as e:
                QMessageBox.critical(self, "Ошибка", f"Не удалось удалить товар: {str(e)}")
            finally:
                conn.close()

class MainWindow(QMainWindow):
    def __init__(self, user_id, role, full_name):
        super().__init__()
        self.user_id = user_id
        self.role = role
        self.full_name = full_name

        self.setWindowTitle(f"Обувной магазин - {role}")
        self.setMinimumSize(1200, 700)

        # Центральный виджет
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # Основной layout
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)

        # Верхняя панель
        top_bar = QWidget()
        top_bar.setStyleSheet("""
            QWidget {
                background-color: #3f51b5;
                padding: 10px;
            }
            QLabel {
                color: white;
                font-size: 14px;
            }
        """)

        top_layout = QHBoxLayout(top_bar)
        top_layout.setContentsMargins(20, 5, 20, 5)

        # Логотип
        logo = QLabel("👞 Обувной магазин")
        logo.setStyleSheet("font-size: 18px; font-weight: bold;")
        top_layout.addWidget(logo)

        top_layout.addStretch()

        # Информация о пользователе
        user_info = QLabel(f"👤 {full_name} | {role}")
        user_info.setStyleSheet("padding: 5px 15px; background-color: rgba(255,255,255,0.2); border-radius: 15px;")
        top_layout.addWidget(user_info)

        # Кнопка выхода
        logout_btn = QPushButton("🚪 Выйти")
        logout_btn.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                color: white;
                border: 1px solid white;
                border-radius: 5px;
                padding: 5px 15px;
            }
            QPushButton:hover {
                background-color: rgba(255,255,255,0.2);
            }
        """)
        logout_btn.clicked.connect(self.logout)
        top_layout.addWidget(logout_btn)

        main_layout.addWidget(top_bar)

        # Вкладки
        self.tabs = QTabWidget()
        self.tabs.setStyleSheet("""
            QTabWidget::pane {
                border: none;
                background-color: #f5f5f7;
            }
            QTabBar::tab {
                background-color: #e0e0e0;
                padding: 10px 20px;
                margin-right: 2px;
            }
            QTabBar::tab:selected {
                background-color: #3f51b5;
                color: white;
            }
        """)

        # Товары
        self.products_widget = ProductsWidget(role, full_name)
        self.tabs.addTab(self.products_widget, "Товары")

        # Заказы (для менеджера и администратора)
        if role in ["Менеджер", "Администратор"]:
            self.orders_widget = OrdersWidget()
            self.tabs.addTab(self.orders_widget, "Заказы")

        main_layout.addWidget(self.tabs)

        # Применение стилей
        self.setStyleSheet(MODERN_STYLE)

    def logout(self):
        reply = QMessageBox.question(
            self,
            "Подтверждение",
            "Вы действительно хотите выйти?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            self.login_window = LoginWindow()
            self.login_window.show()
            self.close()

if __name__ == "__main__":
    app = QApplication(sys.argv)

    # Установка иконки приложения
    app_icon = QIcon()
    if os.path.exists("icon.ico"):
        app_icon.addFile("icon.ico")
    elif os.path.exists("icon.png"):
        app_icon.addFile("icon.png")
    app.setWindowIcon(app_icon)

    # Применение общего стиля
    app.setStyleSheet(MODERN_STYLE)

    # Запуск
    window = LoginWindow()
    window.show()

    sys.exit(app.exec())