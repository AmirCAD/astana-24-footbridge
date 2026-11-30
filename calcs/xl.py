"""Minimal .xlsx writer with named cells and its own formula evaluator (stdlib only)."""
import math, os, re, zipfile
from xml.sax.saxutils import escape

HDR, INP, CALC, TITLE = 1, 2, 3, 5


def col(n):
    s = ""
    while n:
        n, r = divmod(n - 1, 26)
        s = chr(65 + r) + s
    return s


def colnum(s):
    n = 0
    for ch in s:
        n = n * 26 + ord(ch) - 64
    return n


class In:
    def __init__(self, v):
        self.v = v


class Blank(str):
    """Empty input cell: equals "" and is harmless in the unused branch of IF()."""
    def __sub__(self, other):
        return 0.0

    def __abs__(self):
        return 0.0


class Book:
    def __init__(self):
        self.sheets = []
        self.keys = {}
        self.cache = {}

    def sheet(self, name, widths, freeze=1):
        s = Sheet(self, name, widths, freeze)
        self.sheets.append(s)
        return s

    def R(self, key):
        return self.keys[key]

    # ---------- evaluator ----------
    def cell(self, sheet, ref):
        k = (sheet, ref.replace('$', ''))
        if k in self.cache:
            return self.cache[k]
        m = re.match(r"([A-Z]+)(\d+)$", k[1])
        c, r = colnum(m.group(1)), int(m.group(2))
        sh = next(s for s in self.sheets if s.name == sheet)
        try:
            v = sh.rows[r - 1][0][c - 1]
        except IndexError:
            v = None
        if isinstance(v, In):
            v = v.v
            if v == "":
                v = Blank()
        if isinstance(v, str) and v.startswith('='):
            v = self.evaluate(sheet, v[1:])
        self.cache[k] = v
        return v

    def rng(self, sheet, a, b):
        ma, mb = (re.match(r"([A-Z]+)(\d+)$", x.replace('$', '')) for x in (a, b))
        out = []
        for r in range(int(ma.group(2)), int(mb.group(2)) + 1):
            for c in range(colnum(ma.group(1)), colnum(mb.group(1)) + 1):
                v = self.cell(sheet, f"{col(c)}{r}")
                if isinstance(v, (int, float)):
                    out.append(v)
        return out

    TOK = re.compile(r'''(?P<str>"[^"]*")|(?P<ref>(?:(?P<sh>[A-Za-z_][A-Za-z0-9_]*)!)?(?P<a>\$?[A-Z]{1,2}\$?\d+)(?::(?P<b>\$?[A-Z]{1,2}\$?\d+))?)
        |(?P<fn>[A-Z]+)(?=\()|(?P<num>\d+(?:\.\d+)?(?:[eE][-+]?\d+)?)|(?P<op><>|<=|>=|[-+*/^(),<>=])|(?P<ws>\s+)''', re.X)

    def evaluate(self, sheet, f):
        py, pos = [], 0
        for m in self.TOK.finditer(f):
            assert m.start() == pos, (sheet, f, pos)
            pos = m.end()
            if m.group('ref'):
                sh = m.group('sh') or sheet
                if m.group('b'):
                    py.append(f"_r({sh!r},{m.group('a')!r},{m.group('b')!r})")
                else:
                    py.append(f"_c({sh!r},{m.group('a')!r})")
            elif m.group('fn'):
                py.append('_' + m.group('fn'))
            elif m.group('op'):
                py.append({'^': '**', '=': '==', '<>': '!='}.get(m.group('op'), m.group('op')))
            else:
                py.append(m.group(0))
        assert pos == len(f), (sheet, f)

        def flat(a):
            for x in a:
                if isinstance(x, list):
                    yield from x
                else:
                    yield x
        env = dict(_c=self.cell, _r=self.rng, _SUM=lambda *a: sum(flat(a)), _MIN=lambda *a: min(flat(a)),
                   _MAX=lambda *a: max(flat(a)), _ABS=abs, _SQRT=math.sqrt, _PI=lambda: math.pi, _LN=math.log,
                   _IF=lambda c, a, b='': a if c else b)
        return eval(''.join(py), env)

    def value(self, key):
        sh, ref = self.keys[key].split('!')
        return self.cell(sh, ref)

    def formulas(self):
        out = {}
        for s in self.sheets:
            for r, (cells, _) in enumerate(s.rows, 1):
                for c, v in enumerate(cells, 1):
                    if isinstance(v, str) and v.startswith('='):
                        out.setdefault(s.name, {})[f"{col(c)}{r}"] = self.cell(s.name, f"{col(c)}{r}")
        return out

    # ---------- writer ----------
    def save(self, path):
        n = len(self.sheets)
        pkg = "http://schemas.openxmlformats.org/package/2006/"
        main = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
        od = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
        head = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        mt = "application/vnd.openxmlformats-officedocument.spreadsheetml."
        ct = (head + f'<Types xmlns="{pkg}content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/>'
              f'<Override PartName="/xl/workbook.xml" ContentType="{mt}sheet.main+xml"/><Override PartName="/xl/styles.xml" ContentType="{mt}styles+xml"/>'
              + ''.join(f'<Override PartName="/xl/worksheets/sheet{i}.xml" ContentType="{mt}worksheet+xml"/>' for i in range(1, n + 1)) + '</Types>')
        rels = head + f'<Relationships xmlns="{pkg}relationships"><Relationship Id="rId1" Type="{od}/officeDocument" Target="xl/workbook.xml"/></Relationships>'
        wb = (head + f'<workbook xmlns="{main}" xmlns:r="{od}"><sheets>' + ''.join(f'<sheet name="{s.name}" sheetId="{i}" r:id="rId{i}"/>' for i, s in enumerate(self.sheets, 1))
              + '</sheets><calcPr calcId="191029" fullCalcOnLoad="1"/></workbook>')
        wr = (head + f'<Relationships xmlns="{pkg}relationships">' + ''.join(f'<Relationship Id="rId{i}" Type="{od}/worksheet" Target="worksheets/sheet{i}.xml"/>' for i in range(1, n + 1))
              + f'<Relationship Id="rId{n+1}" Type="{od}/styles" Target="styles.xml"/></Relationships>')
        styles = (head + f'<styleSheet xmlns="{main}"><numFmts count="1"><numFmt numFmtId="164" formatCode="#,##0.00"/></numFmts>'
                  '<fonts count="4"><font><sz val="10"/><name val="Calibri"/></font><font><b/><sz val="10"/><color rgb="FFFFFFFF"/><name val="Calibri"/></font>'
                  '<font><sz val="10"/><color rgb="FF0000FF"/><name val="Calibri"/></font><font><b/><sz val="13"/><name val="Calibri"/></font></fonts>'
                  '<fills count="4"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill>'
                  '<fill><patternFill patternType="solid"><fgColor rgb="FF1F3A5F"/></patternFill></fill><fill><patternFill patternType="solid"><fgColor rgb="FFFFF4CC"/></patternFill></fill></fills>'
                  '<borders count="1"><border/></borders><cellStyleXfs count="1"><xf/></cellStyleXfs><cellXfs count="6"><xf/><xf fontId="1" fillId="2" applyFont="1" applyFill="1"/>'
                  '<xf fontId="2" fillId="3" applyFont="1" applyFill="1"/><xf numFmtId="164" applyNumberFormat="1"/><xf numFmtId="164" applyNumberFormat="1"/><xf fontId="3" applyFont="1"/></cellXfs>'
                  '<cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles></styleSheet>')
        p = "\\\\?\\" + os.path.abspath(path) if os.name == 'nt' else path
        with zipfile.ZipFile(p, 'w', zipfile.ZIP_DEFLATED) as z:
            z.writestr('[Content_Types].xml', ct)
            z.writestr('_rels/.rels', rels)
            z.writestr('xl/workbook.xml', wb)
            z.writestr('xl/_rels/workbook.xml.rels', wr)
            z.writestr('xl/styles.xml', styles)
            for i, s in enumerate(self.sheets, 1):
                z.writestr(f'xl/worksheets/sheet{i}.xml', s.xml())


class Sheet:
    def __init__(self, book, name, widths, freeze):
        self.book, self.name, self.widths, self.freeze, self.rows = book, name, widths, freeze, []

    def next(self):
        return len(self.rows) + 1

    def row(self, cells, style=None, keys=None):
        """keys: {column number: key name} registers cells for later reference."""
        self.rows.append((list(cells), style))
        r = len(self.rows)
        for c, k in (keys or {}).items():
            self.book.keys[k] = f"{self.name}!{col(c)}{r}"
        return r

    def xml(self):
        o = ['<?xml version="1.0" encoding="UTF-8" standalone="yes"?><worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">']
        if self.freeze:
            o.append(f'<sheetViews><sheetView workbookViewId="0"><pane ySplit="{self.freeze}" topLeftCell="A{self.freeze+1}" activePane="bottomLeft" state="frozen"/></sheetView></sheetViews>')
        o.append('<cols>' + ''.join(f'<col min="{i}" max="{i}" width="{w}" customWidth="1"/>' for i, w in enumerate(self.widths, 1)) + '</cols><sheetData>')
        for r, (cells, style) in enumerate(self.rows, 1):
            o.append(f'<row r="{r}">')
            for c, v in enumerate(cells, 1):
                ref = f"{col(c)}{r}"
                if v is None or (isinstance(v, str) and v == ""):
                    continue
                if isinstance(v, str) and v.startswith('='):
                    val = self.book.cell(self.name, ref)
                    s = style if style is not None else CALC
                    if isinstance(val, str):
                        o.append(f'<c r="{ref}" s="{s}" t="str"><f>{escape(v[1:])}</f><v>{escape(val)}</v></c>')
                    else:
                        o.append(f'<c r="{ref}" s="{s}"><f>{escape(v[1:])}</f><v>{float(val)!r}</v></c>')
                    continue
                s = style
                if isinstance(v, In):
                    v, s = v.v, INP
                if isinstance(v, str):
                    o.append(f'<c r="{ref}" s="{s or 0}" t="inlineStr"><is><t xml:space="preserve">{escape(v)}</t></is></c>')
                else:
                    if s is None:
                        s = 0 if isinstance(v, int) else CALC
                    o.append(f'<c r="{ref}" s="{s}"><v>{v!r}</v></c>')
            o.append('</row>')
        o.append('</sheetData></worksheet>')
        return ''.join(o)
