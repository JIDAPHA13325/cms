# การแก้ไขข้อผิดพลาด: int() argument must be a string, a bytes-like object or a real number, not 'NoneType'

## 🚨 ปัญหาที่พบ

ข้อผิดพลาด: `Error generating PDF report: int() argument must be a string, a bytes-like object or a real number, not 'NoneType'`

### สาเหตุของปัญหา

ปัญหานี้เกิดขึ้นเมื่อฟังก์ชัน `fitupinfo_export_pdf` พยายามแปลงค่า `None` เป็นตัวเลขด้วยฟังก์ชัน `int()` หรือ `float()` ซึ่งไม่สามารถทำได้

## 🔍 จุดที่เกิดปัญหา

### 1. การแปลงค่าเป็น float() โดยตรง

**ปัญหาเดิม:**
```python
# ❌ มีปัญหา: ถ้า joint_size เป็น string ว่าง หรือค่าที่แปลงไม่ได้ จะ error
size_text = f"{float(joint_size):.2f}" if joint_size is not None else ''
wallthk_text = f"{float(joint_wallthk):.2f}" if joint_wallthk is not None else ''
```

**วิธีแก้ไข:**
```python
# ✅ แก้ไขแล้ว: เพิ่ม try-except เพื่อจัดการข้อผิดพลาด
joint_size = getattr(obj.jointno, 'size', None) if obj.jointno else None
size_text = ''
if joint_size is not None:
    try:
        size_text = f"{float(joint_size):.2f}"
    except (ValueError, TypeError):
        size_text = str(joint_size) if joint_size else ''
```

### 2. การแปลงค่า ID เป็น int() โดยตรง

**ปัญหาเดิม:**
```python
# ❌ มีปัญหา: ถ้า project_id เป็น None หรือ string ที่แปลงไม่ได้ จะ error
project_obj = Pjinfo.objects.get(id=project_id)
queryset = queryset.filter(dwgno__pjno__id=project_id)
```

**วิธีแก้ไข:**
```python
# ✅ แก้ไขแล้ว: แปลงเป็น int ก่อน และจัดการข้อผิดพลาด
if project_id:
    try:
        project_id_int = int(project_id)
        project_obj = Pjinfo.objects.get(id=project_id_int)
        project_name = f"Project: {project_obj.pjno}"
        queryset = queryset.filter(dwgno__pjno__id=project_id_int)
    except (ValueError, TypeError, Pjinfo.DoesNotExist):
        pass
```

## 🛠️ การแก้ไขที่ดำเนินการ

### 1. แก้ไขการจัดการข้อมูลตัวเลข (Size และ Wall Thickness)

```python
# เดิม: อาจ error หาก joint_size ไม่ใช่ตัวเลข
size_text = f"{float(joint_size):.2f}" if joint_size is not None else ''

# ใหม่: ป้องกันข้อผิดพลาดด้วย try-except
joint_size = getattr(obj.jointno, 'size', None) if obj.jointno else None
size_text = ''
if joint_size is not None:
    try:
        size_text = f"{float(joint_size):.2f}"
    except (ValueError, TypeError):
        size_text = str(joint_size) if joint_size else ''
```

### 2. แก้ไขการจัดการ Project ID และ Contractor ID

```python
# เดิม: อาจ error หาก project_id เป็น None หรือ string ที่แปลงไม่ได้
project_obj = Pjinfo.objects.get(id=project_id)

# ใหม่: ตรวจสอบและแปลงค่าอย่างปลอดภัย
if project_id:
    try:
        project_id_int = int(project_id)
        project_obj = Pjinfo.objects.get(id=project_id_int)
        # ...
    except (ValueError, TypeError, Pjinfo.DoesNotExist):
        pass
```

### 3. แก้ไขการจัดการข้อมูล Heat Number (mh1, mh2)

```python
# เดิม: ใช้ str() โดยตรง
Paragraph(str(obj.mh1) if obj.mh1 is not None else '', data_wrap_style)

# ใหม่: แยกการจัดการออกมาเพื่อความชัดเจน
mh1_text = str(obj.mh1) if obj.mh1 is not None else ''
mh2_text = str(obj.mh2) if obj.mh2 is not None else ''
```

## 📋 สรุปการแก้ไข

### ✅ สิ่งที่แก้ไขแล้ว:

1. **การแปลงค่าเป็น float**: เพิ่ม try-except เพื่อจัดการค่าที่แปลงไม่ได้
2. **การแปลงค่าเป็น int**: ตรวจสอบและแปลงค่า ID อย่างปลอดภัย
3. **การจัดการข้อมูล None**: ป้องกันการส่งค่า None ไปยังฟังก์ชันที่ไม่รองรับ
4. **การจัดการข้อผิดพลาด**: เพิ่ม exception handling ที่เหมาะสม

### 🎯 ผลลัพธ์:

- **ไม่มี error เมื่อข้อมูลเป็น None**: ฟังก์ชันจะแสดงค่าว่างแทน
- **ไม่มี error เมื่อข้อมูลแปลงไม่ได้**: ฟังก์ชันจะแสดงค่าเดิมเป็น string
- **PDF สามารถสร้างได้สำเร็จ**: แม้ข้อมูลจะไม่สมบูรณ์
- **ข้อมูลที่แสดงถูกต้อง**: แสดงค่าที่มีอยู่จริงและปลอดภัย

## 🔧 การทดสอบ

หลังจากแก้ไขแล้ว ฟังก์ชันจะสามารถจัดการกับสถานการณ์เหล่านี้ได้:

1. ✅ ข้อมูล `size` เป็น None
2. ✅ ข้อมูล `wallthk` เป็น string ว่าง
3. ✅ ข้อมูล `project_id` เป็น None
4. ✅ ข้อมูล `mh1`, `mh2` เป็น None
5. ✅ ข้อมูลที่ไม่สามารถแปลงเป็นตัวเลขได้

## 📝 คำแนะนำสำหรับอนาคต

1. **ใช้ try-except**: เสมอเมื่อแปลงข้อมูลเป็นตัวเลข
2. **ตรวจสอบค่า None**: ก่อนส่งไปยังฟังก์ชันที่ไม่รองรับ
3. **ใช้ getattr() ด้วย default**: เพื่อป้องกันข้อผิดพลาด AttributeError
4. **เพิ่ม logging**: เพื่อติดตามปัญหาที่อาจเกิดขึ้น

```python
# ตัวอย่างการเขียนโค้ดที่ปลอดภัย
try:
    value = float(raw_value) if raw_value is not None else 0.0
    formatted_value = f"{value:.2f}"
except (ValueError, TypeError):
    formatted_value = str(raw_value) if raw_value else ''
    logger.warning(f"Cannot convert {raw_value} to float")
```