import zipfile, io, hashlib
from pathlib import PurePosixPath
from PIL import Image, ImageOps

DUOI_ANH = {'.jpg', '.jpeg', '.png', '.webp', '.bmp'}

def ten_dung(info):
    """Sửa tên tiếng Việt bị lỗi mã hóa trong file zip tạo trên Windows."""
    if info.flag_bits & 0x800:
        return info.filename
    try:
        return info.filename.encode('cp437').decode('utf-8')
    except UnicodeError:
        return info.filename

def dhash(img):
    g = img.convert('L').resize((9, 8))
    p = list(g.getdata())
    return ''.join('1' if p[r*9+c] > p[r*9+c+1] else '0' for r in range(8) for c in range(8))

def doc_zip(duong_dan):
    """Trả về (danh sách ảnh đọc được, danh sách file bỏ qua). Lớp = tên thư mục chứa ảnh."""
    anh, bo_qua = [], []
    with zipfile.ZipFile(duong_dan) as z:
        for info in z.infolist():
            if info.is_dir():
                continue
            p = PurePosixPath(ten_dung(info))
            if p.suffix.lower() not in DUOI_ANH:
                bo_qua.append((str(p), 'không phải ảnh'))
                continue
            try:
                data = z.read(info)
                img = ImageOps.exif_transpose(Image.open(io.BytesIO(data))).convert('RGB')
            except Exception as e:
                bo_qua.append((str(p), f'không đọc được: {e}'))
                continue
            anh.append(dict(path=str(p), lop=p.parent.name or '(không có thư mục)',
                            md5=hashlib.md5(data).hexdigest(), hash=dhash(img),
                            rong=img.width, cao=img.height, data=data))
    return anh, bo_qua
