# python3 rekap.py picturesDir out.xlsx [today as YYYY-MM-DD for a preview] : automatic REKAP tabs, one for Narumisa + Atap Langit and one for Obara.
# The account tabs in the output are stand-ins with the same layout as the live sheets, so the formulas can be checked.
import sys, calendar, datetime as dt
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.formatting.rule import FormulaRule
from openpyxl.drawing.image import Image
from openpyxl.drawing.spreadsheet_drawing import OneCellAnchor, AnchorMarker
from openpyxl.drawing.xdr import XDRPositiveSize2D
from openpyxl.utils import get_column_letter as L
P, OUT = sys.argv[1], sys.argv[2]; PRE = dt.date.fromisoformat(sys.argv[3]) if len(sys.argv) > 3 else None
NOW = f'DATE({PRE.year},{PRE.month},{PRE.day})' if PRE else 'TODAY()'; Y = 2027
BLN = ['Januari', 'Februari', 'Maret', 'April', 'Mei', 'Juni', 'Juli', 'Agustus', 'September', 'Oktober', 'November', 'Desember']
N = dict(t='NARUMISA', n='Narumisa', d='C2447A', m='F9BCD2', f='FDE9F0', pic='narumisa', start=(1, 1), jam='21:00')
A = dict(t='ATAP LANGIT', n='Atap Langit', d='24749F', m='B3DDF5', f='E6F5FD', pic='atap', start=(1, 1), jam='22:00')
B = dict(t='OBARA', n='Obara', d='35803F', m='BFE3BC', f='E9F6E7', pic='obara', start=(1, 4), jam=f'=CHOOSE(WEEKDAY({NOW},2),"17:00","17:00","11:00","19:00","17:00","19:00","16:00")')
fill = lambda c: PatternFill('solid', start_color=c, end_color=c); F = lambda s=10, b=True, c='4A4458', n='Nunito': Font(name=n, size=s, bold=b, color=c); H = lambda s, c='4A4458': F(s, True, c, 'Fredoka')
ln = Side(style='thin', color='EBE4EE'); BOX = Border(left=ln, right=ln, top=ln, bottom=ln); MID = Alignment(horizontal='center', vertical='center'); LEF = Alignment(horizontal='left', vertical='center'); IN = Alignment(horizontal='left', vertical='center', indent=1)
wb = Workbook(); wb.remove(wb.active)
def put(ws, c, v, f, bg=None, al=MID, bd=None, nf=None):
    x = ws[c]; x.value = v; x.font = f; x.alignment = al
    if bg: x.fill = fill(bg)
    if bd: x.border = bd
    if nf: x.number_format = nf
def mrg(ws, r, a, b, v, f, bg, nf=None):
    for c in range(a, b + 1): ws.cell(r, c).fill = fill(bg); ws.cell(r, c).border = BOX
    ws.merge_cells(start_row=r, start_column=a, end_row=r, end_column=b); put(ws, f'{L(a)}{r}', v, f, bg, MID, BOX, nf)
def cf(ws, rng, formula, bg, fg): ws.conditional_formatting.add(rng, FormulaRule(formula=[formula], fill=PatternFill(bgColor=bg, fill_type='solid', start_color=bg, end_color=bg), font=Font(color=fg, bold=True)))
def rekap(title, acc, deep, soft, pale):
    ws = wb.create_sheet(title); ws.sheet_view.showGridLines = False; ws.sheet_properties.tabColor = deep
    for c, w in {'A': 20, 'B': 150, **{L(c): 31 for c in range(3, 34)}, 'AH': 20}.items(): ws.column_dimensions[c].width = (w - 5) / 7 + .71
    for r, h in {1: 100, 2: 30, 3: 14, 4: 38, 5: 42, 6: 34, 7: 34, 8: 18, 9: 30, 10: 32, 11: 26, **{r: 27 for r in range(12, 25)}, 25: 18, 26: 30}.items(): ws.row_dimensions[r].height = h * .75
    for r in (1, 2):
        for c in range(1, 35): ws.cell(r, c).fill = fill(pale)
    put(ws, 'B1', 'Rekap konten 2027', H(28, deep), pale, LEF); put(ws, 'B2', f'="Hari ini "&TEXT({NOW},"dddd, d mmmm yyyy")&". Terisi otomatis, nggak perlu diketik."', F(11, True, deep), pale, LEF)
    for i, a in enumerate(acc):
        im = Image(f"{P}/{a['pic']}.png"); e = 9525; col = 33 - 7 * (len(acc) - i); im.anchor = OneCellAnchor(_from=AnchorMarker(col=col, colOff=0, row=0, rowOff=3 * e), ext=XDRPositiveSize2D(191 * e, 94 * e)); ws.add_image(im)
    for r, t in ((5, 'Hari ini'), (6, 'Jam posting'), (7, 'Kehadiran')): put(ws, f'B{r}', t, F(11), 'FAF7FD', IN, BOX)
    put(ws, 'B9', 'Rekap per bulan', H(16), al=LEF); put(ws, 'B10', None, F(), soft, MID, BOX); put(ws, 'B11', 'Bulan', F(10, True, deep), soft, MID, BOX)
    for i, m in enumerate(BLN): put(ws, f'B{12+i}', m, F(11), 'FFFFFF' if i % 2 else 'FAF7FD', IN, BOX)
    put(ws, 'B24', 'Setahun', F(11, True, deep), soft, IN, BOX)
    G = [(3, 17, 3), (18, 33, 3)] if len(acc) == 2 else [(3, 33, 6)]
    for a, (c1, c2, w) in zip(acc, G):
        T = f"'{a['t']}'!"; S, D = f'{T}$E$5:$E$380', f'{T}$B$5:$B$380'; ST = f"DATE({Y},{a['start'][0]},{a['start'][1]})"; p, t, b, k = c1, c1 + w, c1 + 2 * w, c1 + 3 * w
        now = f'INDEX({T}$E$1:$E$380,MATCH({NOW},{T}$B$1:$B$380,0))'; wait = f'IF({NOW}<{ST},"MULAI {a["start"][1]} JAN","BELUM POSTING")'
        mrg(ws, 4, c1, c2, a['n'], H(17, 'FFFFFF'), a['d']); mrg(ws, 5, c1, c2, f'=IFERROR(IF({now}="POSTED","SUDAH POSTING",IF({now}="DELAYED","TELAT",{wait})),"")', H(17, a['d']), a['f'])
        mrg(ws, 6, c1, c2, a['jam'], F(13, True, a['d']), 'FFFFFF'); tot = lambda r: f'({L(p)}{r}+{L(t)}{r}+{L(b)}{r})'
        mrg(ws, 7, c1, c2, f'=IF({tot(24)}=0,"Belum ada",{L(p)}24/{tot(24)})', F(13, True, a['d']), 'FFFFFF', '0%'); mrg(ws, 10, c1, c2, a['n'], H(14, a['d']), a['m'])
        for c, e, x in ((p, t - 1, 'POSTING'), (t, b - 1, 'TELAT'), (b, k - 1, 'BOLOS'), (k, c2, 'KEHADIRAN')): mrg(ws, 11, c, e, x, F(9, True, a['d']), a['f'])
        for m in range(1, 13):
            r = 11 + m; bg = 'FAF7FD' if m % 2 else 'FFFFFF'; lo, hi = f'DATE({Y},{m},1)', f'DATE({Y},{m+1},1)'
            mrg(ws, r, p, t - 1, f'=COUNTIFS({S},"POSTED",{D},">="&{lo},{D},"<"&{hi})', F(11), bg, '0;-0;"-"'); mrg(ws, r, t, b - 1, f'=COUNTIFS({S},"DELAYED",{D},">="&{lo},{D},"<"&{hi})', F(11), bg, '0;-0;"-"')
            mrg(ws, r, b, k - 1, f'=SUMPRODUCT(({D}>=MAX({ST},{lo}))*({D}<MIN({NOW},{hi}))*({S}<>"POSTED")*({S}<>"DELAYED"))', F(11), bg, '0;-0;"-"')
        for c, e in ((p, t - 1), (t, b - 1), (b, k - 1)): mrg(ws, 24, c, e, f'=SUM({L(c)}12:{L(c)}23)', F(11, True, a['d']), a['f'], '0;-0;"-"')
        for r in range(12, 25): q = f'ROUND(5*{L(p)}{r}/{tot(r)},0)'; mrg(ws, r, k, c2, f'=IF({tot(r)}=0,"",REPT("♥",{q})&REPT("♡",5-{q})&" "&TEXT({L(p)}{r}/{tot(r)},"0%"))', F(10, True, a['d']), a['f'] if r == 24 else ('FFFFFF' if r % 2 else 'FAF7FD'))
    R5 = 'C5:AG5'; cf(ws, R5, 'C$5="SUDAH POSTING"', 'CDEFCF', '1E6B33'); cf(ws, R5, 'C$5="TELAT"', 'FFDDB5', '8A4300'); cf(ws, R5, 'C$5="BELUM POSTING"', 'FFF1A6', '6B5300')
    put(ws, 'B26', 'Absen setahun', H(16), al=LEF); put(ws, 'I26', '✓ posting    ! telat    ✗ bolos    ★ hari ini', F(10, False, '857D93'), al=LEF)
    for i, a in enumerate(acc):
        r0 = 27 + i * 14; T = f"'{a['t']}'!"; ST = f"DATE({Y},{a['start'][0]},{a['start'][1]})"; ws.row_dimensions[r0].height = 20; ws.row_dimensions[r0 + 13].height = 10
        put(ws, f'B{r0}', a['n'], H(14, 'FFFFFF'), a['d'], MID, BOX)
        for d in range(1, 32): put(ws, f'{L(2+d)}{r0}', d, F(9, True, 'FFFFFF'), a['d'], MID, BOX)
        for m in range(1, 13):
            r = r0 + m; put(ws, f'B{r}', BLN[m - 1], F(10, True, a['d']), a['f'], IN, BOX); ws.row_dimensions[r].height = 18
            for d in range(1, 32):
                c = L(2 + d); ok = d <= calendar.monthrange(Y, m)[1]; g = f'DATE({Y},{m},{c}${r0})'; s = f'INDEX({T}$E$1:$E$380,MATCH({g},{T}$B$1:$B$380,0))'
                put(ws, f'{c}{r}', f'=IFERROR(IF({s}="POSTED","✓",IF({s}="DELAYED","!",IF({g}<{ST},"",IF({g}<{NOW},"✗",IF({g}={NOW},"★",""))))),"")' if ok else None, F(10), 'FFFFFF' if ok else 'F0ECF2', MID, BOX)
        rng = f'C{r0+1}:AG{r0+12}'
        for s, bg, fg in (('✓', a['m'], a['d']), ('!', 'FFDDB5', '8A4300'), ('✗', 'FFCACA', 'A31D1D'), ('★', 'FFF1A6', '6B5300')): cf(ws, rng, f'C{r0+1}="{s}"', bg, fg)
    last = 27 + len(acc) * 14 - 1; ws.print_area = f'A1:AH{last}'; ws.sheet_properties.pageSetUpPr.fitToPage = True; ws.page_setup.fitToHeight = 1; return last
from openpyxl.worksheet.properties import PageSetupProperties, WorksheetProperties
_c = wb.create_sheet
def mk(t): w = _c(t); w.sheet_properties.pageSetUpPr = PageSetupProperties(fitToPage=True); return w
wb.create_sheet = mk
print('rows', rekap('REKAP_DUA', [N, A], '5B43A0', 'E6DEFB', 'F3ECFB'), rekap('REKAP_OBARA', [B], '35803F', 'D5EDD2', 'E9F6E7'))
for a in (N, A, B):
    ws = mk(a['t']); r = 4
    for m in range(1, 13):
        r += 1
        for d in range(1, calendar.monthrange(Y, m)[1] + 1):
            ws[f'B{r}'] = dt.date(Y, m, d); ws[f'E{r}'] = ('POSTED', 'POSTED', 'DELAYED', 'WAITING FOR UPLOAD')[(d + len(a['t'])) % 4] if PRE and dt.date(Y, m, d) < PRE else 'WAITING FOR UPLOAD'; r += 1
    assert r == 381, r
wb.save(OUT)
