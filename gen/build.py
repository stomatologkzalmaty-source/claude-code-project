# -*- coding: utf-8 -*-
"""Собирает 10 страниц районов. Запуск: python3 gen/build.py (из корня репозитория)."""
import re, json, sys, os, html
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from data import D, BR
TPL = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'template-alatauskiy-raion.html')
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.dirname(HERE)
t = open(TPL, encoding='utf-8').read()
SITE = 'https://stomatolog24.kz'

def sec(blk, src=t):
    s = src.find('<section data-blk="%s"' % blk); e = src.find('</section>', s) + 10
    return s, e
def blk_div(blk, src=t):
    s = src.find('<div class="s24-blk s24-b%s">' % blk); e = src.find('<!-- nominify end -->', s)
    return s, e
def rec_range(blk, src):
    s = src.find('<section data-blk="%s"' % blk)
    rs = src.rfind('<div id="rec', 0, s); re_ = src.find('<div id="rec', s)
    return rs, re_
def first_svg(marker, src=t, start=0):
    i = src.find(marker, start); s = src.find('<svg', i); e = src.find('</svg>', s) + 6
    return src[s:e]

hs, he = sec('21'); HERO = t[hs:he]
as_, ae = sec('22'); ABOUT = t[as_:ae]
fs, fe = sec('23'); FAQ = t[fs:fe]
SVG_BTN = first_svg('class="s24-btn" href="#popup:zayavka"', HERO)
SVG_TEL = first_svg('class="s24-btn s24-btn--ghost"', HERO)
SVG_WA = first_svg('class="s24-dh-wa"', HERO)
SVG_CK = first_svg('class="s24-dh-ck"', HERO)
HERO_VIS = HERO[HERO.find('<div class="s24-dh-vis">'):HERO.rfind('</div>', 0, HERO.find('<script'))]
ICO = re.findall(r'<span class="s24-ico">(<svg[\s\S]*?</svg>)</span>', ABOUT)
SVG_DTCK = first_svg('class="s24-dt-ck"', ABOUT)
SVG_PL = first_svg('class="s24-fq-pl"', FAQ)
FAQ_ASIDE = FAQ[FAQ.find('<aside'):FAQ.find('</aside>') + 8]
IMG = re.search(r'<figure class="s24-dt-fot">[\s\S]*?</figure>', ABOUT).group(0)

NP_CSS = """
.s24-b22 .s24-np{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px 14px;list-style:none;margin:0;padding:0}
.s24-b22 .s24-np li{border:1px solid var(--line);border-radius:12px;padding:11px 14px;line-height:1.3}
.s24-b22 .s24-np b{display:block;font-weight:700;font-size:16px}
.s24-b22 .s24-np small{display:block;margin-top:3px;font-size:13px;opacity:.75}
.s24-b22 .s24-np-lead{max-width:860px}
.s24-b22 .s24-np-lead a{color:var(--accent);text-decoration:underline;text-underline-offset:3px}
@media(max-width:900px){.s24-b22 .s24-np{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:560px){.s24-b22 .s24-np{grid-template-columns:1fr}}
"""
PH = ['открыто сейчас', 'круглосуточно', 'днём и ночью', 'открыто ночью', 'без выходных, 24/7']

def e(s): return html.escape(s, quote=True)
def url(d, kid): return ('/detskaya-stomatologiya-' if kid else '/stomatologiya-') + d['slug']

def page(d, kid):
    K = 'Детская стоматология' if kid else 'Стоматология'
    U = url(d, kid); sib = url(d, not kid)
    brs = ', '.join('%s (%s)' % (BR[b][1], BR[b][2]) for b in d['br'])
    title = ('%s: %s, %s и сёла — днём и ночью' if kid else '%s: %s, %s и сёла — круглосуточно') % (K, d['nom'], d['center'])
    if kid:
        desc = 'Детская стоматология для жителей %s: принимаем детей с 3 лет днём и ночью в Алматы, без записи. %s и ещё %d сёл. Осмотр 0 ₸, лечение от 20 000 ₸.' % (d['gen'], d['center'], len(d['np']) - 1)
        h1 = 'Детская стоматология для %s: <span class="s24-acc">днём и ночью</span>, без записи' % d['gen']
        sub = 'В сёлах района наших филиалов пока нет. Ребёнка с острой болью можно привезти в Алматы в любое время суток: принимаем детей с 3 лет круглосуточно, без выходных. Осмотр и консультация бесплатно.'
        pts = ['Дети с 3 лет — днём и ночью, без записи', 'Лечение и удаление молочного зуба от 20 000 ₸', 'Цена ночью та же, что днём']
    else:
        desc = 'Стоматология для жителей %s: 6 круглосуточных филиалов в Алматы, приём без записи днём и ночью. %s и ещё %d сёл. Осмотр 0 ₸, лечение от 20 000 ₸.' % (d['gen'], d['center'], len(d['np']) - 1)
        h1 = 'Стоматология для %s: <span class="s24-acc">круглосуточно</span>, без записи' % d['gen']
        sub = 'В сёлах района наших филиалов пока нет. С острой болью можно приехать в Алматы в любое время суток: 6 филиалов открыты 24/7, без выходных и праздников. Осмотр и консультация бесплатно.'
        pts = ['Открыто сейчас: 6 филиалов в Алматы, круглосуточно', 'Лечение и удаление зуба от 20 000 ₸', 'Цена ночью та же, что днём']
    crumb = '%s: %s' % (K, d['nom'])
    bc = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Главная", "item": SITE + "/"},
        {"@type": "ListItem", "position": 2, "name": "Круглосуточная стоматология в Алматы", "item": SITE + "/kruglosutochnaya-stomatologiya"},
        {"@type": "ListItem", "position": 3, "name": crumb, "item": SITE + U}]}
    hero = ('<section data-blk="21" class="s24 s24-dh" id="hero"> <div class="s24-w s24-dh-grid"> <div class="s24-dh-txt">'
        '<nav class="s24-dh-bc" aria-label="Вы здесь"><a href="/">Главная</a><i aria-hidden="true">›</i><a href="/kruglosutochnaya-stomatologiya">Круглосуточная стоматология в Алматы</a><i aria-hidden="true">›</i><span aria-current="page">%s</span></nav>'
        '<div class="s24-dh-top"><p class="s24-tag"><span class="s24-dot"></span>%s · Алматинская область</p></div>'
        '<h1 class="s24-h1">%s</h1><p class="s24-dh-sub">%s</p>'
        '<div class="s24-dh-btns"><a class="s24-btn" href="#popup:zayavka">%sОставить заявку: подскажем филиал</a><a class="s24-btn s24-btn--ghost" href="tel:+77076226272">%sПозвонить</a></div>'
        '<a class="s24-dh-wa" href="https://wa.me/77074873000">%sНаписать в WhatsApp</a>'
        '<ul class="s24-dh-pts">%s</ul></div>%s</div>'
        '<script type="application/ld+json">%s</script></section>') % (
        e(crumb), e(d['nom']), h1, sub, SVG_BTN, SVG_TEL, SVG_WA,
        ''.join('<li><span class="s24-dh-ck">%s</span>%s</li>' % (SVG_CK, p) for p in pts), HERO_VIS,
        json.dumps(bc, ensure_ascii=False))

    if kid:
        lead = [
         'Эта страница — для родителей из %s%s: из %s. Своей детской стоматологии во многих сёлах нет, а зуб у ребёнка чаще всего начинает болеть вечером или ночью.' % (d['gen'], d['alt'], d['main']),
         'stomatolog24kz — сеть из 6 филиалов в Алматы. Детей с 3 лет принимаем днём и ночью, без выходных и праздников. Ночью работают те же врачи, что и днём. С малышом младше 3 лет сначала напишите администратору: он скажет, есть ли сейчас врач и в каком филиале.',
         'Приём без записи, по живой очереди. Осмотр и консультация бесплатно, цену врач называет после осмотра, до начала лечения. Детская комната есть в филиале Шугыла на Байтели батыра, 19.']
        cards = [('Кариес молочного зуба', 'От 20 000 ₸. Анестезия и снимок при лечении входят в цену.'),
                 ('Пульпит у ребёнка', 'Острая боль ночью, зуб реагирует на холодное и горячее. Лечение от 20 000 ₸.'),
                 ('Удаление молочного зуба', 'От 20 000 ₸, днём и ночью. Если зуб шатается и мешает — тоже приезжайте.'),
                 ('Флюс, отёк щеки', 'Не грейте щёку и не ждите утра. Периодонтит у детей — от 40 000 ₸.'),
                 ('Травма зуба', 'Ребёнок упал, зуб откололся или сместился — везите сразу, принимаем круглосуточно.'),
                 ('Осмотр и снимок', 'Осмотр бесплатно. Снимок входит в цену лечения, без лечения — 3 000 ₸.')]
        sh_c = 'С чем привозят детей из %s' % d['gen']
    else:
        lead = [
         'Эта страница — для жителей %s%s: %s. Во многих сёлах района стоматологии нет или она закрывается вечером, а зуб чаще всего начинает болеть ночью.' % (d['gen'], d['alt'], d['main']),
         'stomatolog24kz — сеть из 6 филиалов в Алматы. Все открыты круглосуточно, без выходных и праздников. Ночью принимают те же врачи, что и днём, и делают то же самое: лечение, пломбы, каналы, удаление, вскрытие абсцесса.',
         'Приём без записи, по живой очереди: ждать от 10–15 минут до часа и больше. Осмотр и консультация бесплатно, цену врач называет после осмотра и снимка, до начала лечения. Ночного тарифа нет.']
        cards = [('Острая зубная боль', 'Снимем боль и поставим временную пломбу — от 20 000 ₸. Днём и ночью.'),
                 ('Лечение зубов', 'Кариес, пломба, каналы. От 20 000 ₸, снимок и анестезия в цене.'),
                 ('Удаление', 'Простое от 20 000 ₸, зуб мудрости от 25 000 ₸, сложное от 30 000 ₸.'),
                 ('Флюс и абсцесс', 'Вскрываем в любое время суток. Не грейте щёку, приезжайте.'),
                 ('Дети', 'С 3 лет — днём и ночью. С малышом младше 3 лет сначала напишите администратору.'),
                 ('Коронки и протезы', 'Коронка от 50 000 ₸, съёмный протез от 50 000 ₸. Можно в рассрочку Kaspi.')]
        sh_c = 'С чем приезжают из %s' % d['gen']
    rows = ''.join('<tr><td data-k="Филиал">%s</td><td data-k="Адрес">%s, %s</td><td data-k="Режим">круглосуточно, без выходных</td></tr>' % (BR[b][0], BR[b][1], BR[b][2]) for b in d['br'])
    cards_h = ''.join('<li class="s24-card s24-dt-c s24-rv"><span class="s24-ico">%s</span><h3 class="s24-h3">%s</h3><p>%s</p></li>' % (ICO[i % len(ICO)], a, b) for i, (a, b) in enumerate(cards))
    chips = ''.join('<li><b>%s %s</b><small>%s · приём в Алматы</small></li>' % (K, e(n), PH[i % len(PH)]) for i, n in enumerate(d['np']))
    np_lead = ('В этих населённых пунктах наших филиалов пока нет: мы принимаем их жителей в Алматы, круглосуточно. '
               'Найдите своё село в списке — всего %d населённых пунктов %s. %s') % (
               len(d['np']), d['gen'],
               ('Для взрослых — страница <a href="%s">стоматология: %s</a>.' % (sib, d['nom'])) if kid else
               ('Для детей — отдельная страница <a href="%s">детская стоматология: %s</a>.' % (sib, d['nom'])))
    how = [d['route'],
           'Позвоните или напишите в WhatsApp перед выездом: оператор скажет, в каком филиале сейчас меньше очередь и куда ближе ехать',
           ('Возьмите с собой документ ребёнка и предупредите об аллергии на лекарства, если она есть' if kid else 'Если есть аллергия на анестетики, скажите об этом врачу: пробу делаем на месте, 2 000 ₸ за один вид'),
           'Цена во всех 6 филиалах одна, ночного тарифа нет: приедете в 3 часа ночи — заплатите как днём',
           'Осмотр и консультация бесплатно в каждом филиале, оплатить лечение можно в рассрочку Kaspi']
    how_h = ''.join('<li><span class="s24-dt-ck">%s</span><span>%s</span></li>' % (SVG_DTCK, x) for x in how)
    others = ', '.join('<a href="%s">%s</a>' % (url(o, kid), o['nom']) for o in D if o is not d)
    about = ('<section data-blk="22" class="s24 s24-dt s24-sec" id="about"> <div class="s24-w">'
        '<div class="s24-dt-top s24-dt-top--f"><div class="s24-dt-head"><p class="s24-tag">%s</p>'
        '<h2 class="s24-h2">%s для жителей %s: <span class="s24-acc">открыто сейчас</span>, днём и ночью</h2>'
        '<div class="s24-dt-lead">%s</div></div>%s</div>'
        '<div class="s24-dt-part"><h3 class="s24-dt-sh">Куда ехать из %s: ближайшие филиалы</h3><div class="s24-dt-tw"><table class="s24-dt-t"><thead><tr><th>Филиал</th><th>Адрес</th><th>Режим</th></tr></thead><tbody>%s</tbody></table></div></div>'
        '<div class="s24-dt-part"><h3 class="s24-dt-sh">%s</h3><ul class="s24-dt-cards">%s</ul></div>'
        '<div class="s24-dt-part" id="sela"><h3 class="s24-dt-sh">%s: %s и все сёла района</h3><p class="s24-np-lead">%s</p><ul class="s24-np">%s</ul></div>'
        '<div class="s24-dt-part"><h3 class="s24-dt-sh">Как доехать и что нужно знать</h3><ul class="s24-dt-list">%s</ul></div>'
        '<div class="s24-dt-note s24-rv"><span class="s24-ico">%s</span><p>Все шесть адресов и телефоны — на странице <a href="/kruglosutochnaya-stomatologiya-adresa-telefony">адреса и телефоны</a>. Принимаем и соседние районы области: %s.</p></div>'
        '<div class="s24-dt-btns"><a class="s24-btn" href="#popup:zayavka">Записаться на бесплатный осмотр</a><a class="s24-btn s24-btn--ghost" href="tel:+77076226272">Позвонить</a></div>'
        '</div></section>') % (
        e(d['nom']) + ' · ' + d['center'], K, d['gen'], ''.join('<p>%s</p>' % p for p in lead),
        IMG, d['gen'], rows, sh_c, cards_h, K, d['center'], np_lead, chips, how_h, ICO[0], others)

    if kid:
        qa = [('Есть ли детская стоматология %s?' % d['prep'],
               'В сёлах %s наших филиалов пока нет. Детей из района принимаем в Алматы: %s. Все филиалы работают круглосуточно, без выходных.' % (d['gen'], brs)),
              ('Детская стоматология открыта сейчас, ночью?',
               'Да. Детей с 3 лет принимаем днём и ночью, без выходных и праздников. Ночью принимают те же врачи, что и днём. Подробнее — <a href="/detskaya-stomatologiya-nochyu">детская стоматология ночью</a>.'),
              ('С какого возраста принимаете детей?',
               'С 3 лет — в любое время суток. С малышом младше 3 лет сначала напишите администратору: он скажет, есть ли сейчас врач и в каком филиале.'),
              ('Сколько стоит лечение зуба ребёнку?',
               'Кариес, пульпит и удаление молочного зуба — от 20 000 ₸, периодонтит у детей — от 40 000 ₸. Осмотр бесплатно. Точную сумму врач называет после осмотра, до начала лечения. Ночью цена та же. Все цены — в <a href="/stomatolog-ceny-almaty">прайсе</a>.'),
              ('Куда везти ребёнка из %s?' % d['gen'],
               d['route'] + ' Не уверены — позвоните, оператор подскажет.'),
              ('Нужно ли записываться заранее?',
               'Нет, приём идёт по живой очереди. Но лучше позвонить или написать в WhatsApp перед выездом: предупредим врача и скажем, в каком филиале сейчас меньше людей.')]
        fq_h = 'Вопросы родителей из <span class="s24-acc">%s</span>' % d['gen']
    else:
        qa = [('Есть ли круглосуточная стоматология %s?' % d['prep'],
               'В сёлах %s наших филиалов пока нет. Жителей района принимаем в Алматы: %s. Все филиалы работают круглосуточно, без выходных.' % (d['gen'], brs)),
              ('Стоматология открыта сейчас? А ночью?',
               'Да. Все 6 филиалов открыты 24/7, без выходных и праздников. Ночью принимают те же врачи, что и днём: лечение, пломбы, каналы, удаление, вскрытие абсцесса. Подробнее — <a href="/kruglosutochnaya-stomatologiya">круглосуточная стоматология</a>.'),
              ('Куда ближе ехать из %s?' % d['gen'],
               d['route'] + ' Не уверены — позвоните, оператор подскажет.'),
              ('Сколько стоит приём, если приехать ночью?',
               'Столько же, сколько днём: ночного тарифа нет. Лечение и удаление от 20 000 ₸, осмотр и консультация бесплатно. Цену врач называет до начала лечения. Все цены — в <a href="/stomatolog-ceny-almaty">прайсе</a>.'),
              ('Принимаете ли детей из района?',
               'Да, детей с 3 лет принимаем днём и ночью. Подробнее — <a href="%s">детская стоматология: %s</a>.' % (sib, d['nom'])),
              ('Нужно ли записываться заранее?',
               'Нет, приём идёт по живой очереди: ждать от 10–15 минут до часа и больше. Лучше позвонить или написать в WhatsApp перед выездом: предупредим врача и подскажем филиал.')]
        fq_h = 'Вопросы жителей <span class="s24-acc">%s</span>' % d['gen']
    strip = lambda s: re.sub(r'<[^>]+>', '', s)
    ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": strip(a)}} for q, a in qa]}
    items = ''.join('<details class="s24-fq-it"%s><summary><h3 class="s24-fq-q">%s</h3><span class="s24-fq-pl" aria-hidden="true">%s</span></summary><p>%s</p></details>' % (' open' if i == 0 else '', q, SVG_PL, a) for i, (q, a) in enumerate(qa))
    faq = ('<section data-blk="23" class="s24 s24-fq s24-sec" id="faq"> <div class="s24-w s24-fq-grid"> <div> <div class="s24-fq-head"><p class="s24-tag">%s</p><h2 class="s24-h2">%s</h2></div>'
           '<div class="s24-fq-list">%s</div></div>%s</div><script type="application/ld+json">%s</script></section>') % (
           e(d['nom']), fq_h, items, FAQ_ASIDE, json.dumps(ld, ensure_ascii=False))
    return dict(url=U, title=title, desc=desc, hero=hero, about=about, faq=faq)

def assemble(p):
    x = t
    for blk, new in (('23', p['faq']), ('22', p['about']), ('21', p['hero'])):
        s, e_ = sec(blk, x); x = x[:s] + new + x[e_:]
    s, _ = blk_div('22', x); i = x.find('<style>', s) + 7; x = x[:i] + NP_CSS + x[i:]
    for blk in ('56', '55', '54', '53', '52', '51'):
        a, b = rec_range(blk, x); x = x[:a] + x[b:]
    old = '/stomatologia-alatauskiy-raion'
    h_end = x.find('</head>'); h = x[:h_end]
    h = re.sub(r'<title>.*?</title>', lambda m: '<title>%s</title>' % e(p['title']), h, flags=re.S)
    h = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m.group(1) + e(p['desc']), h)
    h = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + e(p['title']), h)
    h = re.sub(r'(<meta property="og:description" content=")[^"]*', lambda m: m.group(1) + e(p['desc']), h)
    h = re.sub(r'<link rel="alternate" hreflang="kk"[^>]*>', '', h)
    h = h.replace(SITE + old, SITE + p['url'])
    h = h.replace('<head>', '<head><base href="%s/">' % SITE, 1)
    return h + x[h_end:]

def blocks(p):
    out = []
    for blk, name in (('21', 'БЛОК 1 — первый экран'), ('22', 'БЛОК 2 — текст, филиалы, список сёл'), ('23', 'БЛОК 3 — вопросы и ответы')):
        s, e_ = blk_div(blk); b = t[s:e_].rstrip()
        ss, se = sec(blk, b); b = b[:ss] + p[{'21': 'hero', '22': 'about', '23': 'faq'}[blk]] + b[se:]
        if blk == '22': i = b.find('<style>') + 7; b = b[:i] + NP_CSS + b[i:]
        out.append('<!-- ===== %s ===== -->\n%s\n' % (name, b))
    return out

os.makedirs(OUT + '/preview', exist_ok=True); os.makedirs(OUT + '/tilda', exist_ok=True)
meta = []
for kid in (False, True):
    for d in D:
        p = page(d, kid); name = p['url'].strip('/')
        open('%s/preview/%s.html' % (OUT, name), 'w', encoding='utf-8').write(assemble(p))
        for i, b in enumerate(blocks(p), 1):
            open('%s/tilda/%s__blok-%d.html' % (OUT, name, i), 'w', encoding='utf-8').write(b)
        meta.append((p['url'], p['title'], p['desc'], len(d['np'])))
with open(OUT + '/SEO-настройки-страниц.md', 'w', encoding='utf-8') as f:
    f.write('# Настройки 10 страниц (URL, title, description)\n\n')
    for u, ti, de, n in meta:
        f.write('## %s\n- **Адрес страницы:** `%s`\n- **Title (%d зн.):** %s\n- **Description (%d зн.):** %s\n- **Населённых пунктов в списке:** %d\n\n' % (u, u, len(ti), ti, len(de), de, n))
for m in meta: print(m[0], len(m[1]), len(m[2]), m[3])
