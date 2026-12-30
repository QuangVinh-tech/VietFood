import argparse, json, time, csv
from pathlib import Path
import torch, torch.nn as nn, torch.nn.functional as F
from torch.utils.data import DataLoader
from torchvision import datasets, models, transforms as T
from PIL import ImageOps

MEAN, STD = [0.485, 0.456, 0.406], [0.229, 0.224, 0.225]
tf_train = T.Compose([T.RandomResizedCrop(224, scale=(0.7, 1)), T.RandomHorizontalFlip(),
                      T.RandomRotation(15), T.ColorJitter(0.2, 0.2, 0.2), T.ToTensor(), T.Normalize(MEAN, STD)])
tf_eval = T.Compose([T.Resize((224, 224)), T.ToTensor(), T.Normalize(MEAN, STD)])

def doc_anh(p):
    return ImageOps.exif_transpose(datasets.folder.pil_loader(p))

def tao_mo_hinh(ten, so_lop, pretrained):
    if ten == 'mobilenet_v2':
        m = models.mobilenet_v2(weights=models.MobileNet_V2_Weights.DEFAULT if pretrained else None)
    else:
        m = models.efficientnet_b0(weights=models.EfficientNet_B0_Weights.DEFAULT if pretrained else None)
    m.classifier[1] = nn.Linear(m.classifier[1].in_features, so_lop)
    return m

class XuatONNX(nn.Module):
    """Trả thêm bản đồ kích hoạt theo lớp để làm Grad-CAM trên máy chủ."""
    def __init__(self, m):
        super().__init__(); self.m = m
    def forward(self, x):
        dac_trung = self.m.features(x)
        logits = self.m.classifier(dac_trung.mean((2, 3)))
        cam = F.conv2d(dac_trung, self.m.classifier[1].weight[:, :, None, None])
        return logits, cam

@torch.no_grad()
def du_doan(m, loader, dev):
    m.eval(); P, Y = [], []
    for x, y in loader:
        P.append(m(x.to(dev)).softmax(1).cpu()); Y.append(y)
    return torch.cat(P), torch.cat(Y)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--model', choices=['mobilenet_v2', 'efficientnet_b0'], required=True)
    ap.add_argument('--epochs-dau', type=int, default=5, help='số epoch chỉ huấn luyện lớp phân loại')
    ap.add_argument('--epochs-tinh-chinh', type=int, default=10)
    ap.add_argument('--batch', type=int, default=32)
    ap.add_argument('--khong-pretrained', action='store_true', help='chỉ dùng để chạy thử')
    a = ap.parse_args()
    torch.manual_seed(42)
    dev = 'cuda' if torch.cuda.is_available() else 'cpu'
    ds = {k: datasets.ImageFolder(f'data/{k}', tf_train if k == 'train' else tf_eval, loader=doc_anh)
          for k in ('train', 'val', 'test')}
    dl = {k: DataLoader(v, a.batch, shuffle=k == 'train') for k, v in ds.items()}
    lop = ds['train'].classes
    m = tao_mo_hinh(a.model, len(lop), not a.khong_pretrained).to(dev)
    ra = Path('ket_qua') / a.model; ra.mkdir(parents=True, exist_ok=True)
    tot_nhat = -1
    for giai_doan, so_epoch, lr in (('lớp phân loại', a.epochs_dau, 1e-3), ('tinh chỉnh', a.epochs_tinh_chinh, 1e-4)):
        for p in m.features.parameters():
            p.requires_grad = False
        if giai_doan == 'tinh chỉnh':
            m.load_state_dict(torch.load(ra / 'tot_nhat.pt', map_location=dev, weights_only=True))
            for p in m.features[-3:].parameters():
                p.requires_grad = True
        opt = torch.optim.Adam([p for p in m.parameters() if p.requires_grad], lr=lr)
        for e in range(so_epoch):
            m.train()
            m.features.eval()                       # giữ nguyên BatchNorm của phần đóng băng
            if giai_doan == 'tinh chỉnh':
                m.features[-3:].train()
            tong = 0
            for x, y in dl['train']:
                loss = F.cross_entropy(m(x.to(dev)), y.to(dev))
                opt.zero_grad(); loss.backward(); opt.step()
                tong += loss.item() * len(y)
            P, Y = du_doan(m, dl['val'], dev)
            acc = (P.argmax(1) == Y).float().mean().item()
            print(f'[{giai_doan}] epoch {e+1}: loss {tong/len(ds["train"]):.3f}, val top-1 {acc:.3f}')
            if acc > tot_nhat:
                tot_nhat = acc; torch.save(m.state_dict(), ra / 'tot_nhat.pt')
    m.load_state_dict(torch.load(ra / 'tot_nhat.pt', map_location=dev, weights_only=True))

    # Ngưỡng tin cậy: chọn trên tập val (ngưỡng nhỏ nhất để phần được chấp nhận đúng >= 90%)
    P, Y = du_doan(m, dl['val'], dev)
    conf, pred = P.max(1)
    nguong = next((t / 100 for t in range(30, 96, 5)
                   if (conf >= t / 100).any() and (pred == Y)[conf >= t / 100].float().mean() >= 0.9), None)

    P, Y = du_doan(m, dl['test'], dev)
    pred = P.argmax(1); n = len(lop)
    cm = torch.zeros(n, n, dtype=torch.int)
    for y, p in zip(Y, pred):
        cm[y, p] += 1
    f1 = (2 * cm.diag().float() / (cm.sum(0) + cm.sum(1)).clamp(min=1)).mean().item()
    with open(ra / 'ma_tran_nham_lan.csv', 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f); w.writerow(['thật \\ đoán'] + lop)
        for ten, hang in zip(lop, cm.tolist()):
            w.writerow([ten] + hang)

    m.cpu().eval(); x = torch.randn(1, 3, 224, 224)
    with torch.no_grad():
        m(x); t0 = time.perf_counter()
        for _ in range(20):
            m(x)
        ms = (time.perf_counter() - t0) / 20 * 1000
    torch.onnx.export(XuatONNX(m), x, str(ra / 'mo_hinh.onnx'), input_names=['anh'],
                      output_names=['logits', 'cam'], opset_version=17, dynamo=False)
    kq = dict(model=a.model, top1=(pred == Y).float().mean().item(),
              top3=(P.topk(min(3, n), 1).indices == Y[:, None]).any(1).float().mean().item(),
              macro_f1=f1, kich_thuoc_MB=(ra / 'mo_hinh.onnx').stat().st_size / 1e6,
              suy_luan_cpu_ms=ms, nguong_tin_cay=nguong, lop=lop, mean=MEAN, std=STD, kich_thuoc_anh=224)
    (ra / 'ket_qua.json').write_text(json.dumps(kq, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps({k: v for k, v in kq.items() if k not in ('lop', 'mean', 'std')}, indent=2))

if __name__ == '__main__':
    main()
