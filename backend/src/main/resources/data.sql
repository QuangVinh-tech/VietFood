-- Moi dong: ma, ten, nhom, gam moi suat, kcal, protein, chat beo, carb (tren 100 g), nguon.
-- NULL = chua co so lieu. Sua file nay roi khoi dong lai may chu la du lieu duoc cap nhat.
-- Pho: 461,8 kcal; 19,9 P; 11,4 L; 69,9 G cho suat 669 g (gom 42 g quay), bao dan so lieu Vien Dinh duong.
INSERT INTO mon_an VALUES
 ('Pho',        'Phở bò',       'Món nước', 669, 69.0, 2.97, 1.70, 10.45, 'Báo dẫn số liệu Viện Dinh dưỡng - cần đối chiếu'),
 ('Bun bo Hue', 'Bún bò Huế',   'Món nước', NULL, NULL, NULL, NULL, NULL, NULL),
 ('Bun rieu',   'Bún riêu',     'Món nước', NULL, NULL, NULL, NULL, NULL, NULL),
 ('Hu tieu',    'Hủ tiếu',      'Món nước', NULL, NULL, NULL, NULL, NULL, NULL),
 ('Mi quang',   'Mì Quảng',     'Món nước', NULL, NULL, NULL, NULL, NULL, NULL),
 ('Cao lau',    'Cao lầu',      'Cơm và món khô', NULL, NULL, NULL, NULL, NULL, NULL),
 ('Com tam',    'Cơm tấm',      'Cơm và món khô', NULL, NULL, NULL, NULL, NULL, NULL),
 ('Xoi xeo',    'Xôi xéo',      'Cơm và món khô', NULL, NULL, NULL, NULL, NULL, NULL),
 ('Banh mi',    'Bánh mì',      'Bánh và món cuốn', NULL, NULL, NULL, NULL, NULL, NULL),
 ('Banh xeo',   'Bánh xèo',     'Bánh và món cuốn', NULL, NULL, NULL, NULL, NULL, NULL),
 ('Banh cuon',  'Bánh cuốn',    'Bánh và món cuốn', NULL, NULL, NULL, NULL, NULL, NULL),
 ('Goi cuon',   'Gỏi cuốn',     'Bánh và món cuốn', NULL, NULL, NULL, NULL, NULL, NULL)
ON CONFLICT (ma) DO UPDATE SET
    ten = excluded.ten, nhom = excluded.nhom, khoi_luong_chuan = excluded.khoi_luong_chuan,
    nang_luong = excluded.nang_luong, protein = excluded.protein,
    chat_beo = excluded.chat_beo, carb = excluded.carb, nguon = excluded.nguon;
