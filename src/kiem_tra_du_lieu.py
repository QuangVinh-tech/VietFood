import sys, collections
from doc_anh_zip import doc_zip

if __name__ == '__main__':
    anh, bo_qua = doc_zip(sys.argv[1])
    ra = [f'Tổng số ảnh đọc được: {len(anh)}', f'File bỏ qua: {len(bo_qua)}', '', 'SỐ ẢNH THEO MÓN:']
    dem = collections.Counter(a['lop'] for a in anh)
    ra += [f'  {lop}: {n}' for lop, n in sorted(dem.items())]
    nhom = collections.defaultdict(list)
    for a in anh:
        nhom[a['hash']].append(a)
    trung = [g for g in nhom.values() if len(g) > 1]
    ra += ['', f'Nhóm ảnh trùng hoặc gần trùng: {len(trung)}',
           f'Trong đó trùng giữa hai món khác nhau: {sum(len({a["lop"] for a in g}) > 1 for g in trung)}',
           f'Ảnh nhỏ hơn 224 px: {sum(min(a["rong"], a["cao"]) < 224 for a in anh)}', '',
           'ĐƯỜNG DẪN MẪU:'] + ['  ' + a['path'] for a in anh[::max(1, len(anh)//15)][:15]]
    ra += ['', 'FILE BỎ QUA (tối đa 20):'] + [f'  {p} - {ly_do}' for p, ly_do in bo_qua[:20]]
    van_ban = '\n'.join(ra)
    open('bao_cao_du_lieu.txt', 'w', encoding='utf-8').write(van_ban)
    print(van_ban.encode('utf-8', 'replace').decode('utf-8'))
