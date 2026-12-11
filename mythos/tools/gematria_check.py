"""Reproducible arithmetic for GEMATRIA_001. Verifies numerical values only.

It makes no claim about meaning, history or intention. Each value is computed from the
letter tables below and checked against the value stated in the brief. Run with --check.
"""
import sys

STANDARD = {'א':1,'ב':2,'ג':3,'ד':4,'ה':5,'ו':6,'ז':7,'ח':8,'ט':9,'י':10,'כ':20,'ך':20,'ל':30,'מ':40,'ם':40,
            'נ':50,'ן':50,'ס':60,'ע':70,'פ':80,'ף':80,'צ':90,'ץ':90,'ק':100,'ר':200,'ש':300,'ת':400}
EXTENDED = dict(STANDARD, **{'ך':500,'ם':600,'ן':700,'ף':800,'ץ':900})  # Mispar Gadol: final forms 500..900
ORDER = 'אבגדהוזחטיכלמנסעפצקרשת'  # 22 letters; final forms share the value of their base letter

def standard(w): return sum(STANDARD[c] for c in w if c in STANDARD)
def gadol(w): return sum(EXTENDED[c] for c in w if c in EXTENDED)
def siduri(w): return sum(ORDER.index(c)+1 for c in w if c in ORDER)
def katan(w):
    total = 0
    for c in w:
        if c in STANDARD:
            n = STANDARD[c]
            while n > 9: n = sum(map(int, str(n)))
            total += n
    return total
def digital_root(n):
    while n > 9: n = sum(map(int, str(n)))
    return n

# (word, transliteration, stated standard value in the brief)
CASES = [('אב','Av',3),('אם','Em',41),('אחד','Echad',13),('אהבה','Ahavah',13),('יהוה','YHWH',26),
         ('חכמה','Chokhmah',73),('דבר','Dabar',206),('אמת','Emet',441),('רוח','Ruach',214),('חיים','Chayim',68),
         ('שלום','Shalom',376),('אור','Or',207),('אלהים','Elohim',86),('שכינה','Shekhinah',385),
         ('משיח','Mashiach',358),('אין סוף','Ein Sof',207),('נחש','Nachash',358),('הטבע','Ha-Teva',86)]
EXTRA = [('אין סוף','Ein Sof, Mispar Gadol',1577), ('אמת','Emet, Siduri',36), ('אמת','Emet, Katan',9)]

def rows():
    for w, name, stated in CASES:
        yield name, w, standard(w), stated, standard(w) == stated
    for w, name, stated in EXTRA:
        fn = {'Gadol': gadol, 'Siduri': siduri, 'Katan': katan}
        key = 'Gadol' if 'Gadol' in name else 'Siduri' if 'Siduri' in name else 'Katan'
        val = fn[key](w)
        yield name, w, val, stated, val == stated

if __name__ == '__main__':
    bad = 0
    for name, w, got, stated, ok in rows():
        bad += not ok
        print(f"{name:24} {w:8} computed {got:6} stated {stated:6} {'ok' if ok else 'MISMATCH'}")
    print('digital root of 441 =', digital_root(441), '; 441 = 21^2:', 21*21 == 441)
    if '--check' in sys.argv:
        sys.exit(1 if bad else 0)
