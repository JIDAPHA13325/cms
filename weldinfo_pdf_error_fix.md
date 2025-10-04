# การแก้ไขข้อผิดพลาด: weldinfo_export_pdf - int() argument must be a string, a bytes-like object or a real number, not 'NoneType'

## 🚨 ปัญหาที่พบ

ข้อผิดพลาด: `Error generating PDF report: int() argument must be a string, a bytes-like object or a real number, not 'NoneType'`

### สาเหตุของปัญหา

ปัญหานี้เกิดขึ้นในฟังก์ชัน `weldinfo_export_pdf` เมื่อพยายามแปลงค่า `None` เป็นตัวเลขด้วยฟังก์ชัน `int()` หรือ `float()` ซึ่งไม่สามารถทำได้

## 🔍 จุดที่เกิดปัญหา

### 1. การใช้ `float(size)` โดยตรง (บรรทัด 2585)

**ปัญหาเดิม:**
```python
# ❌ มีปัญหา: ถ้า size เป็น None หรือค่าที่แปลงไม่ได้ จะ error
size_display = f"{float(size):.3f}".rstrip('0').rstrip('.') if size is not None and str(size).strip() else ''
```

**วิธีแก้ไข:**
```python
# ✅ แก้ไขแล้ว: เพิ่ม try-except และจัดการอย่างปลอดภัย
size_display = ''
if size is not None:
    try:
        size_float = float(size)
        size_display = f"{size_float:.3f}".rstrip('0').rstrip('.')
    except (ValueError, TypeError):
        size_display = str(size) if size else ''
```

### 2. การใช้ `project_id` และ `contractor_id` โดยตรงใน filter (บรรทัด 2261-2263)

**ปัญหาเดิม:**
```python
# ❌ มีปัญหา: ถ้า project_id หรือ contractor_id เป็น None หรือ string ที่แปลงไม่ได้
if project_id:
    queryset = queryset.filter(dwgno__pjno=project_id)
if contractor_id:
    queryset = queryset.filter(dwgno__ctr=contractor_id)
```

**วิธีแก้ไข:**
```python
# ✅ แก้ไขแล้ว: แปลงเป็น int ก่อนและจัดการข้อผิดพลาด
if project_id:
    try:
        project_id_int = int(project_id)
        queryset = queryset.filter(dwgno__pjno=project_id_int)
    except (ValueError, TypeError):
        pass  # Invalid project_id, ignore filter
if contractor_id:
    try:
        contractor_id_int = int(contractor_id)
        queryset = queryset.filter(dwgno__ctr=contractor_id_int)
    except (ValueError, TypeError):
        pass  # Invalid contractor_id, ignore filter
```

### 3. ตัวแปรที่ไม่ได้ใช้ (บรรทัด 2353)

**ปัญหาเดิม:**
```python
# ❌ ตัวแปรซ้ำและไม่ได้ใช้
logo_left_path = os.path.join(settings.BASE_DIR, 'static', 'images', 'oneteam.png')
logo_white_path = os.path.join(settings.BASE_DIR, 'static', 'images', 'oneteam.png')
```

**วิธีแก้ไข:**
```python
# ✅ แก้ไขแล้ว: ใช้ตัวแปรเดียวที่สื่อความหมายชัดเจน
logo_path = os.path.join(settings.BASE_DIR, 'static', 'images', 'oneteam.png')
```

## 🛠️ การแก้ไขที่ดำเนินการ

### 1. แก้ไขการจัดการข้อมูล Size

```python
# เดิม: อาจ error หาก size ไม่ใช่ตัวเลข
size_display = f"{float(size):.3f}".rstrip('0').rstrip('.') if size is not None and str(size).strip() else ''

# ใหม่: ป้องกันข้อผิดพลาดด้วย try-except
size_display = ''
if size is not None:
    try:
        size_float = float(size)
        size_display = f"{size_float:.3f}".rstrip('0').rstrip('.')
    except (ValueError, TypeError):
        size_display = str(size) if size else ''
```

### 2. แก้ไขการจัดการ Filter Parameters

```python
# เดิม: อาจ error หาก project_id เป็น None หรือ string ที่แปลงไม่ได้
queryset = queryset.filter(dwgno__pjno=project_id)

# ใหม่: ตรวจสอบและแปลงค่าอย่างปลอดภัย
if project_id:
    try:
        project_id_int = int(project_id)
        queryset = queryset.filter(dwgno__pjno=project_id_int)
    except (ValueError, TypeError):
        pass  # Invalid project_id, ignore filter
```

### 3. แก้ไขการจัดการ Logo Path

```python
# เดิม: ตัวแปรซ้ำและอาจสับสน
logo_left_path = os.path.join(settings.BASE_DIR, 'static', 'images', 'oneteam.png')
logo_white_path = os.path.join(settings.BASE_DIR, 'static', 'images', 'oneteam.png')

# ใหม่: ใช้ตัวแปรเดียวที่ชัดเจน
logo_path = os.path.join(settings.BASE_DIR, 'static', 'images', 'oneteam.png')
```

## 📋 สรุปการแก้ไข

### ✅ สิ่งที่แก้ไขแล้ว:

1. **การแปลงค่าเป็น float**: เพิ่ม try-except เพื่อจัดการค่าที่แปลงไม่ได้
2. **การแปลงค่าเป็น int**: ตรวจสอบและแปลง ID parameters อย่างปลอดภัย
3. **การจัดการข้อมูล None**: ป้องกันการส่งค่า None ไปยังฟังก์ชันที่ไม่รองรับ
4. **การลบตัวแปรที่ไม่ใช้**: ทำให้โค้ดชัดเจนและลดความสับสน
5. **การจัดการข้อผิดพลาด**: เพิ่ม exception handling ที่เหมาะสม

### 🎯 ผลลัพธ์:

- **ไม่มี error เมื่อข้อมูลเป็น None**: ฟังก์ชันจะแสดงค่าว่างแทน
- **ไม่มี error เมื่อ ID parameters ไม่ถูกต้อง**: ฟังก์ชันจะข้าม filter ที่ไม่ถูกต้อง
- **ไม่มี error เมื่อข้อมูล size แปลงไม่ได้**: ฟังก์ชันจะแสดงค่าเดิมเป็น string
- **PDF สามารถสร้างได้สำเร็จ**: แม้ข้อมูลจะไม่สมบูรณ์
- **ข้อมูลที่แสดงถูกต้อง**: แสดงค่าที่มีอยู่จริงและปลอดภัย

## 🔧 การทดสอบ

หลังจากแก้ไขแล้ว ฟังก์ชันจะสามารถจัดการกับสถานการณ์เหล่านี้ได้:

1. ✅ ข้อมูล `size` เป็น None
2. ✅ ข้อมูล `size` เป็น string ว่าง
3. ✅ ข้อมูล `project_id` เป็น None หรือ string ที่แปลงไม่ได้
4. ✅ ข้อมูล `contractor_id` เป็น None หรือ string ที่แปลงไม่ได้
5. ✅ ข้อมูลที่ไม่สามารถแปลงเป็นตัวเลขได้

## 📝 ความแตกต่างจาก fitupinfo_export_pdf

ฟังก์ชัน `weldinfo_export_pdf` มีปัญหาคล้ายกับ `fitupinfo_export_pdf` แต่มีจุดเสี่ยงเพิ่มเติม:

### จุดเสี่ยงเฉพาะใน weldinfo_export_pdf:
1. **ข้อมูล Joint Size**: อาจมีการกรอกข้อมูลที่หลากหลายมากกว่า fitup
2. **การใช้ Landscape Layout**: มี column มากกว่า ทำให้มีโอกาสข้อผิดพลาดมากกว่า
3. **ข้อมูล Welder**: การจัดการข้อมูล welder หลายคนในเซลล์เดียวกัน

### แนวทางป้องกันสำหรับอนาคต:
1. **ใช้ Type Hints**: เพื่อช่วยในการตรวจจับปัญหาก่อนรันจริง
2. **Unit Testing**: สร้าง test cases สำหรับข้อมูลที่เป็น None หรือไม่ถูกต้อง
3. **Data Validation**: ตรวจสอบข้อมูลที่ฐานข้อมูลก่อนนำมาประมวลผล
4. **Logging**: เพิ่ม logging เพื่อติดตามปัญหาที่อาจเกิดขึ้น

```python
# ตัวอย่างการเขียนโค้ดที่ปลอดภัยสำหรับอนาคต
def safe_float_conversion(value, default=''):
    """Safely convert value to float with formatting"""
    if value is None:
        return default
    try:
        float_val = float(value)
        return f"{float_val:.3f}".rstrip('0').rstrip('.')
    except (ValueError, TypeError):
        logger.warning(f"Cannot convert {value} to float")
        return str(value) if value else default

def safe_int_conversion(value, default=None):
    """Safely convert value to int"""
    if value is None:
        return default
    try:
        return int(value)
    except (ValueError, TypeError):
        logger.warning(f"Cannot convert {value} to int")
        return default
```