import sqlite3
from datetime import datetime

# สร้างฐานข้อมูล SQLite
db_path = 'd:\\1680701347_cs104\\Flowers_Store\\flowers_store.db'
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# ลบตารางเดิม (ถ้ามี)
cursor.execute('DROP TABLE IF EXISTS Flowers')
cursor.execute('DROP TABLE IF EXISTS Categories')

# ===============================================
# สร้างตาราง Categories (ตารางรอง)
# ===============================================
cursor.execute('''
CREATE TABLE Categories (
    category_id INTEGER PRIMARY KEY AUTOINCREMENT,
    category_name TEXT NOT NULL UNIQUE,
    description TEXT,
    created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
''')

print("✓ สร้างตาราง Categories สำเร็จ")
print("  - category_id: INTEGER (รหัสหมวดหมู่ - คีย์หลัก)")
print("  - category_name: TEXT (ชื่อหมวดหมู่)")
print("  - description: TEXT (คำอธิบายหมวดหมู่)")
print("  - created_date: TIMESTAMP (วันที่สร้าง)")
print()

# ===============================================
# สร้างตาราง Flowers (ตารางหลัก)
# ===============================================
cursor.execute('''
CREATE TABLE Flowers (
    flower_id INTEGER PRIMARY KEY AUTOINCREMENT,
    flower_name TEXT NOT NULL,
    category_id INTEGER NOT NULL,
    price REAL NOT NULL,
    quantity_in_stock INTEGER DEFAULT 0,
    description TEXT,
    color TEXT,
    created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (category_id) REFERENCES Categories(category_id)
)
''')

print("✓ สร้างตาราง Flowers สำเร็จ")
print("  - flower_id: INTEGER (รหัสดอกไม้ - คีย์หลัก)")
print("  - flower_name: TEXT (ชื่อดอกไม้)")
print("  - category_id: INTEGER (รหัสหมวดหมู่ - Foreign Key)")
print("  - price: REAL (ราคาต่อช่อ)")
print("  - quantity_in_stock: INTEGER (จำนวนในคลัง)")
print("  - description: TEXT (คำอธิบายดอกไม้)")
print("  - color: TEXT (สีดอกไม้)")
print("  - created_date: TIMESTAMP (วันที่สร้างระเบียน)")
print()

# ===============================================
# เพิ่มข้อมูลตัวอย่าง - Categories
# ===============================================
categories = [
    ('ดอกไม้ตัดสด', 'ดอกไม้สดใหม่นำเข้าจากไร่ดอกไม้'),
    ('ดอกไม้ประดิษฐ์', 'ดอกไม้ประดิษฐ์สำหรับตกแต่ง'),
    ('ดอกไม้ป่า', 'ดอกไม้ป่าหลากหลายชนิด'),
    ('ดอกไม้เขตร้อน', 'ดอกไม้เขตร้อนสวยงาม')
]

cursor.executemany(
    'INSERT INTO Categories (category_name, description) VALUES (?, ?)',
    categories
)

print("✓ เพิ่มข้อมูลตัวอย่าง Categories:")
for cat in categories:
    print(f"  - {cat[0]}: {cat[1]}")
print()

# ===============================================
# เพิ่มข้อมูลตัวอย่าง - Flowers
# ===============================================
flowers = [
    ('กุหลาบแดง', 1, 150.00, 50, 'กุหลาบแดงสดใจ', 'แดง'),
    ('ทิวลิป', 1, 120.00, 30, 'ทิวลิปนำเข้าจากฮอลแลนด์', 'หลากสี'),
    ('ลิลลี่', 1, 180.00, 25, 'ลิลลี่หอมปั่นปี', 'ม่วง'),
    ('ดอกแสนยา', 3, 90.00, 40, 'ดอกแสนยาสีเหลือง', 'เหลือง'),
    ('ดอกกระติกลม', 3, 110.00, 35, 'ดอกกระติกลมเขตป่า', 'ส้ม')
]

cursor.executemany(
    '''INSERT INTO Flowers 
       (flower_name, category_id, price, quantity_in_stock, description, color) 
       VALUES (?, ?, ?, ?, ?, ?)''',
    flowers
)

print("✓ เพิ่มข้อมูลตัวอย่าง Flowers:")
for flower in flowers:
    print(f"  - {flower[0]}: ราคา ฿{flower[2]}/ช่อ, จำนวน {flower[3]} ช่อ")
print()

# บันทึกการเปลี่ยนแปลง
conn.commit()

# ===============================================
# แสดงข้อมูลทั้งหมด
# ===============================================
print("=" * 60)
print("ข้อมูลในฐานข้อมูล:")
print("=" * 60)

print("\n📋 ตารางหมวดหมู่ (Categories):")
cursor.execute('SELECT * FROM Categories')
for row in cursor.fetchall():
    print(f"  ID: {row[0]} | {row[1]} | {row[2]}")

print("\n🌸 ตารางดอกไม้ (Flowers):")
cursor.execute('''
    SELECT f.flower_id, f.flower_name, c.category_name, f.price, f.quantity_in_stock, f.color
    FROM Flowers f
    JOIN Categories c ON f.category_id = c.category_id
''')
for row in cursor.fetchall():
    print(f"  ID: {row[0]} | {row[1]} | หมวด: {row[2]} | ราคา: ฿{row[3]} | คลัง: {row[4]} | สี: {row[5]}")

conn.close()

print("\n" + "=" * 60)
print(f"✅ สร้างฐานข้อมูล flowers_store.db สำเร็จ!")
print(f"📁 ตำแหน่ง: {db_path}")
print("=" * 60)
