# python3 absensi.py picturesDir out.xlsx : one-year posting log for three accounts. Dropdown chips, charts and links are added in Google Sheets.
import sys, json, datetime as dt, calendar, os
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.formatting.rule import FormulaRule
from openpyxl.drawing.image import Image
from openpyxl.drawing.spreadsheet_drawing import OneCellAnchor, AnchorMarker
from openpyxl.drawing.xdr import XDRPositiveSize2D
from openpyxl.comments import Comment
from openpyxl.utils import get_column_letter as L
P, OUT = sys.argv[1], sys.argv[2]; R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'); Y = 2027
HARI = ['Senin', 'Selasa', 'Rabu', 'Kamis', 'Jumat', 'Sabtu', 'Minggu']; BLN = ['Januari', 'Februari', 'Maret', 'April', 'Mei', 'Juni', 'Juli', 'Agustus', 'September', 'Oktober', 'November', 'Desember']
INK, MUT, LINE, CREAM, YEL = '4A4458', '857D93', 'EBE4EE', 'FFFAF5', 'FFF6CC'
AK = [dict(t='NARUMISA', n='Narumisa', s='Sewa kebaya Jogja', d='C2447A', m='F9BCD2', f='FDE9F0', row=6, pic='narumisa', mulai=dt.date(Y, 1, 1), pf='IG + TIKTOK', jam=['21:00'] * 7, jenis=['DETAIL KEBAYA', 'STYLING', 'TIPS KEBAYA', 'KOLEKSI KEBAYA', 'TESTIMONI', 'CINEMATIC', 'BEHIND THE SCENE']),
      dict(t='ATAP LANGIT', n='Atap Langit', s='Kolam renang', d='24749F', m='B3DDF5', f='E6F5FD', row=7, pic='atap', mulai=dt.date(Y, 1, 1), pf='IG', jam=['22:00'] * 7, jenis=['POSTER INFO', 'FASILITAS', 'TIPS RENANG', 'SUASANA KOLAM', 'KESERUAN', 'CINEMATIC', 'TESTIMONI']),
      dict(t='OBARA', n='Obara', s='Pemancingan', d='35803F', m='BFE3BC', f='E9F6E7', row=8, pic='obara', mulai=dt.date(Y, 1, 4), pf='IG', jam=['17:00', '17:00', '11:00', '19:00', '17:00', '19:00', '16:00'], jenis=['UMPAN HOT', 'SEWA ALAT', 'MENU', 'SUASANA', 'POSTER JACKPOT', 'CINEMATIC', 'NARIK IKAN'])]
ABS = [('HADIR', '✓', 'CDEFCF', '1E6B33', 'Sudah diposting sebelum lewat jam 00.00'), ('TELAT', '!', 'FFDDB5', '8A4300', 'Diposting sesudah lewat jam 00.00'), ('BOLOS', '✗', 'FFCACA', 'A31D1D', 'Harinya sudah lewat, tapi status belum POSTED'), ('HARI INI', '★', 'FFF1A6', '6B5300', 'Jatah hari ini, masih ditunggu'), ('SIAP', '•', 'D6ECFA', '1F5E86', 'Sudah dijadwalkan untuk hari yang belum tiba'), ('LIBUR', '–', 'E6DEFB', '5B43A0', 'Sengaja tidak posting, tidak dihitung')]
fill = lambda c: PatternFill('solid', start_color=c, end_color=c); F = lambda s=10, b=False, c=INK, n='Nunito': Font(name=n, size=s, bold=b, color=c); H = lambda s, c=INK: F(s, True, c, 'Fredoka')
ln = Side(style='thin', color=LINE); BOX = Border(left=ln, right=ln, top=ln, bottom=ln); mid = lambda w=True: Alignment(horizontal='center', vertical='center', wrap_text=w); lef = lambda i=0, w=True, v='center': Alignment(horizontal='left', vertical=v, wrap_text=w, indent=i)
wb = Workbook(); wb.remove(wb.active); REK, KAL = wb.create_sheet('REKAP'), wb.create_sheet('KALENDER'); AS = [wb.create_sheet(a['t']) for a in AK]; SET = wb.create_sheet('SETTING')
def put(ws, c, v=None, f=None, bg=None, al=None, bd=None, nf=None):
    x = ws[c]
    if v is not None: x.value = v
    if f: x.font = f
    if bg: x.fill = fill(bg)
    if al: x.alignment = al
    if bd: x.border = bd
    if nf: x.number_format = nf
    return x
def dims(ws, cols, rows):
    for k, w in cols.items(): ws.column_dimensions[k].width = (w - 5) / 7 + .71
    for k, h in rows.items(): ws.row_dimensions[k].height = h * .75
def paint(ws, r1, c1, r2, c2, bg=None, bd=None):
    for r in range(r1, r2 + 1):
        for c in range(c1, c2 + 1):
            x = ws.cell(r, c)
            if bg: x.fill = fill(bg)
            if bd: x.border = bd
def pic(ws, f, col, row, x, y, w, h):
    i = Image(f); e = 9525; i.anchor = OneCellAnchor(_from=AnchorMarker(col=col, colOff=int(x * e), row=row, rowOff=int(y * e)), ext=XDRPositiveSize2D(int(w * e), int(h * e))); ws.add_image(i)
def cf(ws, rng, formula, bg, fg, b=True): ws.conditional_formatting.add(rng, FormulaRule(formula=[formula], fill=PatternFill(bgColor=bg, fill_type='solid', start_color=bg, end_color=bg), font=Font(color=fg, bold=b)))
tm = lambda s: dt.time(*map(int, s.split(':')))
# month rows: one band per month, then its days
ROW = {}; BAND = {}; r = 4
for m in range(1, 13):
    BAND[m] = r; r += 1
    for d in range(1, calendar.monthrange(Y, m)[1] + 1): ROW[dt.date(Y, m, d)] = r; r += 1
LAST = r - 1
# ---------- SETTING
ws = SET; ws.sheet_view.showGridLines = False; dims(ws, {'A': 20, 'B': 190, 'C': 130, 'D': 140, **{L(c): 142 for c in range(5, 12)}}, {1: 100, 2: 28, 3: 12, 5: 32, 6: 34, 7: 34, 8: 34, 9: 16, 11: 32, 12: 34, 13: 34, 14: 34, 15: 16})
paint(ws, 1, 1, 2, 11, 'F3ECFB'); put(ws, 'B1', 'Setting absensi', H(26, '5B43A0'), al=lef(w=False)); put(ws, 'B2', 'Kotak kuning boleh diganti. Semua tab ikut berubah.', F(11, c='6F5BA8'), al=lef(w=False)); pic(ws, P + '/grup.png', 7, 0, 20, 4, 350, 92)
def head(r, cols, c='5B43A0', bg='E6DEFB'):
    for c0, t in cols.items(): put(ws, f'{c0}{r}', t, F(10, True, c), bg, mid(), BOX)
put(ws, 'B4', 'Jam posting', H(15), al=lef(w=False)); head(5, {'B': 'Akun', 'C': 'Mulai absen', 'D': 'Platform', **{L(5 + i): h for i, h in enumerate(HARI)}})
put(ws, 'B10', 'Jenis konten per hari', H(15), al=lef(w=False)); head(11, {'B': 'Akun', 'C': '', 'D': '', **{L(5 + i): h for i, h in enumerate(HARI)}}); ws.merge_cells('B11:D11')
for i, a in enumerate(AK):
    r = a['row']; put(ws, f'B{r}', a['n'], H(13, a['d']), a['f'], lef(1), BOX); put(ws, f'C{r}', a['mulai'], F(10, True), YEL, mid(), BOX, 'd mmm yyyy'); put(ws, f'D{r}', a['pf'], F(10, True), YEL, mid(), BOX)
    put(ws, f'B{r+6}', f'=B{r}', H(13, a['d']), a['f'], lef(1), BOX); paint(ws, r + 6, 2, r + 6, 4, a['f'], BOX); ws.merge_cells(f'B{r+6}:D{r+6}')
    for k in range(7): put(ws, f'{L(5+k)}{r}', tm(a['jam'][k]), F(11, True), YEL, mid(), BOX, 'hh:mm'); put(ws, f'{L(5+k)}{r+6}', a['jenis'][k], F(9, True), YEL, mid(), BOX)
put(ws, 'B16', 'Aturan absen', H(15), al=lef(w=False))
for r, (k, v, nf, t) in enumerate([('Tahun', Y, '0', 'Tanggal di tab akun dibuat untuk tahun ini, jadi jangan diganti'), ('Jam dini hari', dt.time(4, 0), 'hh:mm', 'Jam upload 00.01 sampai jam ini dihitung TELAT, karena batasnya 00.00'), ('Utang kalau BOLOS', 2, '0', 'Jumlah konten yang harus dibayar, sesuai aturan 2 kali lipat'), ('Utang kalau TELAT', 1, '0', 'Satu konten sudah diposting telat, jadi tinggal satu lagi')], 17):
    put(ws, f'B{r}', k, F(10, True), al=lef(1), bd=BOX); put(ws, f'C{r}', v, F(11, True), YEL if r > 17 else 'FFFFFF', mid(), BOX, nf); put(ws, f'D{r}', t, F(10, c=MUT), al=lef(1, False)); ws.row_dimensions[r].height = 24
put(ws, 'B22', 'Arti absen', H(15), al=lef(w=False)); head(23, {'B': 'Absen', 'C': 'Tanda', 'D': 'Artinya'}); paint(ws, 23, 4, 23, 8, 'E6DEFB'); ws.merge_cells('D23:H23')
for r, (k, s, bg, fg, t) in enumerate(ABS, 24): put(ws, f'B{r}', k, F(10, True, fg), bg, mid(), BOX); put(ws, f'C{r}', s, F(12, True, fg), bg, mid(), BOX); put(ws, f'D{r}', t, F(10), al=lef(1, False)); ws.row_dimensions[r].height = 24
put(ws, 'B31', 'Cara pakai', H(15), al=lef(w=False))
for r, t in enumerate(['1. Buka tab akunnya, klik "Ke hari ini" di kiri atas.', '2. Isi foto, link referensi, dan caption. Jenis konten, platform, dan jam sudah terisi dari tab ini, tapi boleh diganti per hari.', '3. Sesudah posting, ganti Status jadi POSTED dan isi Jam upload, contoh 21:05 atau 21.05. Kolom Absen terisi sendiri.', '4. Kalau diposting lewat 00.00, pilih DELAYED atau tulis jam aslinya, contoh 00:30.', '5. Lewat tengah malam belum POSTED? Hari itu jadi BOLOS dan utang konten bertambah.', '6. Sudah posting konten tambahan buat bayar utang? Tulis jumlahnya di kolom Bayar utang.'], 32): put(ws, f'B{r}', t, F(10.5), al=lef(1, False)); ws.row_dimensions[r].height = 23
# ---------- account tabs
plan = {dt.date.fromisoformat(p['tgl']): p for p in json.load(open(R + '/source/notion/plan.json'))}
COL = [('Hari', 76), ('Tanggal', 78), ('Jam posting', 92), ('Jenis konten', 160), ('Foto', 112), ('Link referensi', 160), ('Platform', 126), ('Status', 158), ('Jam upload', 90), ('Absen', 96), ('Caption', 440), ('Link postingan', 160), ('Bayar utang', 94), ('Catatan', 210)]
for a, ws in zip(AK, AS):
    ar = a['row']; ws.sheet_view.showGridLines = False; ws.sheet_properties.tabColor = a['d']; n = len(COL)
    dims(ws, {L(i + 1): w for i, (_, w) in enumerate(COL)}, {1: 72, 2: 28, 3: 34}); paint(ws, 1, 1, 2, n, a['f']); pic(ws, f"{P}/{a['pic']}.png", 0, 0, 8, 4, 136, 67)
    put(ws, 'C1', f"=SETTING!$B${ar}", H(26, a['d']), al=lef(w=False)); put(ws, 'H1', f'="Hadir "&COUNTIF($J$4:$J,"HADIR")&"   Telat "&COUNTIF($J$4:$J,"TELAT")&"   Bolos "&COUNTIF($J$4:$J,"BOLOS")'.replace('$J$4:$J,', f'$J$4:$J${LAST},'), F(11, True, a['d']), al=lef(w=False)); put(ws, 'K1', a['s'] + ', jadwal posting 2027', F(11, c=a['d']), al=lef(w=False))
    put(ws, 'A2', 'Ke hari ini', F(10, True, a['d']), al=lef(1, False)); put(ws, 'D2', 'Bulan', F(10, True, a['d']), al=lef(w=False))
    for i, (t, _) in enumerate(COL): put(ws, f'{L(i+1)}3', t, F(10, True, 'FFFFFF'), a['d'], mid(), Border(left=Side(style='thin', color=a['m']), right=Side(style='thin', color=a['m'])))
    for c, t in (('I3', 'Ketik jam asli kamu posting, contoh 21:05'), ('J3', 'Terisi sendiri dari Status dan Jam upload. Jangan diketik.'), ('M3', 'Jumlah konten tambahan yang kamu posting hari itu buat bayar utang'), ('E3', 'Klik selnya, lalu Sisipkan > Gambar > Gambar di dalam sel')): ws[c].comment = Comment(t, 'Absensi')
    for m, r in BAND.items():
        paint(ws, r, 1, r, n, a['m']); put(ws, f'A{r}', BLN[m - 1], H(15, a['d']), al=lef(1, False)); ws.row_dimensions[r].height = 24
    for d, r in ROW.items():
        ws.row_dimensions[r].height = 96 * .75
        for c in range(1, n + 1): x = ws.cell(r, c); x.border = BOX; x.font = F(10); x.alignment = mid()
        put(ws, f'B{r}', d, F(12, True), nf='d mmm'); put(ws, f'A{r}', f'=INDEX(SETTING!$E$5:$K$5,WEEKDAY($B{r},2))', F(10, c=MUT))
        put(ws, f'C{r}', f'=INDEX(SETTING!$E${ar}:$K${ar},WEEKDAY($B{r},2))', F(13, True, a['d'], 'Fredoka'), nf='hh:mm'); put(ws, f'D{r}', f'=INDEX(SETTING!$E${ar+6}:$K${ar+6},WEEKDAY($B{r},2))', F(9, True)); put(ws, f'G{r}', f'=SETTING!$D${ar}', F(9, True)); put(ws, f'H{r}', 'BELUM', F(9, True)); put(ws, f'I{r}', nf='@', f=F(12, True), bg='FFFCEB')
        put(ws, f'J{r}', f'=IF($B{r}<SETTING!$C${ar},"",IF($H{r}="LIBUR","LIBUR",IF($H{r}="DELAYED","TELAT",IF(OR($H{r}="POSTED",$H{r}="SCHEDULED POSTED"),IF($B{r}>TODAY(),"SIAP",IF(AND(IFERROR(TIMEVALUE(SUBSTITUTE($I{r},".",":")),0)>0,IFERROR(TIMEVALUE(SUBSTITUTE($I{r},".",":")),0)<SETTING!$C$18),"TELAT","HADIR")),IF($B{r}<TODAY(),"BOLOS",IF($B{r}=TODAY(),"HARI INI",""))))))', F(10, True))
        ws[f'K{r}'].alignment = Alignment(horizontal='left', vertical='center', wrap_text=True, indent=1); ws[f'N{r}'].alignment = lef(1); ws[f'M{r}'].number_format = '0'
        if a['t'] == 'OBARA' and d in plan:
            p = plan[d]; ws[f'K{r}'].value = p['caption_full']; ws[f'H{r}'].value = 'EDITED' if p['status'] == 'Siap post' else 'BELUM'; ws[f'N{r}'].value = ('Masih kurang: ' + p['butuh']) if p.get('butuh') else 'File sudah jadi, tinggal diposting'; ws[f'K{r}'].font = F(9); ws[f'K{r}'].alignment = lef(1, v='top'); ws.row_dimensions[r].height = {6: 270, 8: 310}.get(d.day, 250) * .75
    D = f'A4:B{LAST}'; cf(ws, D, '$B4=TODAY()', 'FFE98A', '5A4500'); cf(ws, D, 'AND($B4<>"",WEEKDAY($B4,2)=7)', 'FFF0F0', 'C0392B')
    for k, s, bg, fg, _ in ABS: cf(ws, f'J4:J{LAST}', f'$J4="{k}"', bg, fg)
    ws.freeze_panes = 'C4'
if True:
    ws = AS[2]; from PIL import Image as I2
    for d, f in ((dt.date(Y, 1, 8), 'Obara_Hadiah_dan_Jam_Buka_Estetik_V2/Obara_Hadiah_Jackpot_Estetik_V2.jpg'), (dt.date(Y, 1, 9), 'Obara_Video_Des26/Cover_Video_4.jpg')):
        im = I2.open(f'{R}/{f}').convert('RGB'); im.thumbnail((220, 168)); q = f'{P}/th_{d.day}.jpg'; im.save(q, quality=88); w, h = im.size; pic(ws, q, 4, ROW[d] - 1, (112 - w / 2) / 2, ({8: 310}.get(d.day, 250) - h / 2) / 2, w / 2, h / 2)
# ---------- KALENDER
ws = KAL; ws.sheet_view.showGridLines = False; ws.sheet_properties.tabColor = 'F2B84B'; dims(ws, {'A': 20, **{L(c): 152 for c in range(2, 9)}, 'I': 20}, {1: 100, 2: 40, 3: 30, 4: 10, 5: 32})
paint(ws, 1, 1, 3, 9, 'FFF3DC'); put(ws, 'B1', 'Kalender posting', H(26, 'B26B00'), al=lef(w=False)); pic(ws, P + '/grup.png', 5, 0, 60, 4, 350, 92)
put(ws, 'B2', 'Pilih bulan', F(11, True, 'B26B00'), al=Alignment(horizontal='right', vertical='center')); put(ws, 'C2', 'BULAN INI', F(11, True), YEL, mid(), BOX); ws.merge_cells('D2:F2'); put(ws, 'D2', '=DATE(SETTING!$C$17,IF($C$2="BULAN INI",MONTH(TODAY()),MATCH($C$2,REKAP!$B$13:$B$24,0)),1)', H(20, 'B26B00'), al=lef(1, False), nf='mmmm yyyy')
put(ws, 'B3', '✓ hadir    ! telat    ✗ bolos    ★ hari ini    • belum waktunya    – libur', F(10, c='8A6420'), al=lef(w=False))
for i, h in enumerate(HARI): put(ws, f'{L(2+i)}5', h, F(11, True, 'FFFFFF'), 'E89A2C' if i < 6 else 'E2695F', mid(), BOX)
for w in range(6):
    r = 6 + w * 4; ws.row_dimensions[r].height = 21; top = Side(style='thin', color='D9CBB8')
    for j in range(1, 4): ws.row_dimensions[r + j].height = 18
    for i in range(7):
        c = L(2 + i); v = '=$D$2-WEEKDAY($D$2,2)+1' if w == i == 0 else (f'={L(1+i)}{r}+1' if i else f'=H{r-4}+1')
        put(ws, f'{c}{r}', v, H(13, INK if i < 6 else 'D9483B'), 'FFFFFF', lef(1), Border(left=top, right=top, top=top), 'd')
        for j, a in enumerate(AK, 1):
            T = f"'{a['t']}'"; k = f'MATCH({c}${r},{T}!$B$1:$B${LAST},0)'; s = f'INDEX({T}!$J$1:$J${LAST},{k})'
            put(ws, f'{c}{r+j}', f'=IF(OR(MONTH({c}${r})<>MONTH($D$2),{c}${r}<SETTING!$C${a["row"]}),"",IFERROR(VLOOKUP({s},SETTING!$B$24:$C$29,2,FALSE),"•")&" "&TEXT(INDEX({T}!$C$1:$C${LAST},{k}),"hh:mm")&" "&SETTING!$B${a["row"]})', F(10, c=MUT), 'FFFFFF', lef(1, False), Border(left=top, right=top, bottom=top if j == 3 else None))
cf(ws, 'B6:H29', 'MONTH(INDEX(B$1:B$29,6+4*INT((ROW()-6)/4)))<>MONTH($D$2)', 'F7F4F1', 'F7F4F1', False)
for w in range(6): r = 6 + w * 4; cf(ws, f'B{r}:H{r}', f'B{r}=TODAY()', 'FFE98A', '5A4500')
for w in range(6):
    for j, a in enumerate(AK, 1): r = 6 + w * 4 + j; cf(ws, f'B{r}:H{r}', f'LEFT(B{r},1)="✓"', a['m'], a['d'])
for s, bg, fg in (('✗', 'FFCACA', 'A31D1D'), ('!', 'FFDDB5', '8A4300'), ('★', 'FFF1A6', '6B5300'), ('–', 'E6DEFB', '5B43A0')): cf(ws, 'B6:H29', f'LEFT(B6,1)="{s}"', bg, fg)
ws.freeze_panes = 'A6'
# ---------- REKAP
ws = REK; ws.sheet_view.showGridLines = False; ws.sheet_properties.tabColor = '8E6BD1'; dims(ws, {'A': 20, 'B': 150, **{L(c): 31 for c in range(3, 34)}, 'AH': 20}, {1: 100, 2: 28, 3: 14, 4: 38, 5: 42, 6: 34, 7: 34, 8: 34, 9: 18, 11: 32, 12: 26})
paint(ws, 1, 1, 2, 34, 'F3ECFB'); put(ws, 'B1', '="Absensi konten "&SETTING!C17', H(28, '5B43A0'), al=lef(w=False)); pic(ws, P + '/grup.png', 21, 0, 10, 4, 350, 92)
put(ws, 'B2', '="Hari ini "&INDEX(SETTING!E5:K5,WEEKDAY(TODAY(),2))&", "&DAY(TODAY())&" "&INDEX(B13:B24,MONTH(TODAY()))&" "&YEAR(TODAY())&". Batas posting jam 00.00."', F(12, True, '6F5BA8'), al=lef(w=False))
G = [(3, 12), (13, 22), (23, 33)]
for r, t in ((5, 'Absen hari ini'), (6, 'Jam posting'), (7, 'Kehadiran'), (8, 'Utang konten')): put(ws, f'B{r}', t, F(11, True), 'FAF7FD', lef(1), BOX)
put(ws, 'B10', 'Rekap per bulan', H(16), al=lef(w=False)); put(ws, 'B12', 'Bulan', F(10, True, '5B43A0'), 'E6DEFB', mid(), BOX); put(ws, 'B11', '', bg='E6DEFB', bd=BOX)
for i, m in enumerate(BLN): put(ws, f'B{13+i}', m, F(11, True), 'FFFFFF' if i % 2 else 'FAF7FD', lef(1), BOX); ws.row_dimensions[13 + i].height = 19.5
put(ws, 'B25', 'Setahun', F(11, True, '5B43A0'), 'E6DEFB', lef(1), BOX); ws.row_dimensions[25].height = 21
def mrg(r, c1, c2, v, f, bg, nf=None): paint(ws, r, c1, r, c2, bg, BOX); ws.merge_cells(start_row=r, start_column=c1, end_row=r, end_column=c2); put(ws, f'{L(c1)}{r}', v, f, bg, mid(), BOX, nf)
for a, (c1, c2) in zip(AK, G):
    T = f"'{a['t']}'"; J, B = f'{T}!$J$4:$J${LAST}', f'{T}!$B$4:$B${LAST}'; h, t, b, g = c1, c1 + 2, c1 + 4, c1 + 6
    mrg(4, c1, c2, f"=SETTING!$B${a['row']}", H(17, 'FFFFFF'), a['d'])
    mrg(5, c1, c2, f'=IFERROR(IF(INDEX({J},MATCH(TODAY(),{B},0))="","BELUM MULAI",INDEX({J},MATCH(TODAY(),{B},0))),"")', H(17, a['d']), a['f']); mrg(6, c1, c2, f"=IFERROR(INDEX({T}!$C$4:$C${LAST},MATCH(TODAY(),{B},0)),\"\")", F(13, True, a['d']), 'FFFFFF', 'hh:mm')
    mrg(7, c1, c2, f'=IF({L(h)}25+{L(t)}25+{L(b)}25=0,"Belum ada",{L(h)}25/({L(h)}25+{L(t)}25+{L(b)}25))', F(13, True, a['d']), 'FFFFFF', '0%'); mrg(8, c1, c2, f"=MAX(0,{L(b)}25*SETTING!$C$19+{L(t)}25*SETTING!$C$20-SUM({T}!$M$4:$M${LAST}))", F(13, True, a['d']), 'FFFFFF', '0" konten"')
    mrg(11, c1, c2, f"=SETTING!$B${a['row']}", H(14, a['d']), a['m'])
    for c, e, x in ((h, h + 1, 'HADIR'), (t, t + 1, 'TELAT'), (b, b + 1, 'BOLOS')):
        mrg(12, c, e, x, F(9, True, a['d']), a['f'])
        for i in range(12): mrg(13 + i, c, e, f'=COUNTIFS({J},{L(c)}$12,{B},">="&DATE(SETTING!$C$17,ROW()-12,1),{B},"<"&DATE(SETTING!$C$17,ROW()-11,1))', F(11, True), 'FFFFFF' if i % 2 else 'FAF7FD', '0;-0;"-"')
        mrg(25, c, e, f'=SUM({L(c)}13:{L(c)}24)', F(11, True, a['d']), a['f'], '0;-0;"-"')
    mrg(12, g, c2, 'KEHADIRAN', F(9, True, a['d']), a['f'])
    for i in range(13): r = 13 + i; mrg(r, g, c2, f'=IF({L(h)}{r}+{L(t)}{r}+{L(b)}{r}=0,"",REPT("♥",ROUND(5*{L(h)}{r}/({L(h)}{r}+{L(t)}{r}+{L(b)}{r}),0))&REPT("♡",5-ROUND(5*{L(h)}{r}/({L(h)}{r}+{L(t)}{r}+{L(b)}{r}),0))&" "&TEXT({L(h)}{r}/({L(h)}{r}+{L(t)}{r}+{L(b)}{r}),"0%"))', F(10, True, a['d']), a['f'] if i == 12 else ('FFFFFF' if i % 2 else 'FAF7FD'), '0%')
    for k, s, bg, fg, _ in ABS: cf(ws, f'{L(c1)}5:{L(c2)}5', f'${L(c1)}$5="{k}"', bg, fg)
ws.row_dimensions[26].height = 13; put(ws, 'B27', 'Absen setahun', H(16), al=lef(w=False)); put(ws, 'I27', '✓ hadir    ! telat    ✗ bolos    ★ hari ini    • dijadwalkan    – libur', F(10, c=MUT), al=lef(w=False))
for q, a in enumerate(AK):
    r0 = 28 + q * 14; T = f"'{a['t']}'"; put(ws, f'B{r0}', f"=SETTING!$B${a['row']}", H(14, 'FFFFFF'), a['d'], mid(), BOX); ws.row_dimensions[r0].height = 20
    for d in range(1, 32): put(ws, f'{L(2+d)}{r0}', d, F(9, True, 'FFFFFF'), a['d'], mid(), BOX)
    for m in range(12):
        r = r0 + 1 + m; put(ws, f'B{r}', f'=$B{13+m}', F(10, True, a['d']), a['f'], lef(1), BOX); ws.row_dimensions[r].height = 18
        for d in range(1, 32):
            c = L(2 + d); ok = d <= calendar.monthrange(Y, m + 1)[1]
            put(ws, f'{c}{r}', f"=IFERROR(VLOOKUP(INDEX({T}!$J$1:$J${LAST},MATCH(DATE(SETTING!$C$17,{m+1},{c}${r0}),{T}!$B$1:$B${LAST},0)),SETTING!$B$24:$C$29,2,FALSE),\"\")" if ok else None, F(10, True), 'FFFFFF' if ok else 'F0ECF2', mid(), BOX)
    ws.row_dimensions[r0 + 13].height = 10; rng = f'C{r0+1}:AG{r0+12}'; cf(ws, rng, f'C{r0+1}="✓"', a['m'], a['d'])
    for k, s, bg, fg, _ in ABS[1:]: cf(ws, rng, f'C{r0+1}="{s}"', bg, fg)
ws.freeze_panes = 'C3'
for w in (REK, KAL, SET): w.freeze_panes = None if w is not KAL else 'A6'
SET.sheet_properties.tabColor = '9A93A6'; wb.save(OUT); print('LAST', LAST, 'BAND', BAND)
