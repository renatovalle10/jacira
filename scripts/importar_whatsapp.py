import re, json, sys, unicodedata
from datetime import datetime

src, out = sys.argv[1], sys.argv[2]
raw = open(src, encoding="utf-8").read().replace("‎", "")
HDR = re.compile(r"^\[(\d{1,2}/\d{1,2}/\d{2}), (\d{1,2}:\d{2}:\d{2} [AP]M)\] ([^:]+): ", re.M)

msgs = []
ms = list(HDR.finditer(raw))
for i, m in enumerate(ms):
    end = ms[i + 1].start() if i + 1 < len(ms) else len(raw)
    body = raw[m.end():end].strip()
    dt = datetime.strptime(m.group(1) + " " + m.group(2), "%m/%d/%y %I:%M:%S %p")
    msgs.append((dt, m.group(3), body))

def norm(s):
    return "".join(c for c in unicodedata.normalize("NFD", s.lower()) if unicodedata.category(c) != "Mn")

CITIES = [("santa barbara", "Santa Bárbara d'Oeste"), ("sbo", "Santa Bárbara d'Oeste"),
          ("americana", "Americana"), ("nova odessa", "Nova Odessa"), ("sumare", "Sumaré"),
          ("limeira", "Limeira"), ("campinas", "Campinas"), ("piracicaba", "Piracicaba"),
          ("hortolandia", "Hortolândia"), ("paulinia", "Paulínia"), ("monte mor", "Monte Mor"),
          ("capivari", "Capivari"), ("rio das pedras", "Rio das Pedras"), ("valinhos", "Valinhos")]

AREAS = [
    ("Logística", ["conferente", "estoque", "almoxarif", "logistica", "empilhadeir", "estoquista", "motorista", "entregador", "expedicao", "carga e descarga", "separador"]),
    ("Comércio", ["caixa", "vendedor", "repositor", "atendente", "balconista", "loja", "supermercado", "acougue", "padaria", "comercial", "promotor"]),
    ("Indústria", ["producao", "confeccao", "revisao", "ajudante geral", "travete", "impressor", "operador de", "dobra", "embalage", "operador de maquina", "operador textil", "textil", "tecelagem", "serralheiro", "solda", "torneiro", "metalurg", "fabrica", "industria", "costureira", "overloque", "remalhadeira", "enfestador", "injetora", "mecanico", "eletricista", "manutencao"]),
    ("Alimentação", ["cozinha", "cozinheir", "garcom", "garconete", "lanchonete", "restaurante", "pizzaiolo", "chapeiro"]),
    ("Administrativo", ["administrativ", "recepcionista", "auxiliar de escritorio", "financeiro", "rh ", "recursos humanos", "contab", "faturamento", "secretaria", "analista"]),
    ("Serviços gerais", ["limpeza", "servicos gerais", "zelador", "porteiro", "jardineiro", "copeira", "domestica", "diarista"]),
    ("Saúde", ["enfermag", "cuidador", "farmac", "dentista", "saude", "clinica", "hospital"]),
    ("Construção", ["pedreiro", "construcao", "obra", "pintor", "encanador", "instalador"]),
]

EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
PHONE = re.compile(r"\(?\b(1\d)\)?[\s.-]*(9\s?\d{4})[\s.-]?(\d{4})\b")
EMOJI = re.compile(r"[\U0001F000-\U0001FAFF☀-➿️‍*_~]")

def clean(s):
    s = EMOJI.sub("", s)
    s = re.sub(r"\s+", " ", s).strip(" -–—:|.!")
    return s

BAD = re.compile(r"^(confira|residir|principais|\d+\s*vagas?\s*dispon|dispon|responsabilidade|requisito|sal[aá]rio|empresa|atividade|benef[ií]cio|local|hor[aá]rio|escala|perfil|interessad|enviar|envie|como se|contato|disponi|oportunidade|estamos|bom dia|boa tarde|ol[aá]|aten[cç][aã]o|importante|para\b|vaga de emprego$|vagas? dispon|<)", re.I)
ROLE = re.compile(r"auxiliar|aux\.|ajudante|operador|assistente|analista|tecnic|vendedor|atendente|caixa|repositor|motorista|mecanic|eletricista|soldador|serralheiro|costureir|cozinh|balconista|almoxarif|conferente|estoquista|empilhadeir|revisor|supervisor|coordenador|gerente|lider|encarregado|recepcionista|porteiro|zelador|pedreiro|pintor|estagi|aprendiz|desenhista|projetista|comprador|professor|enfermeir|cuidador|instalador|montador|inspetor|operadora|torneiro|frentista|garcom|garconete|padeiro|confeiteir|acougueiro|lavador|limpeza|separador|embalador|vigilante|copeir|faxineir|bartender|barman|promotor|consultor|programador|designer|desenvolvedor|tecelao|remalhadeira|enfestador|virador|camareir|secretari|recrutador|fiscal|contab|marketing")
def strip_t(t):
    t = re.sub(r"^[#•·\-–\s]+", "", t)
    t = re.sub(r"^alerta de vaga\s*:?\s*", "", t, flags=re.I)
    t = re.sub(r"^\d+\s+vagas?\s+(de\s+|para\s+)?", "", t, flags=re.I)
    t = re.sub(r"\s*(recrutamento\s+)?sbo\s*rh\s*$", "", t, flags=re.I)
    t = re.sub(r"^(vagas?|cargo|fun[cç][aã]o)\s*(aberta|de emprego|urgente|noturna|dispon[ií]vel)?\s*(in[ií]cio imediato)?\s*[:–\-|]?\s*", "", t, flags=re.I)
    t = re.sub(r"^de\s+", "", t, flags=re.I)
    t = re.sub(r"\s*[/–\-|(]\s*\d+\s*vagas?\s*\(?s?\)?.*$", "", t, flags=re.I)
    t = re.sub(r"\s*[–\-/|]\s*(americana|santa b|sbo|nova odessa|sumar|limeira|campinas|piracicaba)[^–\-|]*$", "", t, flags=re.I)
    t = re.sub(r"\(?\s*urgente\s*\)?|in[ií]cio imediato", "", t, flags=re.I)
    return t.strip(" -–:/|,!")
def ok(t):
    return 3 < len(t) < 70 and not re.search(r"jacira|contrata|r\$|@|http|imagem|oportunidade|empresa|ltda", t, re.I) and not BAD.match(t)
def title_of(body):
    lines = [l for l in (clean(x) for x in body.splitlines()) if l]
    lines = [re.sub(r"^\[?Encaminhada\]?\s*", "", l, flags=re.I) for l in lines][:14]
    for l in lines:
        m = re.match(r"^(?:vaga|cargo|fun[cç][aã]o|posi[cç][aã]o)\s*(?:aberta)?\s*[:–\-|]\s*(.+)$", l, re.I)
        if m:
            t = strip_t(m.group(1))
            if ok(t): return t
    for l in lines[:6]:
        if re.search(r"\bvagas?\b", l, re.I):
            t = strip_t(l)
            if ok(t) and not re.match(r"^vagas?$", t, re.I): return t
    for l in lines[:8]:
        letters=[c for c in l if c.isalpha()]
        if letters and sum(c.isupper() for c in letters) > .8*len(letters):
            t = strip_t(l)
            if ok(t) and not re.match(r"^(temos vagas|vagas?)$", t, re.I): return t
    for l in lines[:6]:
        t = strip_t(l)
        if ok(t) and len(t.split()) <= 7 and ROLE.search(norm(t)): return t
    return None

def title_case(t):
    small = {"de", "da", "do", "das", "dos", "e", "em", "a", "o", "para", "com"}
    t = clean(t).rstrip(";,")
    if t.isupper() or sum(c.isupper() for c in t) > sum(c.isalpha() for c in t) * 0.5:
        w = t.lower().split()
        t = " ".join(x if (i and x in small) else x[:1].upper() + x[1:] for i, x in enumerate(w))
    return t[:80]

vagas, seen = [], set()
for dt, who, body in msgs:
    if who.strip() != "Jacira Chavare" or "omitid" in body[:80] or len(body) < 140:
        continue
    n = norm(body)
    if "vaga" not in n and "curriculo" not in n:
        continue
    email = EMAIL.search(body)
    email = email.group(0).rstrip(".") if email else None
    wa = None
    for pm in PHONE.finditer(body):
        ctx = norm(body[max(0, pm.start() - 80):pm.end() + 10])
        if "whats" in ctx or "wpp" in ctx or "zap" in ctx or not email:
            wa = "55" + pm.group(1) + re.sub(r"\D", "", pm.group(2) + pm.group(3))
            break
    if not email and not wa:
        continue
    t = title_of(body)
    if not t:
        continue
    t = title_case(t)
    city = None
    best = None
    for key, name in CITIES:
        mm = re.search(r"\b" + key + r"\b", n)
        if mm and (best is None or mm.start() < best):
            best, city = mm.start(), name
    area = "Outros"
    tn = norm(t) + " "
    for a, kws in AREAS:
        if any(k in tn for k in kws):
            area = a; break
    else:
        for a, kws in AREAS:
            if a != "Saúde" and any(k in n for k in kws):
                area = a; break
    assunto = None
    am = re.search(r"sigla\s+[\"“']?(.+?)[\"”']?\s+no\s+(?:campo\s+)?assunto", body, re.I) or \
         re.search(r"assunto\s*[:\-–]\s*[\"“']?([^\n\"”']{2,60})", body, re.I)
    if am:
        assunto = clean(am.group(1))
    tags = []
    if "urgente" in n: tags.append("Urgente")
    if "inicio imediato" in n: tags.append("Início imediato")
    if re.search(r"(nao|sem) (ha necessidade de |precisa de |exige )?experiencia", n): tags.append("Sem experiência")
    sal = re.search(r"sal[aá]rio[^\n:]*[:\-]?\s*([^\n]{2,60})", body, re.I)
    salario = clean(sal.group(1)) if sal else None
    texto = re.sub(r"^\[?Encaminhada\]?\s*", "", body).strip()
    key = (norm(t), city, email or wa)
    if key in seen:
        continue
    seen.add(key)
    vagas.append(dict(titulo=t, cidade=city or "Região", area=area, tags=tags, salario=salario,
                      email=email, whatsapp=wa, assunto=assunto,
                      data=dt.strftime("%Y-%m-%dT%H:%M"), texto=texto))

vagas.sort(key=lambda v: v["data"], reverse=True)
for i, v in enumerate(vagas, 1):
    v["id"] = i
with open(out, "w", encoding="utf-8") as f:
    f.write("// Gerado a partir da exportação do grupo de WhatsApp\nwindow.VAGAS = ")
    json.dump(vagas, f, ensure_ascii=False, indent=1)
    f.write(";\n")
print(len(vagas))
from collections import Counter
print(Counter(v["cidade"] for v in vagas).most_common())
print(Counter(v["area"] for v in vagas).most_common())
print(sum(1 for v in vagas if v["email"]), sum(1 for v in vagas if v["whatsapp"] and not v["email"]))
