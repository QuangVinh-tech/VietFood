CREATE TABLE IF NOT EXISTS mon_an (
    ma               VARCHAR(50) PRIMARY KEY,   -- trung ten lop cua mo hinh
    ten              VARCHAR(100) NOT NULL,
    nhom             VARCHAR(50) NOT NULL,
    khoi_luong_chuan DOUBLE PRECISION CHECK (khoi_luong_chuan > 0),  -- gam moi suat
    nang_luong       DOUBLE PRECISION CHECK (nang_luong > 0),        -- kcal / 100 g
    protein          DOUBLE PRECISION CHECK (protein >= 0),          -- g / 100 g
    chat_beo         DOUBLE PRECISION CHECK (chat_beo >= 0),         -- g / 100 g
    carb             DOUBLE PRECISION CHECK (carb >= 0),             -- g / 100 g
    nguon            VARCHAR(255)
);
