"""
QR kod yaratish (O'QISH O'CHIRILGAN)
"""

import qrcode
from io import BytesIO
from PIL import Image, ImageDraw, ImageFont


def generate_qr_code(dtm_id: str, full_name: str) -> BytesIO:
    """DTM ID uchun QR kod yaratish"""
    
    qr_data = f"DTM_ID:{dtm_id}"
    
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_H,
        box_size=10,
        border=4,
    )
    
    qr.add_data(qr_data)
    qr.make(fit=True)
    
    qr_img = qr.make_image(fill_color="black", back_color="white")
    
    img_width = 500
    img_height = 650
    img = Image.new('RGB', (img_width, img_height), 'white')
    
    qr_img = qr_img.resize((400, 400))
    img.paste(qr_img, (50, 50))
    
    draw = ImageDraw.Draw(img)
    
    try:
        title_font = ImageFont.truetype("arial.ttf", 30)
        text_font = ImageFont.truetype("arial.ttf", 20)
    except:
        title_font = ImageFont.load_default()
        text_font = ImageFont.load_default()
    
    title = "DTM ID CARD"
    title_bbox = draw.textbbox((0, 0), title, font=title_font)
    title_width = title_bbox[2] - title_bbox[0]
    draw.text(((img_width - title_width) / 2, 470), title, fill='black', font=title_font)
    
    id_text = f"ID: {dtm_id}"
    id_bbox = draw.textbbox((0, 0), id_text, font=text_font)
    id_width = id_bbox[2] - id_bbox[0]
    draw.text(((img_width - id_width) / 2, 520), id_text, fill='blue', font=text_font)
    
    if len(full_name) > 35:
        full_name = full_name[:32] + "..."
    
    name_bbox = draw.textbbox((0, 0), full_name, font=text_font)
    name_width = name_bbox[2] - name_bbox[0]
    draw.text(((img_width - name_width) / 2, 560), full_name, fill='black', font=text_font)
    
    draw.line([(50, 600), (450, 600)], fill='gray', width=2)
    
    note = "ID ni kiriting"
    note_bbox = draw.textbbox((0, 0), note, font=text_font)
    note_width = note_bbox[2] - note_bbox[0]
    draw.text(((img_width - note_width) / 2, 610), note, fill='gray', font=text_font)
    
    bio = BytesIO()
    bio.name = f'qr_{dtm_id}.png'
    img.save(bio, 'PNG')
    bio.seek(0)
    
    return bio


def read_qr_from_image(image_bytes: bytes) -> str:
    """QR o'qish o'chirilgan"""
    return None