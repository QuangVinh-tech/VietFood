import sys, csv
import torch
from torch.utils.data import DataLoader, Dataset
from torchvision import datasets
from pathlib import Path
from huan_luyen import tao_mo_hinh, tf_eval, doc_anh, du_doan

class AnhNgoai(Dataset):
    def __init__(self, ds): self.ds = ds
    def __len__(self): return len(self.ds)
    def __getitem__(self, i): return tf_eval(doc_anh(self.ds[i])), 0

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    ten = sys.argv[1] if len(sys.argv) > 1 else 'efficientnet_b0'
    val = datasets.ImageFolder('data/val', tf_eval, loader=doc_anh)
    m = tao_mo_hinh(ten, len(val.classes), False)
    m.load_state_dict(torch.load(f'ket_qua/{ten}/tot_nhat.pt', map_location='cpu', weights_only=True))
    # Chia đôi ảnh ngoài danh mục: một nửa để chọn ngưỡng, một nửa để báo cáo
    ngoai = sorted(p for p in Path('data/ngoai_danh_muc').rglob('*') if p.is_file())
    P, Y = du_doan(m, DataLoader(val, 32), 'cpu')
    conf, pred = P.max(1)
    nua = [du_doan(m, DataLoader(AnhNgoai(ngoai[i::2]), 32), 'cpu')[0].max(1).values for i in (0, 1)]
    print(f'Ảnh trong danh mục (val): {len(val)}; ảnh ngoài danh mục: {len(ngoai)}\n')
    print('Ngưỡng | Món đúng danh mục được nhận | Đúng tên trong số được nhận | Món lạ bị từ chối (chọn) | Món lạ bị từ chối (báo cáo)')
    for t in (0.35, 0.5, 0.6, 0.7, 0.8, 0.9):
        nhan = conf >= t
        dung = (pred == Y)[nhan].float().mean().item() if nhan.any() else 0
        a, b = ((c < t).float().mean().item() for c in nua)
        print(f' {t:.2f}  |  {nhan.float().mean():.1%}  |  {dung:.1%}  |  {a:.1%}  |  {b:.1%}')
    with open(f'ket_qua/{ten}/ma_tran_nham_lan.csv', encoding='utf-8-sig') as f:
        hang = list(csv.reader(f))
    lop = hang[0][1:]
    nham = sorted(((int(v), h[0], lop[j]) for h in hang[1:] for j, v in enumerate(h[1:]) if h[0] != lop[j]), reverse=True)
    print('\nCác cặp dễ nhầm nhất (tập test):')
    for n, that, doan in nham[:6]:
        print(f'  {that} bị đoán thành {doan}: {n} ảnh')

if __name__ == '__main__':
    main()
