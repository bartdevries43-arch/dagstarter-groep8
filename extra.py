"""
Gedeelde onderdelen voor de dagstarters van groep 4 t/m 8.
Dit bestand is in elke dagstarter-repo hetzelfde; generate.py zet extra.GROEP.

- Klokkijken: elke dag 4 klokken (analoog -> digitaal, digitaal -> woorden,
  wijzers tekenen, vanaf groep 6 ook tijdsduur). Niveau groeit mee per groep
  en over het schooljaar.
- Wisselopdrachten: kalender en tijd, woordsoorten, meten (alleen groep 6-8).
- Technisch lezen: grote woordenlijsten per niveau, elke dag nieuwe woorden,
  steeds moeilijker.
"""
import html
import random
from decimal import Decimal

GROEP = 4
AANTAL_DAGEN = 200


def _esc(s):
    return html.escape(str(s))


class _Rij:
    """Gehusselde rij: een item komt pas terug als alles een keer geweest is."""

    def __init__(self, items, seed):
        self.items = list(items)
        self.rnd = random.Random(seed)
        self.buf = []
        self.recent = []

    def neem(self, k):
        k = min(k, len(self.items))
        uit = []
        while len(uit) < k:
            if not self.buf:
                nieuw = self.items[:]
                self.rnd.shuffle(nieuw)
                nieuw.sort(key=lambda x: x in self.recent or x in uit, reverse=True)
                self.buf = nieuw
            x = self.buf.pop()
            if x in uit:
                self.buf.insert(0, x)
                continue
            uit.append(x)
        self.recent = (self.recent + uit)[-max(1, len(self.items) // 2):]
        return uit


# ===========================================================================
# Klokkijken
# ===========================================================================
WOORD = ["nul", "één", "twee", "drie", "vier", "vijf", "zes", "zeven", "acht",
         "negen", "tien", "elf", "twaalf", "dertien", "veertien"]


def _uur12(u):
    h = u % 12
    return 12 if h == 0 else h


def _dagdeel(u):
    if u < 6:
        return "'s nachts"
    if u < 12:
        return "'s ochtends"
    if u < 18:
        return "'s middags"
    return "'s avonds"


def _min(n):
    return "één minuut" if n == 1 else WOORD[n]


def in_woorden(u, m, dagdeel=False):
    nu, volg = WOORD[_uur12(u)], WOORD[_uur12(u + 1)]
    if m == 0:
        s = f"{nu} uur"
    elif m == 15:
        s = f"kwart over {nu}"
    elif m == 30:
        s = f"half {volg}"
    elif m == 45:
        s = f"kwart voor {volg}"
    elif m < 15:
        s = f"{_min(m)} over {nu}"
    elif m < 30:
        s = f"{_min(30 - m)} voor half {volg}"
    elif m < 45:
        s = f"{_min(m - 30)} over half {volg}"
    else:
        s = f"{_min(60 - m)} voor {volg}"
    return s + (" " + _dagdeel(u) if dagdeel else "")


def _hhmm(u, m):
    return f"{u:02d}:{m:02d}"


def _duur_tekst(minuten):
    u, m = divmod(minuten, 60)
    if u == 0:
        return f"{m} minuten"
    if m == 0:
        return f"{u} uur"
    return f"{u} uur en {m} minuten"


def _niveau(t):
    if GROEP == 4:
        # SLO groep 4: hele en halve uren, daarna kwartieren (vijf minuten pas in groep 5)
        return "heelhalf" if t < 0.35 else "kwart"
    if GROEP == 5:
        return "kwart" if t < 0.2 else ("vijf" if t < 0.65 else "minuut")
    if GROEP == 6:
        return "vijf" if t < 0.25 else "minuut"
    return "minuut"


def _kies_minuut(rnd, niveau):
    if niveau == "heelhalf":
        return rnd.choice([0, 30, 30])
    if niveau == "kwart":
        return rnd.choice([0, 15, 15, 30, 45, 45])
    if niveau == "vijf":
        return rnd.choice([5, 10, 20, 25, 35, 40, 50, 55, 15, 45])
    if rnd.random() < 0.25:
        return rnd.choice([5, 10, 20, 25, 35, 40, 50, 55])
    return rnd.choice([m for m in range(1, 60) if m % 5])


def klok_svg(u, m, wijzers=True, kleur="#2f3a36"):
    import math
    d = ['<svg viewBox="-50 -50 100 100" xmlns="http://www.w3.org/2000/svg">',
         '<circle r="46" fill="#fff" stroke="#2f3a36" stroke-width="3"/>']
    for i in range(60):
        a = math.radians(i * 6)
        r1 = 37 if i % 5 == 0 else 40.5
        d.append(f'<line x1="{r1 * math.sin(a):.2f}" y1="{-r1 * math.cos(a):.2f}" '
                 f'x2="{43 * math.sin(a):.2f}" y2="{-43 * math.cos(a):.2f}" stroke="#2f3a36" '
                 f'stroke-width="{2 if i % 5 == 0 else 0.8}"/>')
    for h in range(1, 13):
        a = math.radians(h * 30)
        d.append(f'<text x="{29 * math.sin(a):.2f}" y="{-29 * math.cos(a) + 4:.2f}" '
                 f'font-size="11" text-anchor="middle" font-family="Trebuchet MS,Verdana,sans-serif" '
                 f'font-weight="bold" fill="#2f3a36">{h}</text>')
    if wijzers:
        au = math.radians(((u % 12) + m / 60) * 30)
        am = math.radians(m * 6)
        d.append(f'<line x1="0" y1="0" x2="{20 * math.sin(au):.2f}" y2="{-20 * math.cos(au):.2f}" '
                 f'stroke="{kleur}" stroke-width="5" stroke-linecap="round"/>')
        d.append(f'<line x1="0" y1="0" x2="{33 * math.sin(am):.2f}" y2="{-33 * math.cos(am):.2f}" '
                 f'stroke="{kleur}" stroke-width="2.6" stroke-linecap="round"/>')
    d.append('<circle r="3" fill="#2f3a36"/></svg>')
    return "".join(d)


ACTIVITEITEN = ["De film", "De schoolreis", "Het voetbaltoernooi", "De busrit naar oma",
                "Het concert", "De zwemles", "De musical", "De treinreis", "Het verjaardagsfeest",
                "De wandeltocht", "De voorstelling", "De sportdag"]


def gen_klok(dagnummer, t):
    rnd = random.Random(9100 + 31 * GROEP + dagnummer)
    niveau = _niveau(t)
    h24 = GROEP >= 7
    if GROEP >= 6:
        soorten = ["analoog", "digitaal", "tekenen", "duur"]
    else:
        soorten = ["analoog", "digitaal", "tekenen", "analoog" if dagnummer % 2 else "tekenen"]
    cellen, gezien = [], set()
    for soort in soorten:
        while True:
            u = rnd.randint(1, 12) if not h24 else rnd.choice(list(range(6, 23)) + [0, 1, 2, 23])
            m = _kies_minuut(rnd, niveau)
            if (u % 12, m) not in gezien:
                gezien.add((u % 12, m))
                break
        if soort == "analoog":
            if h24:
                cellen.append({"soort": soort, "u": u, "m": m,
                               "vraag": f"Hoe laat is het? (het is {_dagdeel(u)})",
                               "antwoord": _hhmm(u, m)})
            else:
                alt = _hhmm(u % 12 + 12, m) if u < 12 else _hhmm(u - 12, m)
                cellen.append({"soort": soort, "u": u, "m": m, "vraag": "Hoe laat is het?",
                               "antwoord": f"{_hhmm(u, m)} (of {alt})"})
        elif soort == "digitaal":
            cellen.append({"soort": soort, "u": u, "m": m, "toon": _hhmm(u, m),
                           "vraag": "Schrijf de tijd in woorden:",
                           "antwoord": in_woorden(u, m, dagdeel=h24)})
        elif soort == "tekenen":
            if GROEP == 4 or (GROEP < 7 and dagnummer % 2):
                label = in_woorden(u, m)
            else:
                label = _hhmm(u, m)
            cellen.append({"soort": soort, "u": u, "m": m, "label": label,
                           "vraag": f"Teken de wijzers: {label}", "antwoord": ""})
        else:  # tijdsduur, groep 6-8
            stap = 5 if GROEP == 6 else 1
            start = rnd.randrange(7 * 60, (21 if GROEP < 8 else 23) * 60, stap)
            maxduur = {6: 150, 7: 210, 8: 330}[GROEP]
            duur = rnd.randrange(20, maxduur, 5 if GROEP == 6 else rnd.choice([1, 5]))
            eind = start + duur
            if GROEP < 8:
                eind = min(eind, 23 * 60 + 55)
                duur = eind - start
            eind %= 24 * 60
            act = rnd.choice(ACTIVITEITEN)
            if rnd.random() < 0.5:
                cellen.append({"soort": soort, "toon": _hhmm(*divmod(start, 60)),
                               "vraag": f"{act} begint om {_hhmm(*divmod(start, 60))} en duurt "
                                        f"{_duur_tekst(duur)}. Hoe laat is het afgelopen?",
                               "antwoord": _hhmm(*divmod(eind, 60))})
            else:
                cellen.append({"soort": soort, "toon": _hhmm(*divmod(start, 60)),
                               "vraag": f"{act} begint om {_hhmm(*divmod(start, 60))} en is om "
                                        f"{_hhmm(*divmod(eind, 60))} afgelopen. Hoe lang duurt het?",
                               "antwoord": _duur_tekst(duur)})
    return {"titel": "Klokkijken", "cellen": cellen}


def render_klok(blok, met_antwoord):
    uit = []
    for c in blok["cellen"]:
        if c["soort"] == "analoog":
            vis = klok_svg(c["u"], c["m"])
            regel = (f'<span class="a">{_esc(c["antwoord"])}</span>' if met_antwoord else
                     '<span class="kvakjes"><span></span><b>:</b><span></span></span>')
        elif c["soort"] == "digitaal":
            vis = f'<span class="digi">{c["toon"]}</span>'
            regel = (f'<span class="a">{_esc(c["antwoord"])}</span>' if met_antwoord else
                     '<span class="kl"></span><span class="kl"></span>')
        elif c["soort"] == "tekenen":
            vis = (klok_svg(c["u"], c["m"], True, "#b03636") if met_antwoord
                   else klok_svg(0, 0, wijzers=False))
            regel = ""
        else:
            vis = f'<span class="digi klein">{c["toon"]}</span>'
            regel = (f'<span class="a">{_esc(c["antwoord"])}</span>' if met_antwoord else
                     '<span class="kl"></span>')
        uit.append(f'<div class="kcel k{c["soort"]}"><div class="kvis">{vis}</div>'
                   f'<div class="ktekst"><div class="kvraag">{_esc(c["vraag"])}</div>{regel}</div></div>')
    return (f'<div class="blok klokblok"><h3>{_esc(blok["titel"])}</h3>'
            f'<div class="klokken">{"".join(uit)}</div></div>')


CSS = """
/* Klokkijken (extra.py) */
.blok.klokblok{background:#fdf1f5; border:1.5px solid #f5d0dd;}
.blok.klokblok h3{color:#b44a72;}
.klokken{display:grid; grid-template-columns:1fr 1fr; gap:5px 14px;}
.kcel{display:flex; gap:8px; align-items:center; min-height:54px;}
.kvis{flex:0 0 54px; display:flex; justify-content:center;}
.kvis svg{width:54px; height:54px; display:block;}
.kduur .kvis{flex-basis:46px;}
.digi{display:inline-block; font-family:"Courier New",monospace; font-weight:bold; font-size:16px;
  letter-spacing:1px; border:2px solid #2f3a36; border-radius:6px; padding:3px 5px; background:#eef2f0;}
.digi.klein{font-size:12px; padding:2px 3px; border-width:1.5px;}
.ktekst{flex:1; min-width:0;}
.kvraag{font-size:10px; margin-bottom:3px; line-height:1.25;}
.kl{display:block; border-bottom:1.5px dotted var(--lijn); height:13px;}
.kvakjes span{display:inline-block; width:22px; height:18px; border:1.5px solid #b9c4bf;
  border-radius:4px; vertical-align:middle;}
.kvakjes b{margin:0 3px;}
"""


# ===========================================================================
# Wissel: kalender en tijd
# ===========================================================================
DAGEN = ["maandag", "dinsdag", "woensdag", "donderdag", "vrijdag", "zaterdag", "zondag"]
MAANDEN = ["januari", "februari", "maart", "april", "mei", "juni", "juli", "augustus",
           "september", "oktober", "november", "december"]
DAGEN_IN = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
RANG = ["eerste", "tweede", "derde", "vierde", "vijfde", "zesde", "zevende", "achtste",
        "negende", "tiende", "elfde", "twaalfde"]


def _dag_van_jaar(d, mo):
    return sum(DAGEN_IN[:mo]) + d


def _datum(n):
    """dagnummer in het jaar (1..365, ook groter: volgend jaar) -> 'd maand'"""
    n = (n - 1) % 365 + 1
    mo = 0
    while n > DAGEN_IN[mo]:
        n -= DAGEN_IN[mo]
        mo += 1
    return f"{n} {MAANDEN[mo]}"


def _kal_item(rnd, soort):
    if soort == "dag_na":
        i = rnd.randrange(7)
        return f"Welke dag komt na {DAGEN[i]}?", DAGEN[(i + 1) % 7]
    if soort == "dag_voor":
        i = rnd.randrange(7)
        return f"Welke dag komt voor {DAGEN[i]}?", DAGEN[(i - 1) % 7]
    if soort.startswith("dag_over"):
        hoog = {"dag_over": 3, "dag_over2": 9, "dag_over3": 20, "dag_over4": 40}[soort]
        i, n = rnd.randrange(7), rnd.randint(2, hoog)
        return f"Het is {DAGEN[i]}. Welke dag is het over {n} dagen?", DAGEN[(i + n) % 7]
    if soort == "seizoen":
        # alleen maanden die helemaal in één seizoen vallen
        mo = rnd.choice([0, 1, 3, 4, 6, 7, 9, 10])
        seizoen = {0: "winter", 1: "winter", 3: "lente", 4: "lente", 6: "zomer", 7: "zomer",
                   9: "herfst", 10: "herfst"}[mo]
        return f"In welk seizoen valt {MAANDEN[mo]}?", seizoen
    if soort == "seizoen_na":
        rij = ["lente", "zomer", "herfst", "winter"]
        i = rnd.randrange(4)
        return f"Welk seizoen komt na de {rij[i]}?", rij[(i + 1) % 4]
    if soort == "dag_geleden":
        i, n = rnd.randrange(7), rnd.randint(2, 6)
        return f"Het is {DAGEN[i]}. Welke dag was het {n} dagen geleden?", DAGEN[(i - n) % 7]
    if soort == "maand_rang":
        k = rnd.randrange(12)
        return f"Wat is de {RANG[k]} maand van het jaar?", MAANDEN[k]
    if soort == "maand_na":
        k = rnd.randrange(12)
        return f"Welke maand komt na {MAANDEN[k]}?", MAANDEN[(k + 1) % 12]
    if soort == "maand_voor":
        k = rnd.randrange(12)
        return f"Welke maand komt voor {MAANDEN[k]}?", MAANDEN[(k - 1) % 12]
    if soort == "maand_over":
        k, n = rnd.randrange(12), rnd.randint(2, 5)
        return f"Welke maand is het {n} maanden na {MAANDEN[k]}?", MAANDEN[(k + n) % 12]
    if soort == "dagen_maand":
        k = rnd.randrange(12)
        a = "28 (in een schrikkeljaar 29)" if k == 1 else str(DAGEN_IN[k])
        return f"Hoeveel dagen heeft {MAANDEN[k]}?", a
    if soort == "weken_dagen":
        n = rnd.randint(2, 6)
        return f"Hoeveel dagen zijn {n} weken?", f"{7 * n} dagen"
    if soort == "maanden_jaar":
        n = rnd.randint(2, 4)
        return f"Hoeveel maanden zitten er in {n} jaar?", f"{12 * n} maanden"
    if soort == "dagen_naar_weken":
        n = rnd.choice([x for x in range(9, 45) if x % 7])
        return (f"Hoeveel weken en dagen zijn {n} dagen?",
                f"{n // 7} weken en {n % 7} {'dag' if n % 7 == 1 else 'dagen'}")
    if soort == "uren_dagen":
        n = rnd.randint(2, 5)
        return f"Hoeveel uur zitten er in {n} dagen?", f"{24 * n} uur"
    if soort == "minuten_uren":
        h = rnd.choice([1.5, 2, 2.5, 3, 3.5, 4])
        tekst = {1.5: "anderhalf"}.get(h, str(h).replace(".5", "½").replace(".0", ""))
        return f"Hoeveel minuten is {tekst} uur?", f"{int(h * 60)} minuten"
    if soort == "minuten_naar_uren":
        n = rnd.choice([x for x in range(70, 300, 5) if x % 60])
        return (f"Hoeveel uur en minuten is {n} minuten?",
                f"{n // 60} uur en {n % 60} minuten")
    if soort == "seconden":
        n = rnd.randint(2, 10)
        return f"Hoeveel seconden zitten er in {n} minuten?", f"{60 * n} seconden"
    if soort.startswith("datum_over"):
        hoog = 15 if soort == "datum_over" else 30
        while True:
            mo = rnd.choice([0, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11] if hoog == 15 else list(range(12)))
            d = rnd.randint(max(1, DAGEN_IN[mo] - 12), DAGEN_IN[mo])
            n = rnd.randint(5, hoog)
            if mo == 1 or (mo == 0 and _dag_van_jaar(d, mo) + n > 31):
                continue   # februari (schrikkeljaar) vermijden
            break
        return (f"Het is {d} {MAANDEN[mo]}. Welke datum is het over {n} dagen?",
                _datum(_dag_van_jaar(d, mo) + n))
    if soort == "dagen_tussen":
        while True:
            mo = rnd.choice([2, 3, 4, 5, 6, 7, 8, 9, 10])
            d1 = rnd.randint(10, DAGEN_IN[mo])
            d2 = rnd.randint(1, 20)
            mo2 = mo + 1
            if mo2 <= 11:
                break
        verschil = _dag_van_jaar(d2, mo2) - _dag_van_jaar(d1, mo)
        return (f"Hoeveel dagen is het van {d1} {MAANDEN[mo]} tot {d2} {MAANDEN[mo2]}?",
                f"{verschil} dagen")
    if soort == "eeuw":
        j = rnd.randint(1100, 1999)
        return f"In welke eeuw valt het jaar {j}?", f"de {(j - 1) // 100 + 1}e eeuw"
    if soort == "jaren_tussen":
        a = rnd.randint(1500, 1950)
        b = rnd.randint(a + 20, 2025)
        return f"Hoeveel jaar zit er tussen {a} en {b}?", f"{b - a} jaar"
    raise ValueError(soort)


KAL_SOORTEN = {
    4: ["dag_na", "dag_voor", "dag_over", "maand_rang", "maand_na", "maand_voor", "seizoen",
        "seizoen_na"],
    5: ["dag_over2", "dag_geleden", "maand_rang", "maand_over", "dagen_maand", "weken_dagen",
        "maanden_jaar", "seizoen"],
    6: ["dag_over3", "datum_over", "dagen_maand", "dagen_naar_weken", "uren_dagen",
        "minuten_uren", "maand_over"],
    7: ["dag_over4", "datum_over2", "dagen_tussen", "dagen_naar_weken", "minuten_naar_uren",
        "seconden", "uren_dagen"],
    8: ["dag_over4", "datum_over2", "dagen_tussen", "minuten_naar_uren", "seconden",
        "eeuw", "jaren_tussen"],
}


def wissel_kalender(rnd, t):
    soorten = KAL_SOORTEN[GROEP][:]
    rnd.shuffle(soorten)
    items, gezien = [], set()
    i = 0
    while len(items) < 4 and i < 40:
        v, a = _kal_item(rnd, soorten[len(items) % len(soorten)])
        i += 1
        if v in gezien:
            continue
        gezien.add(v)
        items.append({"vraag": v, "antwoord": a})
    return "Kalender en tijd", items


# ===========================================================================
# Wissel: woordsoorten
# (zin, persoonsvorm, onderwerp, bijv. naamwoord, zelfst. naamwoorden, maar één werkwoord)
# Leeg = hier niet naar vragen (geen of meer dan één goed antwoord).
# ===========================================================================
ZINNEN = [
    ("Mijn broer speelt elke dag buiten.", "speelt", "Mijn broer", "", "broer, dag", True),
    ("De kleine hond blaft naar de postbode.", "blaft", "De kleine hond", "kleine", "hond, postbode", True),
    ("Lisa eet een rode appel.", "eet", "Lisa", "rode", "", True),
    ("Wij fietsen samen naar het zwembad.", "fietsen", "Wij", "", "zwembad", True),
    ("Het oude huis staat aan de rand van het dorp.", "staat", "Het oude huis", "oude", "huis, rand, dorp", True),
    ("Opa drinkt elke ochtend sterke koffie.", "drinkt", "Opa", "sterke", "", True),
    ("De kinderen zingen een vrolijk lied.", "zingen", "De kinderen", "vrolijk", "kinderen, lied", True),
    ("Ik zoek mijn blauwe jas.", "zoek", "Ik", "blauwe", "jas", True),
    ("Morgen gaat de klas naar het museum.", "gaat", "de klas", "", "klas, museum", True),
    ("De boer melkt de koeien in de stal.", "melkt", "De boer", "", "boer, koeien, stal", True),
    ("Een grote vrachtwagen rijdt door de straat.", "rijdt", "Een grote vrachtwagen", "grote", "vrachtwagen, straat", True),
    ("In de tuin bloeien mooie bloemen.", "bloeien", "mooie bloemen", "mooie", "tuin, bloemen", True),
    ("De bakker bakt vers brood.", "bakt", "De bakker", "vers", "bakker, brood", True),
    ("Tim smeert een lekkere boterham.", "smeert", "Tim", "lekkere", "", True),
    ("De poes slaapt op een zachte deken.", "slaapt", "De poes", "zachte", "poes, deken", True),
    ("De leerlingen maken een moeilijke toets.", "maken", "De leerlingen", "moeilijke", "leerlingen, toets", True),
    ("Het meisje draagt een gele regenjas.", "draagt", "Het meisje", "gele", "meisje, regenjas", True),
    ("Wij wonen in een klein dorp.", "wonen", "Wij", "klein", "dorp", True),
    ("De vogels vliegen naar het zuiden.", "vliegen", "De vogels", "", "vogels, zuiden", True),
    ("Mijn moeder werkt in het ziekenhuis.", "werkt", "Mijn moeder", "", "moeder, ziekenhuis", True),
    ("Deze week lezen we een spannend verhaal.", "lezen", "we", "spannend", "week, verhaal", True),
    ("Tijdens de pauze eten de kinderen fruit.", "eten", "de kinderen", "", "pauze, kinderen, fruit", True),
    ("De dappere ridder verslaat de draak.", "verslaat", "De dappere ridder", "dappere", "ridder, draak", True),
    ("Noor schrijft een lange brief.", "schrijft", "Noor", "lange", "", True),
    ("Over twee weken begint de vakantie.", "begint", "de vakantie", "", "weken, vakantie", True),
    ("Het kleine konijn knabbelt aan een wortel.", "knabbelt", "Het kleine konijn", "kleine", "konijn, wortel", True),
    ("Iedereen luistert naar het mooie liedje.", "luistert", "Iedereen", "mooie", "liedje", True),
    ("De wind waait door de bomen.", "waait", "De wind", "", "wind, bomen", True),
    ("Lars bouwt een hoge toren.", "bouwt", "Lars", "hoge", "", True),
    ("Waar ligt mijn rode pen?", "ligt", "mijn rode pen", "rode", "pen", True),
    ("In de winter vriest het vaak.", "vriest", "het", "", "winter", True),
    ("De brandweer blust het grote vuur.", "blust", "De brandweer", "grote", "brandweer, vuur", True),
    ("Mijn zus heeft een nieuwe fiets gekregen.", "heeft", "Mijn zus", "nieuwe", "zus, fiets", False),
    ("De juf heeft de schriften nagekeken.", "heeft", "De juf", "", "juf, schriften", False),
    ("Gisteren zijn wij naar de dierentuin gegaan.", "zijn", "wij", "", "dierentuin", False),
    ("Kun jij mij even helpen?", "Kun", "jij", "", "", False),
    ("De voetballers willen de wedstrijd winnen.", "willen", "De voetballers", "", "voetballers, wedstrijd", False),
    ("Ik heb mijn huiswerk al af.", "heb", "Ik", "", "huiswerk", False),
    ("De kat van de buren zit op het dak.", "zit", "De kat van de buren", "", "kat, buren, dak", True),
    ("Sara en Daan spelen buiten.", "spelen", "Sara en Daan", "", "", True),
    ("Elke zaterdag zwemt mijn vader in het meer.", "zwemt", "mijn vader", "", "zaterdag, vader, meer", True),
    ("De oude man voert de eendjes.", "voert", "De oude man", "oude", "man, eendjes", True),
    ("Vanmiddag regent het hard.", "regent", "het", "", "", True),
    ("Mijn opa en oma wonen in een groot huis.", "wonen", "Mijn opa en oma", "groot", "opa, oma, huis", True),
    ("De piloot landt het vliegtuig.", "landt", "De piloot", "", "piloot, vliegtuig", True),
    ("Na het eten wassen wij af.", "wassen", "wij", "", "eten", False),
    ("Welke film kijken jullie vanavond?", "kijken", "jullie", "", "film", True),
    ("Een slimme vos sluipt door het gras.", "sluipt", "Een slimme vos", "slimme", "vos, gras", True),
    ("De juf leest een spannend boek voor.", "leest", "De juf", "spannend", "juf, boek", False),
    ("Mijn vriendin heeft een lieve hamster.", "heeft", "Mijn vriendin", "lieve", "vriendin, hamster", False),
    ("Morgen bezoeken wij een oud kasteel.", "bezoeken", "wij", "oud", "kasteel", True),
    ("De zon schijnt door het raam.", "schijnt", "De zon", "", "zon, raam", True),
]

LIDWOORDEN = [
    ("boom", "de"), ("huis", "het"), ("fiets", "de"), ("boek", "het"), ("stoel", "de"),
    ("raam", "het"), ("tafel", "de"), ("paard", "het"), ("school", "de"), ("konijn", "het"),
    ("bal", "de"), ("meisje", "het"), ("jas", "de"), ("bed", "het"), ("deur", "de"),
    ("ei", "het"), ("appel", "de"), ("water", "het"), ("zon", "de"), ("glas", "het"),
    ("kat", "de"), ("dak", "het"), ("trein", "de"), ("feest", "het"), ("pen", "de"),
    ("spel", "het"), ("vis", "de"), ("bos", "het"), ("vogel", "de"), ("hek", "het"),
    ("auto", "de"), ("kind", "het"), ("tas", "de"), ("brood", "het"), ("sok", "de"),
    ("schip", "het"), ("muis", "de"), ("oog", "het"), ("boot", "de"), ("licht", "het"),
    ("klok", "de"), ("strand", "het"), ("bloem", "de"), ("varken", "het"), ("lamp", "de"),
    ("schaap", "het"), ("maan", "de"), ("dorp", "het"), ("kast", "de"), ("touw", "het"),
]

WS_SOORTEN = {4: ["lw", "ww"], 5: ["lw", "ww", "zn", "bn"], 6: ["pv", "zn", "bn", "ww"],
              7: ["pv", "ow", "bn", "zn"], 8: ["pv", "ow", "bn", "zn"]}
WS_TITEL = {
    "lw": "Taal: de of het?",
    "ww": "Taal: schrijf het werkwoord op",
    "pv": "Taal: schrijf de persoonsvorm op",
    "ow": "Taal: schrijf het onderwerp op",
    "bn": "Taal: schrijf het bijvoeglijk naamwoord op",
    "zn": "Taal: schrijf de zelfstandige naamwoorden op",
}
_ws_teller = [0]
_ws_rijen = {}


def _ws_rij(soort):
    if soort not in _ws_rijen:
        if soort == "lw":
            bron = LIDWOORDEN
        elif soort == "ww":
            bron = [z for z in ZINNEN if z[5]]
        elif soort == "bn":
            bron = [z for z in ZINNEN if z[3]]
        elif soort == "zn":
            bron = [z for z in ZINNEN if z[4]]
        else:
            bron = ZINNEN
        _ws_rijen[soort] = _Rij(bron, 300 + 7 * GROEP + len(soort))
    return _ws_rijen[soort]


def wissel_woordsoort(rnd, t):
    soorten = WS_SOORTEN[GROEP]
    soort = soorten[_ws_teller[0] % len(soorten)]
    _ws_teller[0] += 1
    if soort == "lw":
        items = [{"vraag": f"___ {w}", "antwoord": lw} for w, lw in _ws_rij(soort).neem(8)]
        return WS_TITEL[soort], items, 2
    veld = {"ww": 1, "pv": 1, "ow": 2, "bn": 3, "zn": 4}[soort]
    items = [{"vraag": z[0], "antwoord": z[veld]} for z in _ws_rij(soort).neem(5)]
    return WS_TITEL[soort], items, 1


# ===========================================================================
# Wissel: meten (alleen groep 6-8; groep 4-5 doen meten nog niet op papier)
# ===========================================================================
EENHEDEN = {6: [("km", "m", 1000), ("m", "cm", 100), ("cm", "mm", 10), ("m", "dm", 10),
                ("kg", "g", 1000), ("l", "ml", 1000), ("l", "dl", 10), ("l", "cl", 100)],
            7: [("km", "m", 1000), ("m", "cm", 100), ("cm", "mm", 10), ("kg", "g", 1000),
                ("l", "ml", 1000), ("l", "cl", 100), ("m", "mm", 1000)],
            8: [("km", "m", 1000), ("m", "cm", 100), ("m", "mm", 1000), ("kg", "g", 1000),
                ("l", "ml", 1000), ("l", "cl", 100), ("ton", "kg", 1000), ("km", "hm", 10)]}


def _getal(d):
    d = Decimal(d).normalize()
    if d == d.to_integral():
        n = int(d)
        return f"{n:,}".replace(",", ".")
    s = format(d, "f")
    heel, frac = s.split(".")
    return f"{int(heel):,}".replace(",", ".") + "," + frac


def wissel_meten(rnd, t):
    paren = EENHEDEN[GROEP]
    items, gezien = [], set()
    while len(items) < 4:
        groot, klein, f = rnd.choice(paren)
        if GROEP == 6 and t < 0.5:
            groot_w = Decimal(rnd.randint(2, 30))
        elif GROEP == 6:
            groot_w = Decimal(rnd.randint(2, 30)) + rnd.choice([Decimal("0.5"), Decimal(0)])
        elif GROEP == 7:
            groot_w = Decimal(rnd.randint(1, 2500)) / 100
        else:
            groot_w = Decimal(rnd.randint(1, 9999)) / 1000
        klein_w = groot_w * f
        if klein_w != klein_w.to_integral():
            continue
        soort = rnd.random()
        if soort < 0.4:
            v, a = f"{_getal(groot_w)} {groot} = ______ {klein}", f"{_getal(klein_w)} {klein}"
        elif soort < 0.8:
            v, a = f"{_getal(klein_w)} {klein} = ______ {groot}", f"{_getal(groot_w)} {groot}"
        else:
            ander = klein_w + rnd.choice([-1, 1]) * rnd.choice([1, 2, 5, 10, 50]) * (f // 10 or 1)
            if ander <= 0 or ander == klein_w:
                continue
            woord = {"m": "langer", "km": "langer", "cm": "langer", "kg": "zwaarder",
                     "ton": "zwaarder", "l": "meer"}.get(groot, "meer")
            grootste = f"{_getal(groot_w)} {groot}" if klein_w > ander else f"{_getal(ander)} {klein}"
            v = f"Wat is {woord}: {_getal(groot_w)} {groot} of {_getal(ander)} {klein}?"
            a = grootste
        if v in gezien:
            continue
        gezien.add(v)
        items.append({"vraag": v, "antwoord": a})
    return "Meten en omrekenen", items


# ===========================================================================
# Technisch lezen: niveaus. Elke groep gebruikt vier opeenvolgende niveaus.
# ===========================================================================
def _w(tekst):
    return tekst.split()


LEES = {}
LEES[1] = _w("""
boom vis huis bal tak zon boot kaas weg mes poes hond deur raam tuin geit muis koe boek voet
bad pen kip bos dak sok tas bel vuur maan roos gras vork kam pet jas bus kat beer neus oor
mond hand been arm buik nek haar teen duim knie bed bank stoel kast lamp klok trap kruk slak
spin stok vlag plank bril stoep brug fiets trein tent wolk storm ijs melk brood soep thee sap
koek taart snoep peer druif pruim kers noot vlieg mug bij wesp mier vos wolf hert paard eend
zwaan uil mus duif haan veer nest hok stal hek pad bloem plant blad zand zee strand golf
schelp krab zeil berg dal veld boer kerk markt winkel geld munt kaart post brief bord kop
""")
LEES[2] = _w("""
schip schoen schaap schrift schrik schroef schreeuw sprong straat strik struik stroom krant
kring klank dorst worst borst herfst ernst sterk hoofd koord fluit kruid spuit deuk reus leuk
haai draai zwaai mooi kooi nooit groei nieuw leeuw meeuw sneeuw duw ruw bang ring zing slang
tong vink drank pink stank sprookje spreuk splinter springen sprinkhaan stempel stoplicht
lopen spelen rennen water tafel vogel appel bakker zomer winter koken lachen huilen zwemmen
klimmen fietsen dromen wonen lezen roepen zoeken lepel kikker eekhoorn vlinder konijn
tijger koning gitaar muziek banaan tomaat meester ridder molen fabel bezem emmer kussen
deken laarzen handschoen sjaal regen bliksem donder hagel wolken zonnig ijsje pannen
""")
LEES[3] = _w("""
olifant familie kabouter paraplu spannend grappig gezellig vrolijk verjaardag computer
voetbalclub schoolplein boterham pannenkoek aardbei komkommer paprika aardappel slagroom
limonade ontbijt speelgoed glijbaan schommel zandbak klimrek zwembad duikplank zonnebril
kasteel prinses tovenaar toverstaf schatkist zeerover landkaart boomhut maanlicht
regendruppel paddenstoel eikenboom zonnebloem regenworm spinnenweb mierenhoop ooievaar
knutselen timmeren verzamelen opruimen afwassen bibberen kleurpotlood schoolbord
vensterbank dakgoot schoorsteen wekker vakantie verhaaltje tekening schilderij gedichtje
verstoppen vertellen verdwalen verliezen beloven beginnen bewegen gebeuren geloven
ontdekken onthouden herhalen herkennen eerlijk duidelijk heerlijk vriendelijk moeilijk
voorzichtig langzaam waarheid vrijheid snelheid vriendschap bakkerij boerderij slagerij
postbode brievenbus vrachtwagen motorfiets vliegveld snelweg rotonde zebrapad krokodil
schildpad papegaai kangoeroe dolfijnen sneeuwvlok ijspegel vuurtoren zandkasteel
handdoek slaapzak rugzak zaklamp sleutelbos
""")
LEES[4] = _w("""
avontuur kalender muzikant fontein sprinkhaan onweersbui strandstoel zwembroek
fietsenrek puzzelstuk voorlezen fluisteren mompelen giechelen knipperen schitteren
kriebelen struikelen gevaarlijk ongeduldig eenzaam gehoorzaam behulpzaam gezondheid
gewoonte mandarijn bosbessen frambozen pindakaas hagelslag appeltaart avondeten
knuffelbeer verkleedkist buitenspelen verstoppertje tikkertje voetballen tennisbal badmuts
heksenbezem piratenschip vergrootglas speurneus geheimtaal schuilplaats zonsopgang
modderplas herfstblad kastanje dennenboom tulpenveld madelief brandnetel slakkenhuis
kikkervisje molshoop konijnenhol zwaluwen stofzuigen rillerig ademloos prikbord
trapleuning zolderkamer kelderdeur kussensloop politie traktatie kilometer centimeter
temperatuur museum energie batterij fantastisch ziekenhuis brandweerman verkeerslicht
tandenborstel gereedschap boodschappen handtekening nieuwsgierig geheimzinnig plotseling
belangrijk natuurlijk eigenlijk misschien schoolreisje speelkwartier gymzaal kleedkamer
scheidsrechter doelpunt wedstrijd kampioen dierentuin pretpark achtbaan reuzenrad
draaimolen suikerspin kermis goochelaar verrassing uitnodiging kinderfeestje ballonnen
""")
# niveau 5: groep 5-6 (nieuwe woorden), niveau 6 t/m 8: lijsten van groep 7
LEES[5] = _w("""
olifanten regenboog gedichten wandelen schaatsen schreeuwen gevangen ontmoeten prachtig aardbeien sinaasappel draken distel
bloemenwinkel groentesoep kippenhok varkensstal paardenstal hondenmand kattenbak
vogelhuisje bijenkorf wespennest vossenhol walvis zeepaardje zeester
strandbal schepnet golfslag zeilboot roeiboot vissersboot sluisdeur ophaalbrug windmolen
graanveld tractor hooiberg schuurdeur eierdoos broodrooster koekenpan soeplepel theepot
suikerpot fruitschaal keukenkast aanrecht slaapkamer badkamer woonkamer boekenkast
prentenboek stripboek puntenslijper lijmstift waskrijt vingerverf verhuizen verdedigen
verbergen vergeten verzinnen bedenken beschermen betalen bestellen ontsnappen ontvangen
herstellen overleggen opbergen aankleden uittrekken inpakken schoonmaken rondrennen
stoffig modderig winderig regenachtig slaperig hongerig dorstig bewolkt glibberig
plakkerig knisperend betoverd geschrokken verdrietig verlegen tevreden ondeugend
onzichtbaar ongelukkig onrustig vergadering herinnering verandering oefening beloning
wandeling uitstapje ontmoeting opdracht antwoord vraagteken hoofdletter leesteken
sterrenhemel zonnestraal regenpijp hagelsteen ijsbloemen sneeuwklokje krokussen
narcissen vergeetmeniet klaproos korenbloem boterbloem paardenbloem kruiwagen
grasmaaier tuinslang gieter harkje schoffel bloempot plantenbak
""")
LEES[6] = _w("""
politie vakantie traktatie informatie situatie conditie positie competitie
kilometer centimeter temperatuur natuur cultuur avonturen museum bagage horloge
energie batterij fantastisch technisch tropisch elektrisch praktisch logisch
muzikaal publiek techniek fabriek muziek ziekenhuis brandweerman verkeerslicht
tandenborstel gereedschap boodschappen handtekening gebeurtenis voorstelling
nieuwsgierig geheimzinnig verschillende plotseling belangrijk natuurlijk eigenlijk
misschien zenuwachtig ongelooflijk onmogelijk schoolplein speelkwartier gymzaal
kleedkamer scheidsrechter doelpunt strafschop wedstrijd kampioen toernooi supporter
stadion trampoline lunchpauze spinazie wetenschap zonsondergang verkeersbord
fietsenstalling parkeerplaats benzinepomp tankstation bushalte treinkaartje perron
reiziger koffer paspoort grensovergang vakantiepark postzegel envelop telefoon
computer toetsenbord beeldscherm printer internet wachtwoord spreekbeurt werkstuk
presentatie rapport proefwerk dictee woordenboek rekenmachine liniaal potlood
vulpen plakband agenda rooster gymles muziekles tekenles schoolreis schoolkamp
dierentuin pretpark achtbaan reuzenrad draaimolen suikerspin kermis goochelaar
acrobaat toeschouwer applaus schouder elleboog wenkbrauw wimpers knokkels longen
spieren skelet hersenen ruggengraat hartslag ademhaling verkoudheid koorts
hoofdpijn pleister verband apotheek huisarts tandarts operatie zorgvuldig
lieveheersbeestje boodschappenlijst waterkoker vaatwasser wasmachine strijkplank
afstandsbediening kapstok schoenendoos regenjas laarzen handschoenen sjaal
sneeuwpop sneeuwbalgevecht ijsbaan schaatsbaan sleetje kerstboom oliebollen
vuurwerk verlanglijstje verrassing uitnodiging kinderfeestje slingers ballonnen
""")
LEES[7] = _w("""
chauffeur journaal journalist cadeau bureau niveau plateau trottoir restaurant
ambulance centrum circus cirkel citroen cactus concert chocolade champignon
chirurg chaos chloor theater thermosfles ritme hobby pony typisch cyclus systeem
piramide dynamiet gymnastiek ruïne egoïst poëzie ideeën knieën zeeën reünie naïef
beïnvloeden universiteit kwaliteit activiteit elektriciteit nationaliteit
identiteit realiteit specialiteit creativiteit actueel individueel visueel
eventueel virtueel etalage reportage camouflage spionage sabotage monteur masseur
ingenieur directeur conducteur amateur croissant souvenir bouillon portemonnee
enquête crème café mysterieus nerveus serieus curieus ambitieus ambitie garage
etiket receptie accordeon saxofoon xylofoon trombone klarinet orkest dirigent
harmonica computerspel skateboard snowboard weekend sandwich milkshake popcorn
keeper coach penalty hockeystick basketbal honkbal badminton atletiek marathon
olympisch medaille trofee ceremonie sympathiek scheikunde microscoop experiment
thermometer barometer telescoop astronaut satelliet planeet komeet meteoriet
zwaartekracht atmosfeer horizon oceaan continent woestijn vulkaan tsunami orkaan
tornado cycloon lawine gletsjer aardbeving overstroming pinguïn giraffe chimpansee
gorilla cheeta jaguar flamingo pelikaan kameleon salamander octopus zeehond walrus
dinosaurus mammoet fossiel pyjama yoghurt caravan camping clown jongleur excursie
etui ansichtkaart website bibliotheek broccoli zee-egel auto-ongeluk
""")
LEES[8] = _w("""
aardrijkskunde geschiedenis kampioenschap trainingskamp voorjaarsvakantie
herfstvakantie kerstvakantie avondvierdaagse verkeersveiligheid onafhankelijk
aantrekkelijk waarschijnlijk onverwachts tegenwoordig verschrikkelijk buitengewoon
opmerkelijk noodzakelijk oorspronkelijk onvoorstelbaar onherkenbaar ondergronds
angstaanjagend herfststorm angstschreeuw slechtziend zelfstandig kunstschaatsen
ontdekkingsreis wetenschapper uitvinding sterrenkunde wereldkampioen natuurkunde
onderzeeboot zonnestelsel melkwegstelsel ruimtestation verantwoordelijk
gemeenteraad burgemeester gemeentehuis regering minister verkiezingen democratie
parlement ambassadeur diplomaat koninklijk hoogtevrees claustrofobie arrangement
reglement abonnement assortiment compliment temperament instrument monument
argument document ingrediënten bibliothecaris architect archeoloog archief
orchidee chrysant thermostaat theorie synoniem symbool symfonie mysterie
catastrofe chaotisch enthousiast enthousiasme karakteristiek gecompliceerd
geconcentreerd georganiseerd gereserveerd geïnteresseerd overweldigend
ongehoorzaam onvriendelijk behulpzaamheid zorgvuldigheid nauwkeurigheid
onzorgvuldig vanzelfsprekend desondanks tegelijkertijd voortdurend
hartverscheurend adembenemend oorverdovend ijskoud snikheet stokstijf
doodsbenauwd kletsnat pikdonker splinternieuw stampvol tjokvol dorpsstraat
kunstschilder voetbalstadion vingerafdruk ooggetuige psycholoog fysiotherapeut
laboratorium rhododendron verpleegkundige ziektekosten belastingdienst
onderwijzeres scheepsbeschuit schaatsenrijder slingerbeweging spreekwoorden
uitzonderlijk verwaarlozen achtervolging tentoonstelling nieuwsgierigheid
eigenaardig waterdicht windstilte dwarsfluit zandzakken prikkeldraad
""")
LEES[9] = _w("""
onwaarschijnlijk onvermijdelijk onherroepelijk ongeëvenaard onomkeerbaar
wetenschappelijk geschiedkundig natuurwetenschap ijzersterk kwalificatie communicatie
organisatie concentratie demonstratie consequentie frequentie intelligentie competentie
psychologisch fysiotherapie pseudoniem synthetisch hypothese hiërarchie choreograaf
chronologisch theoretisch ethiek methode sympathie atmosferisch catastrofaal
milieuvriendelijk schoolbibliotheek gemeentebestuur kinderboekenweek verkeersregelaar
brandweerkazerne politiebureau ziekenhuisbed ambulancebroeder televisieprogramma
computerprogramma spellingsregels werkwoordspelling rekenmachientje schaatskampioen
atletiekbaan zwemkampioenschap paralympisch kampioenschappen doelpuntenmaker
opgewektheid ongeduldigheid voorzichtigheid zelfvertrouwen verontwaardigd teleurgesteld
geïrriteerd gefrustreerd zenuwachtigheid gelijkwaardig rechtvaardig onrechtvaardig
verdraagzaam democratisch parlementair provinciaal internationaal transatlantisch
klimaatverandering duurzaamheid energiezuinig zonnepanelen windmolenpark
waterzuivering afvalscheiding kringloopwinkel microscopisch elektromagneet
onbetrouwbaar verwaarloosbaar onoverkomelijk weersverwachting luchtvaartuig
ruimteonderzoek sterrenwacht planetarium observatorium archeologisch
middeleeuwen ridderkasteel kruistochten ontdekkingstocht scheepvaart
handelsakkoord koloniaal slavernij afschaffing grondwet koningshuis
troonrede staatshoofd vertegenwoordiger belastingbetaler
""")

GROEP_NIVEAUS = {4: [1, 2, 3, 4], 5: [2, 3, 4, 5], 6: [3, 4, 5, 6], 7: [5, 6, 7, 8],
                 8: [6, 7, 8, 9]}
LEES_PER_DAG = 20
_leesplan = None


def lees_aantallen(t):
    """Aantal woorden per niveau: begin makkelijk, eind vooral de moeilijkste niveaus."""
    if GROEP <= 6:
        begin, eind = [12, 6, 2, 0], [1, 3, 7, 9]
    else:  # groep 7 en 8: meteen al wat pittige woorden erbij
        begin, eind = [7, 7, 4, 2], [1, 3, 7, 9]
    n = [round(b + (e - b) * t) for b, e in zip(begin, eind)]
    n[0] += LEES_PER_DAG - sum(n)
    return n


def _bouw_leesplan():
    gezien, lijsten = set(), []
    for niv in GROEP_NIVEAUS[GROEP]:
        schoon = []
        for w in LEES[niv]:
            if w not in gezien:
                gezien.add(w)
                schoon.append(w)
        lijsten.append(schoon)
    rijen = [_Rij(l, 700 + 10 * GROEP + i) for i, l in enumerate(lijsten)]
    plan = {}
    for dag in range(1, AANTAL_DAGEN + 1):
        t = (dag - 1) / max(1, AANTAL_DAGEN - 1)
        woorden = []
        for rij, k in zip(rijen, lees_aantallen(t)):
            woorden += rij.neem(k)
        plan[dag] = woorden
    return plan


def gen_lezen(dagnummer):
    global _leesplan
    if _leesplan is None:
        _leesplan = _bouw_leesplan()
    return {"titel": "Technisch lezen", "woorden": _leesplan[dagnummer]}
