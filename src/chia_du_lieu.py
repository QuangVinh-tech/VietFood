import sys, random, collections, csv, shutil
from pathlib import Path
from doc_anh_zip import doc_zip

if __name__ == '__main__':
    anh, _ = doc_zip(sys.argv[1])
    dich = Path('data')
    if dich.exists():
        shutil.rmtree(dich)
    nhom = collections.defaultdict(list)
    for a in anh:
        nhom[a['hash']].append(a)
    theo_lop = collections.defaultdict(list)
    for g in nhom.values():
        if len({a['lop'] for a in g}) == 1:          # ảnh trùng giữa 2 món: nhãn không chắc, loại
            theo_lop[g[0]['lop']].append(max(g, key=lambda a: a['rong'] * a['cao']))
    rng = random.Random(42)
    chon = [d.strip() for d in open('danh_sach_mon.txt', encoding='utf-8-sig') if d.strip()]
    thieu = [m for m in chon if m not in theo_lop]
    if thieu:
        sys.exit(f'Không có thư mục ảnh cho: {thieu}. Hãy sửa danh_sach_mon.txt')
    # Món ngoài danh mục: lấy tối đa 30 ảnh mỗi món để thử "không nhận ra món"
    for lop in sorted(set(theo_lop) - set(chon)):
        ds = sorted(theo_lop.pop(lop), key=lambda a: a['md5'])
        thu_muc = dich / 'ngoai_danh_muc' / lop
        thu_muc.mkdir(parents=True, exist_ok=True)
        for a in rng.sample(ds, min(30, len(ds))):
            (thu_muc / (a['md5'] + Path(a['path']).suffix.lower())).write_bytes(a['data'])
    with open('danh_sach_anh.csv', 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['tap', 'mon', 'file_moi', 'file_goc', 'nguon', 'giay_phep'])
        for lop, ds in sorted(theo_lop.items()):
            if len(ds) < 20:
                print(f'BỎ QUA "{lop}": chỉ có {len(ds)} ảnh (cần ít nhất 20)')
                continue
            ds.sort(key=lambda a: a['md5'])
            rng.shuffle(ds)
            n_val = n_test = round(len(ds) * 0.15)
            tap = {'val': ds[:n_val], 'test': ds[n_val:n_val+n_test], 'train': ds[n_val+n_test:]}
            for ten, phan in tap.items():
                thu_muc = dich / ten / lop
                thu_muc.mkdir(parents=True, exist_ok=True)
                for a in phan:
                    moi = thu_muc / (a['md5'] + Path(a['path']).suffix.lower())
                    moi.write_bytes(a['data'])
                    w.writerow([ten, lop, moi.as_posix(), a['path'], '', ''])
            print(f'{lop}: train {len(tap["train"])}, val {n_val}, test {n_test}')
    print('Xong. Ảnh nằm trong thư mục data')
