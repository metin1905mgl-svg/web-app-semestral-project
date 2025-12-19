import sqlite3

# Senin projendeki veritabanı adın 'employees.db' görünüyor, ona bağlanıyoruz.
db_name = 'employees.db'

try:
    conn = sqlite3.connect(db_name)
    c = conn.cursor()
    
    # Mevcut verileri temizle (Hata olmasın diye)
    try:
        c.execute("DELETE FROM employees")
    except:
        pass # Tablo yoksa devam et

    # Rastgele çalışan verileri ekle
    # NOT: Eğer hata alırsan tablo adın 'students' olabilir, kodun altındaki notu oku.
    employees = [
        ('Ahmet Yilmaz', 'IT', 'Developer', 45000),
        ('Ayse Demir', 'HR', 'Manager', 50000),
        ('Mehmet Kaya', 'Sales', 'Specialist', 35000),
        ('Zeynep Celik', 'Marketing', 'Lead', 48000),
        ('Can Yildiz', 'IT', 'Intern', 5000)
    ]

    c.executemany("INSERT INTO employees (name, department, role, salary) VALUES (?, ?, ?, ?)", employees)
    
    conn.commit()
    print("✅ BAŞARILI! Veriler veritabanına yüklendi.")
    conn.close()

except Exception as e:
    print(f"❌ Hata oluştu: {e}")
    print("Veritabanı tablosu bulunamadı. Lütfen önce 'python database.py' komutunu çalıştır.")
    
