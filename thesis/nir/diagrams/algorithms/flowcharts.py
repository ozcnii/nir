#!/usr/bin/env python3
"""Схемы алгоритмов подраздела 2.5 по ГОСТ 19.701-90 (как в курсовом проекте 6 семестра).

Терминатор – скруглённый прямоугольник, процесс – прямоугольник, данные – параллелограмм,
решение – ромб, соединитель – окружность. Линии ортогональные; основное направление
сверху вниз и слева направо без стрелок, стрелки – на возвратах и входах после поворота.
Запуск: python3 flowcharts.py && rsvg-convert -z 3 -b white <имя>.svg -o ../<имя>.png
"""
import os

FONT = "Arial, 'Helvetica Neue', sans-serif"
STROKE = "#000000"; SW = 1.6; FS = 16; LH = 19
OUT = os.path.dirname(os.path.abspath(__file__))


class Chart:
    def __init__(self):
        self.s = []; self.N = {}

    def node(self, nid, k, x, y, w, h, *t):
        self.N[nid] = dict(k=k, x=x, y=y, w=w, h=h, t=list(t))
        return self

    def t(self, n): return self.N[n]['y'] - self.N[n]['h'] / 2
    def b(self, n): return self.N[n]['y'] + self.N[n]['h'] / 2
    def l(self, n): return self.N[n]['x'] - self.N[n]['w'] / 2
    def r(self, n): return self.N[n]['x'] + self.N[n]['w'] / 2
    def x(self, n): return self.N[n]['x']
    def y(self, n): return self.N[n]['y']

    def line(self, pts, arrow=False):
        p = ' '.join(f'{a:.1f},{b:.1f}' for a, b in pts)
        m = ' marker-end="url(#arr)"' if arrow else ''
        self.s.append(f'<polyline points="{p}" fill="none" stroke="{STROKE}" stroke-width="{SW}"{m}/>')

    def down(self, a, b, arrow=False):
        self.line([(self.x(a), self.b(a)), (self.x(a), self.t(b))], arrow)

    def label(self, x, y, s, anchor="start"):
        self.s.append(f'<text x="{x:.1f}" y="{y:.1f}" fill="{STROKE}" font-size="{FS - 1}" text-anchor="{anchor}">{s}</text>')

    def _text(self, cx, cy, lines):
        y0 = cy - (len(lines) - 1) * LH / 2
        t = f'<text x="{cx}" y="{y0}" text-anchor="middle" dominant-baseline="central" fill="{STROKE}">'
        for i, ln in enumerate(lines):
            t += f'<tspan x="{cx}" dy="{0 if i == 0 else LH}">{ln}</tspan>'
        return t + '</text>'

    def _shape(self, n):
        x, y, w, h, k = n['x'], n['y'], n['w'], n['h'], n['k']
        st = f'fill="white" stroke="{STROKE}" stroke-width="{SW}"'
        if k == 'rect':
            self.s.append(f'<rect x="{x-w/2}" y="{y-h/2}" width="{w}" height="{h}" {st}/>')
        elif k == 'term':
            self.s.append(f'<rect x="{x-w/2}" y="{y-h/2}" width="{w}" height="{h}" rx="{h/2}" ry="{h/2}" {st}/>')
        elif k == 'io':
            s = 14
            self.s.append(f'<polygon points="{x-w/2+s},{y-h/2} {x+w/2},{y-h/2} {x+w/2-s},{y+h/2} {x-w/2},{y+h/2}" {st}/>')
        elif k == 'dia':
            self.s.append(f'<polygon points="{x},{y-h/2} {x+w/2},{y} {x},{y+h/2} {x-w/2},{y}" {st}/>')
        elif k == 'pred':
            self.s.append(f'<rect x="{x-w/2}" y="{y-h/2}" width="{w}" height="{h}" {st}/>')
            self.s.append(f'<line x1="{x-w/2+10}" y1="{y-h/2}" x2="{x-w/2+10}" y2="{y+h/2}" stroke="{STROKE}" stroke-width="{SW}"/>')
            self.s.append(f'<line x1="{x+w/2-10}" y1="{y-h/2}" x2="{x+w/2-10}" y2="{y+h/2}" stroke="{STROKE}" stroke-width="{SW}"/>')
        elif k == 'conn':
            self.s.append(f'<circle cx="{x}" cy="{y}" r="{w/2}" {st}/>')
        self.s.append(self._text(x, y, n['t']))

    def save(self, name, w, h):
        hdr = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
               f'font-family="{FONT}" font-size="{FS}"><rect width="{w}" height="{h}" fill="white"/>'
               f'<defs><marker id="arr" markerWidth="10" markerHeight="10" refX="8" refY="3" orient="auto" '
               f'markerUnits="userSpaceOnUse"><path d="M0,0 L8,3 L0,6 z" fill="{STROKE}"/></marker></defs>')
        shapes = []
        for n in self.N.values():
            keep = self.s; self.s = shapes; self._shape(n); self.s = keep
        open(os.path.join(OUT, name + '.svg'), 'w').write(hdr + ''.join(self.s) + ''.join(shapes) + '</svg>')


def column(c, Xc, top, gap, seq):
    y = top
    for item in seq:
        nid, k, w, h = item[:4]; t = item[4:]
        extra = 0
        if isinstance(t[-1], int):
            extra = t[-1]; t = t[:-1]
        y += extra
        c.node(nid, k, Xc, y + h / 2, w, h, *t)
        y += h + gap
    return y


# ------------------------------------------------------------- рисунок 32: сбор
def build_collect():
    c = Chart(); Xc = 450; XL = 140
    end = column(c, Xc, 20, 30, [
        ('start', 'term', 150, 42, 'Начало'),
        ('in', 'io', 320, 52, 'Ввести параметры сбора'),
        ('mode', 'dia', 290, 96, 'Задан адрес', 'карточки?'),
        ('scope', 'rect', 330, 80, 'Проверить область сбора', 'и признак включения', 'источников; получить известные', 6),
        ('src', 'dia', 300, 110, 'Остались', 'необработанные', 'источники?', 28),
        ('trav', 'pred', 330, 60, 'Выполнить обход', 'источника (рисунок 33)'),
        ('out', 'io', 300, 52, 'Вывести итог сбора', 40),
        ('finish', 'term', 150, 42, 'Конец'),
    ])
    c.N['scope']['t'] = ['Проверить область сбора', 'и признак включения', 'источников; получить известные', 'активные объявления']
    c.N['scope']['h'] = 96
    c.node('u1', 'rect', XL, c.y('scope'), 230, 96, 'Определить площадку', 'по адресу, проверить', 'признак включения', 'источника')
    c.node('u2', 'rect', XL, c.y('src'), 230, 60, 'Прочитать карточку,', 'нормализовать сведения')
    c.node('u3', 'pred', XL, c.y('trav'), 230, 60, 'Принять объявление', '(рисунок 34)')
    for a, b in [('start', 'in'), ('in', 'mode'), ('mode', 'scope'), ('scope', 'src'), ('src', 'trav'), ('out', 'finish')]:
        c.down(a, b)
    c.down('u1', 'u2'); c.down('u2', 'u3')
    c.line([(c.l('mode'), c.y('mode')), (XL, c.y('mode')), (XL, c.t('u1'))], True)
    c.label(c.l('mode') - 30, c.y('mode') - 7, 'да'); c.label(Xc + 8, c.b('mode') + 19, 'нет')
    yo = c.t('out') - 20
    c.line([(XL, c.b('u3')), (XL, yo), (Xc, yo), (Xc, c.t('out'))], True)
    XS = 272
    c.line([(c.l('src'), c.y('src')), (XS, c.y('src')), (XS, yo)])
    c.label(c.l('src') - 32, c.y('src') - 7, 'нет'); c.label(Xc + 8, c.b('src') + 19, 'да')
    Xr = 680; ysrc = c.t('src') - 16
    c.line([(Xc, c.b('trav')), (Xc, c.b('trav') + 18), (Xr, c.b('trav') + 18), (Xr, ysrc), (Xc, ysrc)], True)
    c.save('alg_collect', 720, int(end) + 10)


# ------------------------------------------------------------- рисунок 33: обход источника
def build_source():
    c = Chart(); Xc = 270
    end = column(c, Xc, 20, 30, [
        ('start', 'term', 150, 42, 'Начало'),
        ('in', 'io', 360, 60, 'Ввести источник, область сбора', 'и известные объявления'),
        ('page', 'rect', 340, 60, 'Открыть страницу выдачи,', 'раскрыть группы объявлений', 6),
        ('full', 'dia', 290, 96, 'Страница прочитана', 'полностью?'),
        ('card', 'dia', 290, 96, 'Остались карточки', 'на странице?', 26),
        ('read', 'rect', 340, 60, 'Прочитать карточку,', 'нормализовать сведения'),
        ('ok', 'dia', 320, 116, 'Объявление в области', 'сбора или снято', 'известное?'),
        ('pass', 'pred', 300, 60, 'Принять объявление', '(рисунок 34)'),
        ('next', 'dia', 290, 96, 'Есть следующая', 'страница?', 46),
        ('compl', 'dia', 300, 104, 'Обход полный', 'и лимит не задан?'),
        ('recheck', 'rect', 340, 60, 'Перепроверить известные', 'объявления, не найденные', 34),
        ('out', 'io', 330, 52, 'Вернуть итог обхода', 36),
        ('finish', 'term', 150, 42, 'Конец'),
    ])
    c.N['recheck']['t'] = ['Перепроверить известные', 'объявления, не найденные', 'в выдаче']; c.N['recheck']['h'] = 70
    c.node('flag', 'rect', 570, c.y('full'), 220, 60, 'Снять признак', 'полноты обхода')
    c.node('skip', 'rect', 570, c.y('pass'), 220, 60, 'Учесть пропуск', 'карточки')
    for a, b in [('start', 'in'), ('in', 'page'), ('page', 'full'), ('card', 'read'), ('read', 'ok'), ('ok', 'pass'),
                 ('next', 'compl'), ('compl', 'recheck'), ('out', 'finish')]:
        c.down(a, b)
    ycard = c.t('card') - 15
    c.line([(c.r('full'), c.y('full')), (c.l('flag'), c.y('full'))], True)
    c.line([(c.x('flag'), c.b('flag')), (c.x('flag'), ycard)])
    c.line([(Xc, c.b('full')), (Xc, c.t('card'))])
    c.label(c.r('full') + 6, c.y('full') - 7, 'нет'); c.label(Xc + 8, c.b('full') + 17, 'да')
    XLc = 30; ynext = c.t('next') - 24
    c.line([(c.l('card'), c.y('card')), (XLc, c.y('card')), (XLc, ynext), (Xc, ynext), (Xc, c.t('next'))], True)
    c.label(c.l('card') - 32, c.y('card') - 7, 'нет'); c.label(Xc + 8, c.b('card') + 17, 'да')
    c.line([(c.r('ok'), c.y('ok')), (c.x('skip'), c.y('ok')), (c.x('skip'), c.t('skip'))], True)
    c.label(c.r('ok') + 6, c.y('ok') - 7, 'нет'); c.label(Xc + 8, c.b('ok') + 17, 'да')
    Xr1 = 720; yl = c.b('pass') + 18
    c.line([(Xc, c.b('pass')), (Xc, yl), (Xr1, yl), (Xr1, ycard), (Xc, ycard)], True)
    c.line([(c.x('skip'), c.b('skip')), (c.x('skip'), yl)])
    Xr2 = 760; ypage = c.t('page') - 15
    c.line([(c.r('next'), c.y('next')), (Xr2, c.y('next')), (Xr2, ypage), (Xc, ypage)], True)
    c.label(c.r('next') + 6, c.y('next') - 7, 'да'); c.label(Xc + 8, c.b('next') + 17, 'нет')
    yo = c.t('out') - 18; Xr3 = 570
    c.line([(c.r('compl'), c.y('compl')), (Xr3, c.y('compl')), (Xr3, yo), (Xc, yo)], True)
    c.line([(Xc, c.b('recheck')), (Xc, c.t('out'))], True)
    c.label(c.r('compl') + 6, c.y('compl') - 7, 'нет'); c.label(Xc + 8, c.b('compl') + 17, 'да')
    c.save('alg_source', 790, int(end) + 10)


# ------------------------------------------------------------- рисунок 34: приём объявления
def build_accept():
    c = Chart(); Xc = 580; XR = 930; XL = 282; XF = 78
    end = column(c, Xc, 20, 26, [
        ('start', 'term', 150, 42, 'Начало'),
        ('in', 'io', 330, 52, 'Ввести сведения объявления'),
        ('d1', 'dia', 290, 96, 'Общие поля', 'корректны?'),
        ('d2', 'dia', 290, 96, 'Объявление', 'доступно?'),
        ('p1', 'rect', 340, 60, 'Найти объявление по площадке', 'и номеру на площадке'),
        ('d3', 'dia', 320, 116, 'Объявление новое', 'или наблюдение', 'новее сохранённого?'),
        ('d4', 'dia', 320, 104, 'Вид сделки совпадает', 'с сохранённым?'),
        ('d5', 'dia', 300, 96, 'Объявление снято', 'с публикации?'),
        ('d6', 'dia', 290, 96, 'Сведения', 'допустимы?', 20),
        ('ch', 'pred', 320, 60, 'Выбрать объект', '(рисунок 35)', 20),
        ('d7', 'dia', 290, 96, 'Объект', 'выбран?'),
        ('p5', 'rect', 340, 60, 'Сохранить объявление', 'как активное'),
        ('d9', 'dia', 330, 104, 'Цена известна', 'и отличается', 'от последней?'),
        ('p6', 'rect', 340, 52, 'Записать наблюдение цены'),
        ('out', 'io', 330, 52, 'Вернуть результат приёма', 46),
        ('finish', 'term', 150, 42, 'Конец'),
    ])
    res = [('d1', ['Результат «отказ»']), ('d2', ['Результат', '«недоступно»']),
           ('d3', ['Результат «повтор»']), ('d4', ['Результат', '«конфликт»']), ('d6', ['Результат «отказ»']),
           ('d7', ['Результат', '«конфликт»'])]
    for d, txt in res:
        rid = 'r' + d
        c.node(rid, 'rect', XR, c.y(d), 210, 56, *txt)
        c.node('c' + d, 'conn', XR + 135, c.y(d), 32, 32, '1')
        c.line([(c.r(d), c.y(d)), (c.l(rid), c.y(d))], True)
        c.line([(c.r(rid), c.y(d)), (c.l('c' + d), c.y(d))])
        c.label(c.r(d) + 6, c.y(d) - 7, 'нет')
        c.label(Xc + 8, c.b(d) + 17, 'да')
    c.N['rd3']['t'] = ['Результат «повтор', 'или устаревшее', 'наблюдение»']; c.N['rd3']['h'] = 70
    for a, b in [('start', 'in'), ('in', 'd1'), ('d1', 'd2'), ('d2', 'p1'), ('p1', 'd3'), ('d3', 'd4'),
                 ('d4', 'd5'), ('d5', 'd6'), ('d6', 'ch'), ('ch', 'd7'), ('d7', 'p5'), ('p5', 'd9'), ('d9', 'p6'),
                 ('out', 'finish')]:
        c.down(a, b)
    c.label(Xc + 8, c.b('d5') + 17, 'нет')
    c.node('k1', 'dia', XL, c.y('d6'), 220, 96, 'Объявление', 'известно?')
    c.node('k2', 'rect', XL, c.y('ch'), 204, 80, 'Отметить объявление', 'неактивным, обновить', 'время наблюдения')
    c.node('k3', 'rect', XF, c.y('ch'), 146, 56, 'Результат', '«не найдено»')
    c.node('ck2', 'conn', XL, c.b('k2') + 36, 32, 32, '1')
    c.node('ck3', 'conn', XF, c.b('k3') + 36, 32, 32, '1')
    c.line([(c.l('d5'), c.y('d5')), (XL, c.y('d5')), (XL, c.t('k1'))], True)
    c.label(c.l('d5') - 28, c.y('d5') - 7, 'да')
    c.line([(c.l('k1'), c.y('k1')), (XF, c.y('k1')), (XF, c.t('k3'))], True)
    c.label(c.l('k1') - 32, c.y('k1') - 7, 'нет')
    c.line([(XL, c.b('k1')), (XL, c.t('k2'))]); c.label(XL + 8, c.b('k1') + 17, 'да')
    c.line([(XL, c.b('k2')), (XL, c.t('ck2'))]); c.line([(XF, c.b('k3')), (XF, c.t('ck3'))])
    yp = c.b('p6') + 18
    c.line([(c.r('d9'), c.y('d9')), (XR - 100, c.y('d9')), (XR - 100, yp), (Xc, yp)], True)
    c.label(c.r('d9') + 6, c.y('d9') - 7, 'нет'); c.label(Xc + 8, c.b('d9') + 17, 'да')
    c.node('cin', 'conn', XR - 100, c.y('out') - 52, 32, 32, '1')
    yo = c.t('out') - 20
    c.line([(Xc, c.b('p6')), (Xc, c.t('out'))], True)
    c.line([(XR - 100, c.b('cin')), (XR - 100, yo), (Xc, yo)], True)
    c.save('alg_accept', 1090, int(end) + 10)


# ------------------------------------------------------------- рисунок 35: выбор объекта
def build_choose():
    c = Chart(); Xc = 400; XR = 740
    end = column(c, Xc, 20, 30, [
        ('start', 'term', 150, 42, 'Начало'),
        ('in', 'io', 330, 52, 'Ввести сведения объявления'),
        ('d7', 'dia', 290, 96, 'Объявление', 'известно?'),
        ('p2', 'rect', 340, 60, 'Отобрать объекты того же', 'региона и вида жилья'),
        ('p2b', 'rect', 340, 60, 'Проверить правила', 'сопоставления по виду жилья'),
        ('d8', 'dia', 290, 104, 'Подходит ровно', 'один объект?'),
        ('p3', 'rect', 300, 60, 'Выбрать этот объект,', 'уточнить его сведения'),
        ('out', 'io', 300, 52, 'Вернуть объект', 40),
        ('finish', 'term', 150, 42, 'Конец', 76),
    ])
    c.node('k4', 'dia', XR, c.y('p2b'), 260, 110, 'Сведения', 'согласуются', 'с объектом?')
    c.node('k5', 'rect', XR, c.y('p3'), 240, 60, 'Уточнить сведения', 'прежнего объекта')
    c.node('k6', 'io', XR, c.y('out'), 250, 52, 'Вернуть признак', 'конфликта')
    c.node('p4', 'rect', 130, c.y('p3'), 220, 60, 'Создать новый', 'объект')
    for a, b in [('start', 'in'), ('in', 'd7'), ('d7', 'p2'), ('p2', 'p2b'), ('p2b', 'd8'), ('d8', 'p3'), ('out', 'finish')]:
        c.down(a, b)
    c.line([(c.r('d7'), c.y('d7')), (XR, c.y('d7')), (XR, c.t('k4'))], True)
    c.label(c.r('d7') + 6, c.y('d7') - 7, 'да'); c.label(Xc + 8, c.b('d7') + 17, 'нет')
    c.line([(XR, c.b('k4')), (XR, c.t('k5'))]); c.label(XR + 8, c.b('k4') + 17, 'да')
    Xk = c.r('k4') + 40
    c.line([(c.r('k4'), c.y('k4')), (Xk, c.y('k4')), (Xk, c.y('k6')), (c.r('k6') - 7, c.y('k6'))], True)
    c.label(c.r('k4') + 4, c.y('k4') - 7, 'нет')
    c.line([(c.l('d8'), c.y('d8')), (130, c.y('d8')), (130, c.t('p4'))], True)
    c.label(c.l('d8') - 32, c.y('d8') - 7, 'нет'); c.label(Xc + 8, c.b('d8') + 17, 'да')
    ym = c.t('out') - 20
    c.line([(Xc, c.b('p3')), (Xc, c.t('out'))], True)
    c.line([(130, c.b('p4')), (130, ym), (Xc, ym)])
    c.line([(XR, c.b('k5')), (XR, ym), (Xc, ym)], True)
    yf = c.t('finish') - 20
    c.line([(XR, c.b('k6')), (XR, yf), (Xc, yf)], True)
    c.save('alg_choose', 930, int(end) + 10)


def _optional(c, d, blk, Xc, Xb, gap=20):
    """Ветвь «да» – блок под ромбом, ветвь «нет» – обход справа с возвратом в колонку."""
    ym = c.b(blk) + gap
    c.down(d, blk)
    c.line([(c.r(d), c.y(d)), (Xb, c.y(d)), (Xb, ym), (Xc, ym)], True)
    c.label(c.r(d) + 6, c.y(d) - 7, 'нет'); c.label(Xc + 8, c.b(d) + 17, 'да')


# ------------------------------------------------------------- рисунок 36: отбор объектов
def build_select():
    c = Chart(); Xc = 200; Xb = 430; XR = 520
    end = column(c, Xc, 20, 28, [
        ('start', 'term', 150, 42, 'Начало'),
        ('in', 'io', 340, 60, 'Ввести условия отбора', 'и номер страницы'),
        ('p1', 'rect', 340, 60, 'Отобрать активные объявления', 'заданного вида сделки'),
        ('p2', 'rect', 340, 96, 'Оставить объявления, которые', 'соответствуют заданным виду', 'жилья, местоположению', 'и характеристикам объекта'),
        ('d2', 'dia', 290, 96, 'Заданы границы', 'цены?'),
        ('p4', 'rect', 340, 80, 'Оставить объявления, последняя', 'цена которых находится', 'в заданных границах'),
        ('p5', 'rect', 340, 60, 'Отобрать объекты, у которых', 'есть отобранные объявления', 24),
        ('d3', 'dia', 300, 104, 'Выбрана', 'сортировка по цене?'),
        ('p6', 'rect', 340, 80, 'Определить для каждого объекта', 'наименьшую последнюю цену', 'отобранных объявлений'),
        ('p7', 'rect', 340, 60, 'Упорядочить объекты', 'в выбранном порядке', 24),
        ('p8', 'rect', 340, 60, 'Разбить список на страницы', 'по 20 объектов'),
        ('d4', 'dia', 290, 104, 'Запрошенная', 'страница есть?'),
        ('p9', 'rect', 340, 80, 'Загрузить отобранные', 'объявления объектов страницы', 'и их последние цены'),
        ('out', 'io', 330, 52, 'Вернуть страницу выдачи'),
        ('finish', 'term', 150, 42, 'Конец', 40),
    ])
    for a, b in [('start', 'in'), ('in', 'p1'), ('p1', 'p2'), ('p2', 'd2'), ('p4', 'p5'), ('p5', 'd3'),
                 ('p6', 'p7'), ('p7', 'p8'), ('p8', 'd4'), ('p9', 'out'), ('out', 'finish')]:
        c.down(a, b)
    _optional(c, 'd2', 'p4', Xc, Xb)
    _optional(c, 'd3', 'p6', Xc, Xb)
    c.down('d4', 'p9'); c.label(Xc + 8, c.b('d4') + 17, 'да')
    c.node('nf', 'io', XR, c.y('d4'), 250, 60, 'Вернуть признак', 'отсутствия страницы')
    c.line([(c.r('d4'), c.y('d4')), (c.l('nf') + 7, c.y('d4'))], True)
    c.label(c.r('d4') + 6, c.y('d4') - 7, 'нет')
    yf = c.t('finish') - 20
    c.line([(XR, c.b('nf')), (XR, yf), (Xc, yf)], True)
    c.save('alg_select', 670, int(end) + 10)


# ------------------------------------------------------------- рисунок 37: обзор цен
def build_market():
    c = Chart(); Xc = 230; XL = 30; XR = 530; XN = 665; XRR = 705
    end = column(c, Xc, 20, 28, [
        ('start', 'term', 150, 42, 'Начало'),
        ('in', 'io', 340, 60, 'Ввести вид сделки,', 'вид жилья и регион'),
        ('p1', 'rect', 340, 60, 'Отобрать активные объявления', 'по заданным условиям'),
        ('p2', 'rect', 340, 60, 'Создать пустые счётчики', 'и списки цен площадок'),
        ('L', 'dia', 290, 96, 'Остались', 'объявления?', 16),
        ('p3', 'rect', 340, 80, 'Взять последнюю цену объявления,', 'увеличить счётчик площадки,', 'учесть объект'),
        ('d1', 'dia', 290, 96, 'Цена', 'точная?'),
        ('p4', 'rect', 340, 60, 'Добавить цену в список', 'точных цен площадки'),
        ('q1', 'rect', 340, 60, 'Вычислить число', 'объявлений без цены', 60),
        ('e1', 'dia', 290, 96, 'Есть точные', 'цены?'),
        ('q2', 'rect', 340, 60, 'Вычислить медиану', 'всех точных цен'),
        ('e2', 'dia', 300, 104, 'Точных цен', 'не меньше двух?'),
        ('q3', 'rect', 340, 60, 'Вычислить первый', 'и третий квартили'),
        ('q4', 'rect', 340, 96, 'Для каждой площадки вычислить', 'медиану её точных цен;', 'упорядочить площадки', 'по числу объявлений', 24),
        ('out', 'io', 330, 52, 'Вернуть показатели обзора'),
        ('finish', 'term', 150, 42, 'Конец'),
    ])
    for a, b in [('start', 'in'), ('in', 'p1'), ('p1', 'p2'), ('p2', 'L'), ('p3', 'd1'),
                 ('q2', 'e2'), ('q3', 'q4'), ('q4', 'out'), ('out', 'finish')]:
        c.down(a, b)
    c.down('L', 'p3'); c.label(Xc + 8, c.b('L') + 17, 'да')
    c.down('d1', 'p4'); c.label(Xc + 8, c.b('d1') + 17, 'да')
    c.node('d2', 'dia', XR, c.y('d1'), 220, 96, 'Цена', '«от»?')
    c.node('p5', 'rect', XR, c.y('p4'), 200, 60, 'Увеличить число', 'цен «от»')
    c.line([(c.r('d1'), c.y('d1')), (c.l('d2'), c.y('d1'))], True)
    c.label(c.r('d1') + 6, c.y('d1') - 7, 'нет')
    c.down('d2', 'p5'); c.label(XR + 8, c.b('d2') + 17, 'да')
    ym = c.b('p4') + 20; yL = c.t('L') - 22
    c.line([(c.r('d2'), c.y('d2')), (XN, c.y('d2')), (XN, ym)])
    c.label(c.r('d2') + 6, c.y('d2') - 7, 'нет')
    c.line([(XR, c.b('p5')), (XR, ym)])
    c.line([(Xc, c.b('p4')), (Xc, ym), (XRR, ym), (XRR, yL), (Xc, yL)], True)
    yx = c.t('q1') - 20
    c.line([(c.l('L'), c.y('L')), (XL, c.y('L')), (XL, yx), (Xc, yx), (Xc, c.t('q1'))], True)
    c.label(c.l('L') - 32, c.y('L') - 7, 'нет')
    c.down('q1', 'e1')
    c.down('e1', 'q2'); c.label(Xc + 8, c.b('e1') + 17, 'да')
    c.label(c.r('e1') + 6, c.y('e1') - 7, 'нет')
    ym2 = c.b('q3') + 20
    c.line([(c.r('e1'), c.y('e1')), (XR - 20, c.y('e1')), (XR - 20, ym2), (Xc, ym2)], True)
    c.line([(c.r('e2'), c.y('e2')), (XR - 70, c.y('e2')), (XR - 70, ym2)])
    c.label(c.r('e2') + 6, c.y('e2') - 7, 'нет'); c.down('e2', 'q3'); c.label(Xc + 8, c.b('e2') + 17, 'да')
    c.save('alg_market', 730, int(end) + 10)


if __name__ == '__main__':
    build_collect(); build_source(); build_accept(); build_choose(); build_select(); build_market(); print('svg generated')
