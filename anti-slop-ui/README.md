# anti-slop-ui

Единый агентский навык для создания, редизайна, полировки и аудита интерфейсов без типовых ИИ-шаблонов.

Собран как цельный синтез лучших идей из четырёх открытых репозиториев без их служебного балласта и противоречий:

- [`pbakaus/impeccable`](https://github.com/pbakaus/impeccable) — режимы поверхностей (`Read`, `Operate`, `Persuade`, `Experience`), граница между полировкой и редизайном, craft-floor (включая браузерные поверхности), оценка аудита `0–20` и приоритизация `P0–P3`.
- [`LeoStehlik/no-slop-ui`](https://github.com/LeoStehlik/no-slop-ui) — приоритет существующей дизайн-системы, дисциплина операционных дашбордов и таблиц, честное сравнение состояний, вердикт `PASS / REVISE / ESCALATE`.
- [`miqdadbadjuber/anti-slop`](https://github.com/miqdadbadjuber/anti-slop) — трёхступенчатый фильтр (`Hard Gate` / `Purpose Gate` / `Liveliness Dials`), анти-слоп копирайтинг, гигиена комментариев, проверка контраста и Delivery Gate с доказательствами.
- [`mocasus/unprompted`](https://github.com/mocasus/unprompted) — шаблон `DESIGN.md`, 7 WCAG-проверенных архетипов, тонированные нейтрали OKLCH, оптическая шкала `clamp()`, концентрические радиусы и 5-вопросный предрелизный чек.

## Состав навыка

```text
anti-slop-ui/
├── SKILL.md                             # Главные правила, режимы, шкалы и роутинг
├── agents/openai.yaml                   # Метаданные для Codex / агентских сред
├── references/
│   ├── banned-patterns.md               # Каталог ИИ-слопа (Tell -> Why -> Fix)
│   ├── direction-and-tokens.md          # DESIGN.md, 7 архетипов, OKLCH, шрифты, радиусы
│   ├── human-responsive-perf.md         # WCAG AA, клавиатура, адаптивность, LCP/CLS
│   ├── copy-and-comments.md             # UX-копирайтинг (RU/EN) и гигиена комментариев
│   └── audit-and-gate.md                # Аудит 0-20, Distill/Polish и Delivery Gate
└── scripts/
    └── contrast_check.py                # Калькулятор контраста WCAG 2.x (Python stdlib)
```

## Установка симлинком

```bash
ln -s ~/dev/skills/anti-slop-ui ~/.agents/skills/anti-slop-ui
ln -s ../../../.agents/skills/anti-slop-ui ~/.gemini/config/skills/anti-slop-ui
```

## Проверка контраста

```bash
python3 scripts/contrast_check.py --selftest
python3 scripts/contrast_check.py "#2F2F2F" "#FFFFFF"
python3 scripts/contrast_check.py --pairs "#2F2F2F:#FFFFFF" "#FFFFFF:#81BB3C"
```
