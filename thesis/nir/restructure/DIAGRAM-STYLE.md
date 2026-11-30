# Правило оформления UML-диаграмм

Номера рисунков в таблицах ниже – рабочие, по ходу переработки; окончательная нумерация – в собранном отчёте (`build/make.sh`).

UML-диаграммы отчёта рисуются в StarUML – том же редакторе, в котором сделаны диаграммы примеров
ВКР `examples/theses/` №1 и №4. Вид должен совпадать с примерами: блоки с тенью, имена жирным
шрифтом без засечек, действия состояний `entry/…`, `do/…`, подписи переходов целиком в квадратных
скобках, кнопки в прямых кавычках ("Войти"), стереотипы «include»/«extend» на связях, у атрибутов и
операций классов знак видимости «+». Надпись UNREGISTERED на фоне допустима (лицензии нет,
владелец согласен).

## Как устроено

Каталог `thesis/nir/diagrams/staruml/`:

| Файл | Назначение |
|---|---|
| `nir-builder.js` | расширение StarUML: строит диаграммы по описанию и раскладывает их через Graphviz (`dot`) |
| `state_spec.py` → `states.json` → `states.mdj` | диаграммы состояний, рисунки 23–26 |
| `uml_spec.py` → `uml.json` → `uml.mdj` | варианты использования (рисунки 17–21, берутся из `../umlE1*.puml`) и диаграмма классов (рисунок 22) |
| `activity_spec.py` → `activity.json` → `activity.mdj` | диаграмма деятельности, рисунок 27 |
| `sequence_spec.py` → `sequence.json` → `sequence.mdj` | диаграмма последовательности, рисунки 28–30 |
| `wireframe_spec.py` → `wireframes.json` → `wireframes.mdj` | прототипы экранных форм (Wireframe), рисунки 9–16 |
| `erd_spec.py` → `erd.json` → `erd.mdj` | логическая модель данных (ER-диаграмма), рисунок 31 |

`.mdj` – обычные модели StarUML: их можно открыть в программе и поправить мышью.

## Сборка

```sh
# один раз: расширение
mkdir -p ~/Library/Application\ Support/StarUML/extensions/user/nir-builder
cp thesis/nir/diagrams/staruml/nir-builder.js ~/Library/Application\ Support/StarUML/extensions/user/nir-builder/main.js
echo '{"name":"nir-builder","version":"0.1.0","engines":{"staruml":">=6.0.0"}}' > ~/Library/Application\ Support/StarUML/extensions/user/nir-builder/package.json

# модель → картинки
SU=/Applications/StarUML.app/Contents/MacOS/StarUML
python3 thesis/nir/diagrams/staruml/state_spec.py /tmp/states.mdj /tmp/states.json
$SU exec <пустая модель .mdj> -c nir:build -a /tmp/states.json     # пишет /tmp/states.mdj
$SU image /tmp/states.mdj -f svg -s "@UMLDiagram" -o "/tmp/<%=element.name%>.svg"
rsvg-convert -z 3 -b white /tmp/<имя>.svg -o thesis/nir/diagrams/<имя>.png
```

Пустая модель – `Default.mdj` из `StarUML.app/Contents/Resources/app.asar` (`resources/templates`).
Имя диаграммы в описании = имя PNG, на который ссылается текст главы. Исключение – диаграмма
последовательности: её имя выводится в рамке «sd», поэтому это название варианта использования
(«Поиск жилья»), а имя PNG задано полем `file`. Выгруженный SVG режется на три части по высоте
(границы – перед сообщением 15 и перед операндом «[Объектов нет]») через `viewBox` и сохраняется как
`umlE7_sequence_search_1.png`, `_2.png`, `_3.png` (`Z=3 OUT=.. bash seqsplit.sh 1176 2202`).

## Содержание диаграмм

- Каждое действие существует в системе (маршрут, команда, поле формы, действие админки).
- Варианты использования: `include` – обязательный шаг, `extend` – необязательное или
  альтернативное действие (как в курсовом `use-case/use-case.puml`).
- Заголовка внутри рисунка нет: название – только в подписи «Рисунок N – …» под рисунком.
- Имена на рисунке совпадают с текстом раздела; на каждый рисунок есть ссылка в тексте.

## Рисунки

| Рисунок | PNG | Источник |
|---|---|---|
| 9–16 | `proto_search`, `proto_card`, `proto_map`, `proto_favorites`, `proto_compare`, `proto_market`, `proto_admin_login`, `proto_admin_index` | `wireframes.mdj` (выгрузка: `-s "@WFWireframeDiagram"`) |
| 17–21 | `umlE1_usecase`, `umlE1b_usecase_view`, `umlE1b_usecase_fav`, `umlE1c_usecase_operator`, `umlE1d_usecase_admin` | `uml.mdj` |
| 22 | `umlE4b_class_design` | `uml.mdj` |
| 23–26 | `umlE6_state_general`, `umlE6_state_visitor`, `umlE6_state_admin`, `umlE6_state_operator` | `states.mdj` |
| 27 | `umlE5_activity_search` | `activity.mdj` |
| 28–30 | `umlE7_sequence_search_1`, `_2`, `_3` | `sequence.mdj` |
| 31 | `umlE8_logical_model` | `erd.mdj` (выгрузка: `-s "@ERDDiagram"`) |

Схемы, которые не являются UML (рисунки 6–8: схемы КСА и структурная схема), остаются в SVG.

Снимки экранных форм главы 3 (рисунки 32–41) снимаются с запущенной системы скриптом
`scripts/screens-ch3.mjs` в `thesis/nir/diagrams/ch3/`; рисунок 33 – `screen_card.png` (снят ранее:
в текущих данных нет объекта с объявлениями нескольких площадок).

Выгрузки всех диаграмм в SVG (по одной на рисунок, исходник PNG) лежат в `staruml/svg/`;
обновляются командой `StarUML image <модель>.mdj -f svg -s "@Diagram" -o "svg/<%=element.name%>.svg"`
(диаграмма последовательности выгружается под именем «Поиск жилья» и переименовывается в
`umlE7_sequence_search.svg`).

## Схемы алгоритмов (раздел 2.5)

Схемы алгоритмов – не UML и строятся не в StarUML, а как в курсовом проекте
(`6sem/software-engineering/diagrams/algorithms/flowcharts.py`): скрипт → SVG/PNG, обозначения по
ГОСТ 19.701-90. Подпись: «Рисунок N – Схема алгоритма …» (не «блок-схема»).
