# VietFood

Ứng dụng web nhận diện món ăn Việt và ước tính giá trị dinh dưỡng (đồ án).

## Cấu trúc
- `src/`: kiểm tra dữ liệu, chia tập, huấn luyện, chọn ngưỡng (Python, PyTorch)
- `backend/`: máy chủ Spring Boot, chạy mô hình bằng ONNX Runtime
- `docs/`: báo cáo dữ liệu

## Chạy phần mô hình (trong `src/`)
    py -m venv .venv
    .venv\Scripts\activate
    pip install -r requirements.txt
    python kiem_tra_du_lieu.py <file zip dữ liệu>
    python chia_du_lieu.py <file zip dữ liệu>
    python huan_luyen.py --model efficientnet_b0
    python chon_nguong.py

## Chạy máy chủ (trong `backend/`)
    .\mvnw.cmd spring-boot:run
    curl.exe -F "anh=@<ảnh>" http://localhost:8080/api/recognitions

## Kết quả trên tập test (12 món)
| Mô hình | Top-1 | Top-3 | Macro F1 |
|---|---|---|---|
| MobileNetV2 | 85,96% | 97,18% | 86,10% |
| EfficientNet-B0 (được chọn) | 89,17% | 98,03% | 88,98% |

## Dữ liệu
Bộ 30VNFoods: https://www.kaggle.com/datasets/quandang/vietnamese-foods
Giấy phép ghi trên Kaggle: CC BY-NC-SA 4.0 (ghi công tác giả, không dùng thương mại).
Ảnh không được đưa vào repo.
