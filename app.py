from flask import Flask, render_template, request, redirect, url_for, jsonify
import sqlite3
import os
from datetime import datetime

# ==========================================
# Flask Application Setup
# ==========================================
app = Flask(__name__)

# ตั้งค่าพาธฐานข้อมูล (ใช้ os.path เพื่อให้รันได้บน Windows และ PythonAnywhere)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE_PATH = os.path.join(BASE_DIR, 'flowers_store.db')

# ==========================================
# Database Helper Functions
# ==========================================
def get_db_connection():
    """เชื่อมต่อกับฐานข้อมูล SQLite"""
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def get_categories():
    """ดึงข้อมูลหมวดหมู่ทั้งหมด"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM Categories ORDER BY category_name')
    categories = cursor.fetchall()
    conn.close()
    return categories

def get_flowers_with_category():
    """ดึงข้อมูลดอกไม้พร้อมชื่อหมวดหมู่"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT f.*, c.category_name 
        FROM Flowers f 
        LEFT JOIN Categories c ON f.category_id = c.category_id 
        ORDER BY f.flower_name
    ''')
    flowers = cursor.fetchall()
    conn.close()
    return flowers

def get_flower_by_id(flower_id):
    """ดึงข้อมูลดอกไม้เพียงรายการเดียว"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM Flowers WHERE flower_id = ?', (flower_id,))
    flower = cursor.fetchone()
    conn.close()
    return flower

def get_category_by_id(category_id):
    """ดึงข้อมูลหมวดหมู่เพียงรายการเดียว"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM Categories WHERE category_id = ?', (category_id,))
    category = cursor.fetchone()
    conn.close()
    return category

# ==========================================
# Routes - Homepage & Display
# ==========================================
@app.route('/')
def index():
    """หน้าแรก - แสดงสินค้าและหมวดหมู่"""
    flowers = get_flowers_with_category()
    categories = get_categories()
    
    # นับจำนวนสินค้าและหมวดหมู่
    total_flowers = len(flowers)
    total_categories = len(categories)
    total_stock = sum(f['quantity_in_stock'] for f in flowers)
    
    stats = {
        'total_flowers': total_flowers,
        'total_categories': total_categories,
        'total_stock': total_stock
    }
    
    return render_template('index.html', 
                         flowers=flowers, 
                         categories=categories,
                         stats=stats,
                         page='home')

# ==========================================
# Routes - Flowers CRUD
# ==========================================
@app.route('/flowers/add', methods=['GET', 'POST'])
def add_flower():
    """เพิ่มดอกไม้ใหม่"""
    categories = get_categories()
    
    if request.method == 'POST':
        try:
            flower_name = request.form.get('flower_name')
            category_id = request.form.get('category_id')
            price = float(request.form.get('price'))
            quantity_in_stock = int(request.form.get('quantity_in_stock'))
            description = request.form.get('description')
            color = request.form.get('color')
            
            # ตรวจสอบข้อมูลบังคับ
            if not flower_name or not category_id:
                return render_template('index.html', 
                                      categories=categories, 
                                      error='กรุณากรอกชื่อดอกไม้และหมวดหมู่',
                                      page='add_flower')
            
            # บันทึกลงฐานข้อมูล
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO Flowers (flower_name, category_id, price, quantity_in_stock, description, color)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (flower_name, category_id, price, quantity_in_stock, description, color))
            conn.commit()
            conn.close()
            
            return redirect(url_for('index'))
        except Exception as e:
            return render_template('index.html', 
                                  categories=categories, 
                                  error=f'เกิดข้อผิดพลาด: {str(e)}',
                                  page='add_flower')
    
    return render_template('index.html', 
                          categories=categories, 
                          page='add_flower')

@app.route('/flowers/edit/<int:flower_id>', methods=['GET', 'POST'])
def edit_flower(flower_id):
    """แก้ไขข้อมูลดอกไม้"""
    flower = get_flower_by_id(flower_id)
    categories = get_categories()
    
    if not flower:
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        try:
            flower_name = request.form.get('flower_name')
            category_id = request.form.get('category_id')
            price = float(request.form.get('price'))
            quantity_in_stock = int(request.form.get('quantity_in_stock'))
            description = request.form.get('description')
            color = request.form.get('color')
            
            if not flower_name or not category_id:
                return render_template('index.html', 
                                      flower=flower, 
                                      categories=categories,
                                      error='กรุณากรอกชื่อดอกไม้และหมวดหมู่',
                                      page='edit_flower')
            
            # อัปเดตข้อมูล
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE Flowers 
                SET flower_name = ?, category_id = ?, price = ?, quantity_in_stock = ?, description = ?, color = ?
                WHERE flower_id = ?
            ''', (flower_name, category_id, price, quantity_in_stock, description, color, flower_id))
            conn.commit()
            conn.close()
            
            return redirect(url_for('index'))
        except Exception as e:
            return render_template('index.html', 
                                  flower=flower, 
                                  categories=categories,
                                  error=f'เกิดข้อผิดพลาด: {str(e)}',
                                  page='edit_flower')
    
    return render_template('index.html', 
                          flower=flower, 
                          categories=categories,
                          page='edit_flower')

@app.route('/flowers/delete/<int:flower_id>')
def delete_flower(flower_id):
    """ลบข้อมูลดอกไม้"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('DELETE FROM Flowers WHERE flower_id = ?', (flower_id,))
        conn.commit()
        conn.close()
    except Exception as e:
        print(f"Error deleting flower: {e}")
    
    return redirect(url_for('index'))

# ==========================================
# Routes - Categories CRUD
# ==========================================
@app.route('/categories/add', methods=['GET', 'POST'])
def add_category():
    """เพิ่มหมวดหมู่ใหม่"""
    if request.method == 'POST':
        try:
            category_name = request.form.get('category_name')
            description = request.form.get('description')
            
            if not category_name:
                return render_template('index.html', 
                                      error='กรุณากรอกชื่อหมวดหมู่',
                                      page='add_category')
            
            # ตรวจสอบชื่อหมวดหมู่ซ้ำ
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute('SELECT COUNT(*) FROM Categories WHERE category_name = ?', (category_name,))
            if cursor.fetchone()[0] > 0:
                conn.close()
                return render_template('index.html', 
                                      error='ชื่อหมวดหมู่นี้มีอยู่แล้ว',
                                      page='add_category')
            
            # บันทึกลงฐานข้อมูล
            cursor.execute('''
                INSERT INTO Categories (category_name, description)
                VALUES (?, ?)
            ''', (category_name, description))
            conn.commit()
            conn.close()
            
            return redirect(url_for('index'))
        except Exception as e:
            return render_template('index.html', 
                                  error=f'เกิดข้อผิดพลาด: {str(e)}',
                                  page='add_category')
    
    return render_template('index.html', page='add_category')

@app.route('/categories/edit/<int:category_id>', methods=['GET', 'POST'])
def edit_category(category_id):
    """แก้ไขข้อมูลหมวดหมู่"""
    category = get_category_by_id(category_id)
    
    if not category:
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        try:
            category_name = request.form.get('category_name')
            description = request.form.get('description')
            
            if not category_name:
                return render_template('index.html', 
                                      category=category,
                                      error='กรุณากรอกชื่อหมวดหมู่',
                                      page='edit_category')
            
            # อัปเดตข้อมูล
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE Categories 
                SET category_name = ?, description = ?
                WHERE category_id = ?
            ''', (category_name, description, category_id))
            conn.commit()
            conn.close()
            
            return redirect(url_for('index'))
        except Exception as e:
            return render_template('index.html', 
                                  category=category,
                                  error=f'เกิดข้อผิดพลาด: {str(e)}',
                                  page='edit_category')
    
    return render_template('index.html', 
                          category=category,
                          page='edit_category')

@app.route('/categories/delete/<int:category_id>')
def delete_category(category_id):
    """ลบข้อมูลหมวดหมู่"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # ตรวจสอบว่ามีสินค้าในหมวดหมู่นี้หรือไม่
        cursor.execute('SELECT COUNT(*) FROM Flowers WHERE category_id = ?', (category_id,))
        if cursor.fetchone()[0] > 0:
            conn.close()
            return redirect(url_for('index'))
        
        # ลบหมวดหมู่
        cursor.execute('DELETE FROM Categories WHERE category_id = ?', (category_id,))
        conn.commit()
        conn.close()
    except Exception as e:
        print(f"Error deleting category: {e}")
    
    return redirect(url_for('index'))

# ==========================================
# Error Handlers
# ==========================================
@app.errorhandler(404)
def not_found(error):
    """จัดการข้อผิดพลาด 404"""
    return redirect(url_for('index')), 404

@app.errorhandler(500)
def internal_error(error):
    """จัดการข้อผิดพลาด 500"""
    return redirect(url_for('index')), 500

# ==========================================
# Run Application
# ==========================================
if __name__ == '__main__':
    print(f"🌸 Sonsorn-Flower Store Management")
    print(f"📁 Database: {DATABASE_PATH}")
    print(f"🚀 Starting server on http://127.0.0.1:5000")
    print(f"Press CTRL+C to stop the server\n")
    app.run(debug=True, port=5000)
