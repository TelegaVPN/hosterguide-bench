#!/usr/bin/env python3
"""Синхронизация публичных данных HosterGuide, bench.sh, SEO-витрины README.md и мини-зеркала docs/index.html."""

from __future__ import annotations

import datetime as dt
import html
import json
import pathlib
import re
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
SITE = "https://hosterguide.com"
MIRROR_URL = "https://telegavpn.github.io/hosterguide-bench/"
REPO_URL = "https://github.com/TelegaVPN/hosterguide-bench"
USER_AGENT = "HosterGuide-GitHub-Mirror/1.0"

I18N = {
    "ru": {
        "cat": {"vpn_vps": "VPN-VPS", "web_hosting": "Хостинг", "site_builder": "Конструктор"},
        "fup": {
            "none": "Без FUP",
            "soft_shape": "Шейп",
            "hard_cap": "Квота ТБ",
            "channel_cap": "Лимит канала",
            "fair_use": "Fair Use",
            "unknown": "Н/Д",
        },
        "pay": {
            "sbp": "СБП",
            "mir": "Мир",
            "visa_mc": "Карты РФ",
            "foreign_card": "Visa/MC",
            "card_intl": "Visa/MC",
            "crypto": "Crypto",
            "yoomoney": "ЮMoney",
            "sberpay": "SberPay",
            "invoice": "Безнал",
        },
        "ping_unit": "мс",
        "yes": "Да",
        "no": "Нет",
        "na": "Н/Д",
    },
    "en": {
        "cat": {"vpn_vps": "VPN-VPS", "web_hosting": "Web Hosting", "site_builder": "Site Builder"},
        "fup": {
            "none": "No FUP",
            "soft_shape": "Shaped",
            "hard_cap": "TB Cap",
            "channel_cap": "Port Cap",
            "fair_use": "Fair Use",
            "unknown": "N/A",
        },
        "pay": {
            "sbp": "SBP (RU)",
            "mir": "Mir Card",
            "visa_mc": "RU Cards",
            "foreign_card": "Visa/MC",
            "card_intl": "Visa/MC",
            "crypto": "Crypto",
            "yoomoney": "YooMoney",
            "sberpay": "SberPay",
            "invoice": "Invoice",
        },
        "ping_unit": "ms",
        "yes": "Yes",
        "no": "No",
        "na": "N/A",
    },
}
CATEGORY_LABELS = I18N["ru"]["cat"]
FUP_LABELS = I18N["ru"]["fup"]
PAYMENT_LABELS = I18N["ru"]["pay"]

FORBIDDEN_PATTERNS = [
    r"ghp_[A-Za-z0-9]{10,}",
    r"github_pat_[A-Za-z0-9_]{10,}",
    r"BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY",
]


def fetch_text(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=20) as resp:
        return resp.read().decode("utf-8")


def fetch_json(url: str):
    return json.loads(fetch_text(url))


def fetch_all_hosters() -> tuple[list[dict], int]:
    items: list[dict] = []
    page = 1
    total = 0
    while page <= 10:
        data = fetch_json(f"{SITE}/api/v1/hosters?per_page=100&page={page}")
        batch = data.get("items") or []
        total = int(data.get("total") or len(batch))
        items.extend(batch)
        if not batch or len(items) >= total:
            break
        page += 1
    items.sort(
        key=lambda h: (
            float(h.get("avg_rating") or 0),
            int(h.get("reviews_count") or 0),
        ),
        reverse=True,
    )
    return items, total


def validate_and_save_bench_script(script_text: str) -> None:
    normalized = script_text.replace("\r\n", "\n")
    if not normalized.startswith("#!/usr/bin/env bash"):
        raise ValueError("bench.sh has unexpected header")
    for pat in FORBIDDEN_PATTERNS:
        if re.search(pat, normalized, re.IGNORECASE):
            raise ValueError(f"bench.sh matched forbidden pattern: {pat}")
    (ROOT / "bench.sh").write_text(normalized, encoding="utf-8", newline="\n")


def fmt_price(v) -> str:
    return f"{int(v)} ₽" if v is not None else "—"


def fmt_ping(v, unit: str = "мс") -> str:
    return f"{int(v)} {unit}" if v is not None else "—"


def fmt_date(iso_str: str | None) -> str:
    return iso_str[:10] if iso_str else "—"


def fmt_locations(locs: list[str] | None, limit: int = 4) -> str:
    if not locs:
        return "—"
    shown = locs[:limit]
    tail = f" +{len(locs) - limit}" if len(locs) > limit else ""
    return ", ".join(shown) + tail


def fmt_payments(methods: list[str] | None, limit: int = 3, lang: str = "ru") -> str:
    if not methods:
        return "—"
    pmap = I18N[lang]["pay"]
    mapped = [pmap.get(m, m) for m in methods[:limit]]
    return ", ".join(mapped)


def build_vps_table(rows: list[dict], include_loc_pay: bool = False, lang: str = "ru") -> list[str]:
    t = I18N[lang]
    if lang == "en":
        if include_loc_pay:
            lines = [
                "| # | Provider | Rating | Reviews | From | RU Ping | FUP | Locations | Payments |",
                "| :---: | :--- | :---: | :---: | :---: | :---: | :--- | :--- | :--- |",
            ]
        else:
            lines = [
                "| # | Provider | Category | Rating | Reviews | From | RU Ping | VPN-ready | FUP |",
                "| :---: | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- |",
            ]
    else:
        if include_loc_pay:
            lines = [
                "| # | Провайдер | Рейтинг | Отзывы | Цена от | Пинг РФ | FUP | Локации | Оплата |",
                "| :---: | :--- | :---: | :---: | :---: | :---: | :--- | :--- | :--- |",
            ]
        else:
            lines = [
                "| # | Провайдер | Категория | Рейтинг | Отзывы | Цена от | Пинг РФ | VPN-ready | FUP |",
                "| :---: | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- |",
            ]

    for idx, h in enumerate(rows, start=1):
        slug = h.get("slug", "")
        name = h.get("name", slug)
        rating = float(h.get("avg_rating") or 0)
        reviews = int(h.get("reviews_count") or 0)
        price = fmt_price(h.get("min_price_rub"))
        ping = fmt_ping(h.get("rf_ping_ms"), t["ping_unit"])
        fup = t["fup"].get(h.get("fup_policy", "unknown"), t["na"])

        if include_loc_pay:
            locs = fmt_locations(h.get("locations"))
            pays = fmt_payments(h.get("payment_methods"), lang=lang)
            lines.append(
                f"| {idx} | [{name}]({SITE}/hoster/{slug}) | **{rating:.2f}** | {reviews} | {price} | {ping} | {fup} | {locs} | {pays} |"
            )
        else:
            cat = t["cat"].get(h.get("category", ""), h.get("category", "—"))
            vpn = t["yes"] if h.get("vpn_ready") else t["no"]
            lines.append(
                f"| {idx} | [{name}]({SITE}/hoster/{slug}) | {cat} | **{rating:.2f}** | {reviews} | {price} | {ping} | {vpn} | {fup} |"
            )
    return lines


def select_vps_slices(hosters: list[dict]) -> tuple[list[dict], list[dict], list[dict]]:
    vpn_hosters = [h for h in hosters if h.get("vpn_ready") and h.get("rf_accessible")]
    budget_vps = sorted(
        [
            h
            for h in hosters
            if h.get("category") in ("vpn_vps", "web_hosting")
            and h.get("min_price_rub") is not None
            and int(h["min_price_rub"]) <= 300
        ],
        key=lambda h: (int(h["min_price_rub"]), -float(h.get("avg_rating") or 0)),
    )
    no_fup_vps = [
        h
        for h in hosters
        if h.get("category") in ("vpn_vps", "web_hosting") and h.get("fup_policy") == "none"
    ]
    return vpn_hosters, budget_vps, no_fup_vps


def render_readme(
    hosters: list[dict],
    total_hosters: int,
    benchmarks: list[dict],
    updated_utc: str,
) -> str:
    total_reviews = sum(int(h.get("reviews_count") or 0) for h in hosters)
    vpn_hosters = [h for h in hosters if h.get("vpn_ready") and h.get("rf_accessible")]
    budget_vps = sorted(
        [
            h
            for h in hosters
            if h.get("category") in ("vpn_vps", "web_hosting")
            and h.get("min_price_rub") is not None
            and int(h["min_price_rub"]) <= 300
        ],
        key=lambda h: (int(h["min_price_rub"]), -float(h.get("avg_rating") or 0)),
    )
    no_fup_vps = [
        h
        for h in hosters
        if h.get("category") in ("vpn_vps", "web_hosting") and h.get("fup_policy") == "none"
    ]

    lines = [
        "# Аренда VPS и рейтинг хостингов 2026 — HosterGuide (тесты bench.sh, РФ, VPN)",
        "",
        "> **🇷🇺 Русский** | [🇬🇧 English](./README.en.md)",
        "",
        f"[![Сайт HosterGuide](https://img.shields.io/badge/HosterGuide-{total_hosters}_провайдеров-3B82F6)]({SITE}/) "
        f"[![Мини-зеркало](https://img.shields.io/badge/GitHub_Pages-Зеркало-10B981)]({MIRROR_URL}) "
        f"[![Отчёты bench.sh](https://img.shields.io/badge/Тесты_bench.sh-{len(benchmarks)}+-6366F1)]({SITE}/benchmarks) "
        f"[![Обновлено](https://img.shields.io/badge/UTC-{updated_utc.replace(' ', '_')}-334155)](#общий-рейтинг-провайдеров)",
        "",
        "Актуальный независимый рейтинг для тех, кто выбирает **аренду VPS/VDS в 2026 году** (Россия, Европа, США, Азия): реальные замеры NVMe/CPU и Steal через открытый скрипт [`bench.sh`](./bench.sh), проверка доступности подсетей из РФ (ТСПУ), FUP-условия по трафику, поддержка оплаты СБП/Мир/крипто и честные отзывы.",
        "",
        f"- **Основной сайт и скринер тарифов:** {SITE}/plans",
        f"- **Мини-зеркало (GitHub Pages):** {MIRROR_URL}",
        f"- **Провайдеров в базе:** `{total_hosters}` | **VPS для VPN из РФ:** `{len(vpn_hosters)}` | **Бюджетных до 300 ₽:** `{len(budget_vps)}` | **Без FUP:** `{len(no_fup_vps)}`",
        f"- **Отзывов пользователей:** `{total_reviews}` | **Обновлено (UTC):** `{updated_utc}`",
        "",
        "## Оглавление",
        "- [Топ VPS для VPN (VLESS / Reality / AmneziaWG) с доступом из РФ](#топ-vps-для-vpn-vless--reality--amneziawg-с-доступом-из-рф)",
        "- [Бюджетные VPS в аренду (до 300 ₽/мес)](#бюджетные-vps-в-аренду-до-300-мес)",
        "- [VPS без FUP и шейпа трафика](#vps-без-fup-и-шейпа-трафика)",
        "- [Общий рейтинг провайдеров](#общий-рейтинг-провайдеров)",
        "- [Последние публичные замеры bench.sh](#последние-публичные-замеры-benchsh)",
        "- [Инструкция по скрипту проверки VPS (bench.sh)](#инструкция-по-скрипту-проверки-vps-benchsh)",
        "- [Как выбрать VPS в аренду в 2026 году](#как-выбрать-vps-в-аренду-в-2026-году)",
        "- [FAQ: частые вопросы по аренде VPS](#faq-частые-вопросы-по-аренде-vps)",
        "",
        "---",
        "",
        "## Топ VPS для VPN (VLESS / Reality / AmneziaWG) с доступом из РФ",
        "",
        f"Провайдеры с подтверждённой доступностью из России и лояльной политикой ToS под личный VPN ([подробнее в разделе VPN-VPS →]({SITE}/vpn-vps)):",
        "",
        *build_vps_table(vpn_hosters[:15], include_loc_pay=True),
        "",
        "---",
        "",
        "## Бюджетные VPS в аренду (до 300 ₽/мес)",
        "",
        f"Недорогие виртуальные серверы для пет-проектов, ботов, прокси и тестовых стендов ([все тарифы и скидки →]({SITE}/deals)):",
        "",
        *build_vps_table(budget_vps[:15], include_loc_pay=True),
        "",
        "---",
        "",
        "## VPS без FUP и шейпа трафика",
        "",
        f"Провайдеры без скрытого урезания скорости канала (Fair Use Policy) при высокой нагрузке на сеть ([подробнее про FUP →]({SITE}/guides/vps-bez-fup-i-sheipa-trafika-2026)):",
        "",
        *build_vps_table(no_fup_vps[:15], include_loc_pay=True),
        "",
        "---",
        "",
        "## Общий рейтинг провайдеров",
        "",
        f"Полный список из {total_hosters} активных площадок (VPS/VDS, веб-хостинги, конструкторы — [фильтры и сравнения на сайте →]({SITE}/catalog)):",
        "",
        *build_vps_table(hosters, include_loc_pay=False),
        "",
        "---",
        "",
        "## Последние публичные замеры `bench.sh`",
        "",
        f"10 свежих проверок с живых серверов из [ленты бенчмарков →]({SITE}/benchmarks):",
        "",
        "| Отчёт | Провайдер | Локация | Балл | Пинг РФ | Диск | Дата |",
        "| :--- | :--- | :--- | :---: | :---: | :---: | :---: |",
    ]

    for b in benchmarks[:10]:
        sid = b.get("short_id", "")
        hname = b.get("hoster_name") or b.get("hoster_slug") or "—"
        loc = b.get("location") or "—"
        score = b.get("computed_score")
        score_str = f"**{float(score):.1f}**/100" if score is not None else "—"
        ping = fmt_ping(b.get("rf_ping_ms"))
        disk = f"{int(b['disk_read_mbs'])} MB/s" if b.get("disk_read_mbs") else "—"
        cdate = fmt_date(b.get("created_at"))
        lines.append(
            f"| [`{sid}`]({SITE}/bench/{sid}) | {hname} | {loc} | {score_str} | {ping} | {disk} | {cdate} |"
        )

    lines.extend(
        [
            "",
            "---",
            "",
            "## Инструкция по скрипту проверки VPS (`bench.sh`)",
            "",
            "Перед тем как переносить продакшн или настраивать VPN на новом сервере, прогоните быструю диагностику прямо на VPS:",
            "",
            "```bash",
            "bash <(curl -fsSL https://hosterguide.com/bench.sh)",
            "```",
            "",
            "Резервная команда через GitHub (если основной домен недоступен с узла):",
            "",
            "```bash",
            "bash <(curl -fsSL https://raw.githubusercontent.com/TelegaVPN/hosterguide-bench/main/bench.sh)",
            "```",
            "",
            "### Что проверяет `bench.sh`",
            "1. **Железо и виртуализация:** модель CPU, количество vCPU, RAM, тип виртуализации (`systemd-detect-virt`), ядро Linux, TCP congestion control (`bbr`/`cubic`) и `qdisc`.",
            "2. **Производительность и оверселл:** тест `CPU SHA256` (single-thread через `openssl`), замер `CPU Steal %` по `/proc/stat`, последовательная запись диска 256 МБ (`dd oflag=direct conv=fdatasync`), проверка IPv6 и 25-го порта SMTP.",
            "3. **IP, ASN и 12+ GeoIP-баз:** определение ASN и провайдера, сверка страны по 12 GeoIP-источникам (`ipinfo`, `ip-api`, `Cloudflare`, `RIPE`, `2ip` и др.), тип IP (`Hosting`/`ISP`/`Proxy`), проверка по DNSBL.",
            "4. **Связность с РФ и миром:** замеры пинга до российских и зарубежных узлов.",
            "5. **Гео-разблокировка AI и стримингов:** доступность OpenAI/ChatGPT, Claude, Gemini, YouTube, Netflix, Spotify и других сервисов.",
            "",
            "### Параметры командной строки",
            "",
            "| Флаг | Описание |",
            "| :--- | :--- |",
            "| `--hoster <slug>` | Указать slug или название провайдера вручную (по умолчанию определяется по ASN) |",
            "| `--plan <name>` | Название тарифа (например, `\"NVMe Start 1vCPU\"`) |",
            "| `--location <loc>` | Переопределить локацию вручную |",
            "| `--token <token>` | Привязать отчёт к аккаунту (токен из кабинета/бота HosterGuide) |",
            "| `--public` | Опубликовать отчёт в общей ленте без интерактивного вопроса |",
            "| `--private` | Скрытый отчёт, доступный только по прямой ссылке |",
            "| `--no-upload` | Только локальный вывод в терминале — **ничего не отправляет на сервер** |",
            "| `--json` | Вывести итоговый отчёт в формате JSON |",
            "| `-h`, `--help` | Показать справку |",
            "",
            "### Приватность и безопасность",
            "- Исходный код [`bench.sh`](./bench.sh) полностью открыт и синхронизируется с продакшн-версией автоматически.",
            "- На сервер передаётся только **маскированный IPv4** вида `12.34.*.*` и обезличенный SHA-256 отпечаток железа; полный IP в публичных отчётах не хранится.",
            "- Для полностью офлайн-проверки используйте `--no-upload`.",
            "",
            "---",
            "",
            "## Как выбрать VPS в аренду в 2026 году",
            "",
            "1. **Смотрите на `CPU Steal %` и скорость NVMe:** на перегруженных нодах `CPU Steal` превышает 3–5%, а скорость `dd` падает ниже 200 MB/s — проверяйте сразу после покупки через `bench.sh`.",
            "2. **Проверяйте условия FUP (Fair Use Policy):** дешёвый безлимитный порт «1 Гбит/с» часто режется до 10–100 Мбит/с после 1–5 ТБ трафика.",
            "3. **Учитывайте связность с РФ:** для пользователей из России важны прямые маршруты до Москвы/СПб без потерь и незаблокированные ТСПУ подсети.",
            "4. **Проверяйте чистоту IP под задачи:** если нужен доступ к ChatGPT, Gemini или зарубежным сервисам, смотрите в отчёте блок GeoIP и `remnawave/geocheck`.",
            "5. **Удобство оплаты и смена IP:** заранее уточняйте оплату через СБП/карты РФ/крипту и стоимость замены IP при попадании подсети под фильтрацию.",
            "",
            "---",
            "",
            "## FAQ: частые вопросы по аренде VPS",
            "",
            "### Какой VPS арендовать для личного VPN (VLESS / Reality / AmneziaWG) из РФ?",
            f"Выбирайте локации с низким пингом до РФ (Финляндия, Германия, Нидерланды, Латвия, Польша) и лояльным ToS — актуальный список с тестами собран на странице [VPS для VPN →]({SITE}/vpn-vps) и в [гайде по выбору VPS для VPN 2026 →]({SITE}/guides/kak-vybrat-vps-dlya-vpn-iz-rf-2026).",
            "",
            "### Какие самые дешёвые VPS с оплатой из России?",
            f"Актуальные тарифы до 300 ₽/мес с оплатой по СБП, картами Мир или криптовалютой можно отсортировать в [скринере тарифов →]({SITE}/plans) и разделе [акций и промокодов →]({SITE}/deals).",
            "",
            "### Что делать, если IP на арендованном VPS не открывается из РФ (заблокирован ТСПУ)?",
            f"Запросить смену IP у провайдера или сменить подсеть/локацию — пошаговый разбор есть в гайде [что делать при блокировке IP ТСПУ →]({SITE}/guides/kak-smenit-ip-na-vps-esli-zablokirovali-tspu).",
            "",
            "### Как сравнить двух хостинг-провайдеров между собой?",
            f"Откройте [матрицу сравнений A vs B →]({SITE}/compare), где сопоставлены цены, пинг, FUP, локации и отзывы.",
            "",
            "### Насколько безопасен запуск `bench.sh` на сервере?",
            "Скрипт не требует установки бинарников, использует стандартные системные утилиты и имеет открытый код в этом репозитории. С флагом `--no-upload` все замеры остаются только у вас в терминале.",
            "",
        ]
    )

    return "\n".join(lines)


def render_readme_en(
    hosters: list[dict],
    total_hosters: int,
    benchmarks: list[dict],
    updated_utc: str,
) -> str:
    total_reviews = sum(int(h.get("reviews_count") or 0) for h in hosters)
    vpn_hosters, budget_vps, no_fup_vps = select_vps_slices(hosters)

    lines = [
        "# Best VPS Hosting & Rental 2026 — HosterGuide (bench.sh, VPN-VPS, No-FUP, YABS)",
        "",
        "> [🇷🇺 Русский](./README.md) | **🇬🇧 English**",
        "",
        f"[![HosterGuide Site](https://img.shields.io/badge/HosterGuide-{total_hosters}_providers-3B82F6)]({SITE}/) "
        f"[![GitHub Pages Mirror](https://img.shields.io/badge/GitHub_Pages-Mirror-10B981)]({MIRROR_URL}) "
        f"[![bench.sh Reports](https://img.shields.io/badge/bench.sh_Tests-{len(benchmarks)}+-6366F1)]({SITE}/benchmarks) "
        f"[![Updated](https://img.shields.io/badge/UTC-{updated_utc.replace(' ', '_')}-334155)](#full-provider-rating)",
        "",
        "Live, independent benchmark & rating index for **VPS/VDS hosting rental in 2026** (Europe, US, Asia, and Russia): real NVMe/CPU & `CPU Steal %` tests via open-source [`bench.sh`](./bench.sh), network reachability & latency checks, Fair Use Policy (FUP) traffic audits, Crypto/card payments, and verified user reviews from **[HosterGuide](https://hosterguide.com/)**.",
        "",
        f"- **Main Website & Plan Screener:** {SITE}/plans",
        f"- **Static Mirror (GitHub Pages):** {MIRROR_URL}",
        f"- **Active Providers:** `{total_hosters}` | **VPN-Ready (RU reachable):** `{len(vpn_hosters)}` | **Budget (≤300 RUB / ~$3):** `{len(budget_vps)}` | **No-FUP:** `{len(no_fup_vps)}`",
        f"- **Total Reviews:** `{total_reviews}` | **Updated (UTC):** `{updated_utc}`",
        "",
        "## Table of Contents",
        "- [Top VPN-VPS Providers (VLESS / Reality / AmneziaWG) Accessible from Russia](#top-vpn-vps-providers-vless--reality--amneziawg-accessible-from-russia)",
        "- [Budget VPS Hosting (Under 300 RUB / ~$3 per month)](#budget-vps-hosting-under-300-rub--3-per-month)",
        "- [No-FUP & Unmetered VPS Providers](#no-fup--unmetered-vps-providers)",
        "- [Full Provider Rating](#full-provider-rating)",
        "- [Latest Public bench.sh Reports](#latest-public-benchsh-reports)",
        "- [VPS Benchmark Script (bench.sh) Guide](#vps-benchmark-script-benchsh-guide)",
        "- [How to Choose a VPS in 2026](#how-to-choose-a-vps-in-2026)",
        "- [FAQ: VPS Hosting & Rental](#faq-vps-hosting--rental)",
        "",
        "---",
        "",
        "## Top VPN-VPS Providers (VLESS / Reality / AmneziaWG) Accessible from Russia",
        "",
        f"Providers with verified connectivity from Russia and VPN-friendly ToS ([browse all VPN-VPS →]({SITE}/vpn-vps)):",
        "",
        *build_vps_table(vpn_hosters[:15], include_loc_pay=True, lang="en"),
        "",
        "---",
        "",
        "## Budget VPS Hosting (Under 300 RUB / ~$3 per month)",
        "",
        f"Affordable KVM VPS for bots, proxies, staging, and personal VPN ([all deals & promo codes →]({SITE}/deals)):",
        "",
        *build_vps_table(budget_vps[:15], include_loc_pay=True, lang="en"),
        "",
        "---",
        "",
        "## No-FUP & Unmetered VPS Providers",
        "",
        f"Providers without hidden Fair Use Policy bandwidth throttling ([read FUP guide →]({SITE}/guides/vps-bez-fup-i-sheipa-trafika-2026)):",
        "",
        *build_vps_table(no_fup_vps[:15], include_loc_pay=True, lang="en"),
        "",
        "---",
        "",
        "## Full Provider Rating",
        "",
        f"All {total_hosters} active providers in the HosterGuide index ([interactive filters & comparisons →]({SITE}/catalog)):",
        "",
        *build_vps_table(hosters, include_loc_pay=False, lang="en"),
        "",
        "---",
        "",
        "## Latest Public `bench.sh` Reports",
        "",
        f"10 recent live server benchmarks from [HosterGuide Benchmarks →]({SITE}/benchmarks):",
        "",
        "| Report | Provider | Location | Score | RU Ping | Disk I/O | Date |",
        "| :--- | :--- | :--- | :---: | :---: | :---: | :---: |",
    ]

    for b in benchmarks[:10]:
        sid = b.get("short_id", "")
        hname = b.get("hoster_name") or b.get("hoster_slug") or "—"
        loc = b.get("location") or "—"
        score = b.get("computed_score")
        score_str = f"**{float(score):.1f}**/100" if score is not None else "—"
        ping = fmt_ping(b.get("rf_ping_ms"), "ms")
        disk = f"{int(b['disk_read_mbs'])} MB/s" if b.get("disk_read_mbs") else "—"
        cdate = fmt_date(b.get("created_at"))
        lines.append(
            f"| [`{sid}`]({SITE}/bench/{sid}) | {hname} | {loc} | {score_str} | {ping} | {disk} | {cdate} |"
        )

    lines.extend(
        [
            "",
            "---",
            "",
            "## VPS Benchmark Script (`bench.sh`) Guide",
            "",
            "Run an instant hardware, network, GeoIP, and AI/streaming unlock check on any Linux VPS:",
            "",
            "```bash",
            "bash <(curl -fsSL https://hosterguide.com/bench.sh)",
            "```",
            "",
            "Fallback GitHub mirror command:",
            "",
            "```bash",
            "bash <(curl -fsSL https://raw.githubusercontent.com/TelegaVPN/hosterguide-bench/main/bench.sh)",
            "```",
            "",
            "### What `bench.sh` Tests",
            "1. **System & Virtualization:** CPU model, vCPU count, RAM, virtualization (`systemd-detect-virt`), Linux kernel, TCP congestion control (`bbr`/`cubic`), and `qdisc`.",
            "2. **Performance & Oversell Check:** Single-thread `CPU SHA256` via `openssl`, `CPU Steal %` via `/proc/stat`, 256 MB sequential disk write (`dd oflag=direct conv=fdatasync`), IPv6, and SMTP port 25.",
            "3. **IP Reputation, ASN & 12+ GeoIP Databases:** ASN detection, country consistency across 12 GeoIP providers (`ipinfo`, `ip-api`, `Cloudflare`, `RIPE`, `2ip`, etc.), IP type (`Hosting`/`ISP`/`Proxy`), and DNSBL check.",
            "4. **Latency & Routing:** Unicast ping tests to Russia and international nodes.",
            "5. **AI & Streaming Geo-Unlock:** Reachability tests for OpenAI/ChatGPT, Claude, Gemini, YouTube, Netflix, Spotify, and more.",
            "",
            "### CLI Flags",
            "",
            "| Flag | Description |",
            "| :--- | :--- |",
            "| `--hoster <slug>` | Override provider slug/name (auto-detected by ASN by default) |",
            "| `--plan <name>` | Plan name label (e.g. `\"NVMe Start 1vCPU\"`) |",
            "| `--location <loc>` | Override location label |",
            "| `--token <token>` | Link report to your HosterGuide account |",
            "| `--public` | Publish report to the public feed without prompting |",
            "| `--private` | Unlisted report accessible only via direct link |",
            "| `--no-upload` | Local terminal output only — **uploads nothing** |",
            "| `--json` | Print final report as JSON |",
            "| `-h`, `--help` | Show help |",
            "",
            "### Privacy & Security",
            "- Full source code of [`bench.sh`](./bench.sh) is open and synced automatically with production.",
            "- Only a **masked IPv4** (`12.34.*.*`) and a hashed hardware fingerprint are uploaded; full IPs are never stored or displayed in public reports.",
            "- Use `--no-upload` for strict offline testing.",
            "",
            "---",
            "",
            "## How to Choose a VPS in 2026",
            "",
            "1. **Verify `CPU Steal %` and real NVMe throughput:** Overloaded nodes exceed 3–5% CPU steal or drop below 200 MB/s disk speed.",
            "2. **Audit FUP (Fair Use Policy):** Many cheap \"1 Gbps unmetered\" plans throttle ports down to 10–100 Mbps after 1–5 TB.",
            "3. **Check route quality & DPI filtering:** When serving RU users or personal VPN tunnels, check latency and clean subnet status.",
            "4. **Check IP cleanliness for AI/LLM APIs:** Use the GeoIP & `remnawave/geocheck` output to verify ChatGPT/Claude/Gemini access.",
            "5. **Confirm payment & IP swap options:** Check Crypto, SBP, or card support and IP replacement policies before committing long-term.",
            "",
            "---",
            "",
            "## FAQ: VPS Hosting & Rental",
            "",
            "### Which VPS locations have the lowest latency to Russia & Europe?",
            f"Finland, Germany, the Netherlands, Latvia, and Poland typically deliver 25–55 ms to Moscow/SPb. See live measurements in [VPN-VPS Catalog →]({SITE}/vpn-vps).",
            "",
            "### How can I find budget KVM VPS with Crypto or Russian card payments?",
            f"Use the interactive [VPS Plan Screener →]({SITE}/plans) or browse [current promo codes →]({SITE}/deals).",
            "",
            "### How do I compare two hosting providers side by side?",
            f"Check the [A vs B Comparison Matrix →]({SITE}/compare) covering pricing, latency, FUP, and user reviews.",
            "",
            "### Is `bench.sh` safe to run on production or fresh VPS nodes?",
            "Yes — it relies only on standard Linux utilities (`curl`, `dd`, `openssl`, `awk`), installs no binaries, and is fully auditable here. Pass `--no-upload` to keep results local.",
            "",
        ]
    )

    return "\n".join(lines)


def render_mirror_html(
    hosters: list[dict],
    total_hosters: int,
    benchmarks: list[dict],
    updated_utc: str,
) -> str:
    total_reviews = sum(int(h.get("reviews_count") or 0) for h in hosters)
    vpn_ready_count = sum(1 for h in hosters if h.get("vpn_ready") and h.get("rf_accessible"))
    budget_count = sum(
        1
        for h in hosters
        if h.get("category") in ("vpn_vps", "web_hosting")
        and h.get("min_price_rub") is not None
        and int(h["min_price_rub"]) <= 300
    )

    compact_hosters = [
        {
            "slug": h.get("slug", ""),
            "name": h.get("name", ""),
            "category": h.get("category", ""),
            "avg_rating": round(float(h.get("avg_rating") or 0), 2),
            "reviews_count": int(h.get("reviews_count") or 0),
            "min_price_rub": h.get("min_price_rub"),
            "rf_ping_ms": h.get("rf_ping_ms"),
            "rf_accessible": bool(h.get("rf_accessible")),
            "vpn_ready": bool(h.get("vpn_ready")),
            "fup_policy": h.get("fup_policy", "unknown"),
            "locations": h.get("locations") or [],
            "payment_methods": h.get("payment_methods") or [],
        }
        for h in hosters
    ]
    compact_benches = [
        {
            "short_id": b.get("short_id", ""),
            "hoster_name": b.get("hoster_name") or b.get("hoster_slug") or "—",
            "location": b.get("location") or "—",
            "computed_score": b.get("computed_score"),
            "rf_ping_ms": b.get("rf_ping_ms"),
            "disk_read_mbs": b.get("disk_read_mbs"),
            "created_at": fmt_date(b.get("created_at")),
        }
        for b in benchmarks[:20]
    ]

    hosters_json = json.dumps(compact_hosters, ensure_ascii=False).replace("</", "<\\/")
    benches_json = json.dumps(compact_benches, ensure_ascii=False).replace("</", "<\\/")

    return f"""<!doctype html>
<html lang="ru">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Аренда VPS и рейтинг хостингов 2026 — HosterGuide (зеркало и bench.sh)</title>
  <meta name="description" content="Независимый рейтинг аренды VPS и хостингов 2026: цены от 100 ₽, VPN-VPS с доступом из РФ, без FUP, оплата СБП и криптой, живые тесты bench.sh." />
  <link rel="canonical" href="{SITE}/" />
  <meta property="og:type" content="website" />
  <meta property="og:site_name" content="HosterGuide" />
  <meta property="og:title" content="Аренда VPS и рейтинг хостингов 2026 — HosterGuide" />
  <meta property="og:description" content="Сравнение VPS по ценам, пингу из РФ, FUP-политикам и реальным тестам bench.sh." />
  <meta property="og:url" content="{MIRROR_URL}" />
  <meta property="og:image" content="{SITE}/og-cover.png" />
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:image" content="{SITE}/og-cover.png" />
  <style>
    :root {{
      --bg: #0b0f19;
      --surface: #111827;
      --surface-2: #161f33;
      --border: #1f2937;
      --text: #f8fafc;
      --muted: #94a3b8;
      --accent: #3b82f6;
      --ok: #10b981;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      background: var(--bg);
      color: var(--text);
      line-height: 1.5;
    }}
    a {{ color: #60a5fa; text-decoration: none; }}
    a:hover {{ text-decoration: underline; }}
    .wrap {{ max-width: 1140px; margin: 0 auto; padding: 24px 16px 56px; }}
    .topbar {{
      display: flex; flex-wrap: wrap; gap: 12px; align-items: center; justify-content: space-between;
      border-bottom: 1px solid var(--border); padding-bottom: 16px; margin-bottom: 24px;
    }}
    .brand {{ font-size: 20px; font-weight: 700; color: var(--text); }}
    .badge {{
      display: inline-block; font-size: 12px; padding: 3px 10px; border-radius: 999px;
      background: #1e293b; color: #93c5fd; border: 1px solid #2563eb66;
    }}
    .btn {{
      display: inline-flex; align-items: center; gap: 6px; padding: 8px 14px; border-radius: 8px;
      background: var(--accent); color: #fff; font-weight: 600; font-size: 13px; border: 0; cursor: pointer;
    }}
    .btn-ghost {{
      background: var(--surface); border: 1px solid var(--border); color: var(--text);
    }}
    .pills {{ display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 12px; }}
    .pill {{
      padding: 6px 12px; border-radius: 999px; border: 1px solid var(--border);
      background: var(--surface); color: var(--muted); font-size: 13px; cursor: pointer;
    }}
    .pill.active {{ background: #1d4ed8; border-color: #3b82f6; color: #fff; font-weight: 600; }}
    .grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 12px; margin-bottom: 24px; }}
    .card {{
      background: var(--surface); border: 1px solid var(--border); border-radius: 12px; padding: 16px;
    }}
    .kpi-label {{ font-size: 12px; color: var(--muted); }}
    .kpi-val {{ font-size: 26px; font-weight: 700; margin-top: 4px; font-variant-numeric: tabular-nums; }}
    .cmd-box {{
      display: flex; flex-wrap: wrap; gap: 10px; align-items: center; justify-content: space-between;
      background: #070a12; border: 1px solid var(--border); border-radius: 10px; padding: 12px 14px; margin-top: 10px;
      font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 13px; color: #e2e8f0;
    }}
    .controls {{ display: flex; flex-wrap: wrap; gap: 10px; align-items: center; margin: 12px 0; }}
    input {{
      flex: 1 1 260px; background: var(--surface); border: 1px solid var(--border); color: var(--text);
      padding: 9px 12px; border-radius: 8px; font-size: 14px;
    }}
    .table-wrap {{ overflow-x: auto; background: var(--surface); border: 1px solid var(--border); border-radius: 12px; }}
    table {{ width: 100%; border-collapse: collapse; font-size: 14px; }}
    th, td {{ padding: 10px 12px; text-align: left; border-bottom: 1px solid var(--border); white-space: nowrap; }}
    th {{ color: var(--muted); font-weight: 600; font-size: 12px; background: var(--surface-2); }}
    tr:last-child td {{ border-bottom: 0; }}
    .ok {{ color: var(--ok); }}
    .muted {{ color: var(--muted); }}
    h1 {{ font-size: 24px; margin: 0 0 8px; }}
    h2 {{ margin: 28px 0 12px; font-size: 18px; }}
    .faq {{ display: grid; gap: 10px; }}
    .faq-item {{ background: var(--surface); border: 1px solid var(--border); border-radius: 10px; padding: 14px 16px; }}
    .faq-item h3 {{ margin: 0 0 6px; font-size: 15px; color: var(--text); }}
    .faq-item p {{ margin: 0; font-size: 14px; color: var(--muted); }}
    footer {{ margin-top: 32px; padding-top: 16px; border-top: 1px solid var(--border); font-size: 13px; color: var(--muted); }}
  </style>
</head>
<body>
  <div class="wrap">
    <div class="topbar">
      <div>
        <div class="brand">HosterGuide <span class="badge">Аренда VPS 2026 • GitHub Mirror</span></div>
        <div class="muted" style="font-size:13px;margin-top:4px;">Независимый рейтинг VPS и хостингов • Обновлено {html.escape(updated_utc)}</div>
      </div>
      <div style="display:flex;gap:8px;flex-wrap:wrap;">
        <a class="btn" href="{SITE}/catalog">Полный каталог →</a>
        <a class="btn btn-ghost" href="{SITE}/plans">Скринер тарифов</a>
        <a class="btn btn-ghost" href="{REPO_URL}">GitHub &amp; README</a>
      </div>
    </div>

    <h1>Аренда VPS и рейтинг хостингов 2026 по живым тестам</h1>
    <p class="muted" style="margin:0 0 20px;">Сравнение виртуальных серверов (РФ, Европа, США) по реальной скорости NVMe, CPU Steal, пингу до России, FUP-политике и способам оплаты.</p>

    <div class="grid">
      <div class="card"><div class="kpi-label">Провайдеров в каталоге</div><div class="kpi-val">{total_hosters}</div></div>
      <div class="card"><div class="kpi-label">VPS для VPN из РФ</div><div class="kpi-val">{vpn_ready_count}</div></div>
      <div class="card"><div class="kpi-label">Бюджетных VPS до 300 ₽</div><div class="kpi-val">{budget_count}</div></div>
      <div class="card"><div class="kpi-label">Отзывов / тестов</div><div class="kpi-val">{total_reviews} / {len(benchmarks)}</div></div>
    </div>

    <div class="card">
      <div style="font-weight:600;font-size:15px;">Проверить купленный VPS за 30 секунд (скрипт bench.sh)</div>
      <div class="muted" style="font-size:13px;margin-top:2px;">Замерит CPU/NVMe, CPU Steal, пинги до РФ, 12+ GeoIP-баз и AI-разблокировку. Для локального теста добавьте <code>--no-upload</code>.</div>
      <div class="cmd-box">
        <code id="bench-cmd">bash &lt;(curl -fsSL https://hosterguide.com/bench.sh)</code>
        <button class="btn" type="button" id="copy-btn">Копировать</button>
      </div>
    </div>

    <h2>Рейтинг VPS и хостингов</h2>
    <div class="pills" id="filter-pills">
      <button type="button" class="pill active" data-mode="all">Все ({total_hosters})</button>
      <button type="button" class="pill" data-mode="vpn">VPS для VPN ({vpn_ready_count})</button>
      <button type="button" class="pill" data-mode="budget">До 300 ₽/мес ({budget_count})</button>
      <button type="button" class="pill" data-mode="nofup">Без FUP</button>
      <button type="button" class="pill" data-mode="web_hosting">Хостинги</button>
      <button type="button" class="pill" data-mode="site_builder">Конструкторы</button>
    </div>
    <div class="controls">
      <input id="q" type="search" placeholder="Поиск по провайдеру или стране (Aeza, Timeweb, DE, FI, NL...)" />
    </div>
    <div class="table-wrap">
      <table>
        <thead>
          <tr>
            <th>#</th><th>Провайдер</th><th>Категория</th><th>Рейтинг</th><th>Отзывы</th><th>Цена от</th><th>Пинг РФ</th><th>VPN</th><th>FUP</th><th>Локации</th>
          </tr>
        </thead>
        <tbody id="hosters-body"></tbody>
      </table>
    </div>

    <h2>Последние тесты bench.sh</h2>
    <div class="table-wrap">
      <table>
        <thead>
          <tr>
            <th>Отчёт</th><th>Провайдер</th><th>Локация</th><th>Балл</th><th>Пинг РФ</th><th>Диск</th><th>Дата</th>
          </tr>
        </thead>
        <tbody id="bench-body"></tbody>
      </table>
    </div>

    <h2>FAQ по аренде VPS</h2>
    <div class="faq">
      <div class="faq-item">
        <h3>Какой VPS выбрать для VPN (VLESS Reality / AmneziaWG) из РФ?</h3>
        <p>Смотрите вкладку «VPS для VPN» выше или подробный подбор на <a href="{SITE}/vpn-vps">hosterguide.com/vpn-vps</a> — там учтены пинг до РФ, ToS и поддержка оплаты СБП/крипто.</p>
      </div>
      <div class="faq-item">
        <h3>Как понять, что на сервере нет оверселла и урезания скорости (FUP)?</h3>
        <p>Фильтруйте по кнопке «Без FUP» и проверяйте реальный сервер командой <code>bench.sh</code>: она покажет <code>CPU Steal %</code> и реальную скорость записи диска.</p>
      </div>
      <div class="faq-item">
        <h3>Где посмотреть конкретные тарифы и промокоды?</h3>
        <p>Все тарифные планы собраны в <a href="{SITE}/plans">скринере тарифов</a>, а скидки и промокоды — в разделе <a href="{SITE}/deals">акций HosterGuide</a>.</p>
      </div>
    </div>

    <footer>
      Статическое зеркало <a href="{SITE}/">hosterguide.com</a>. Данные обновляются ежедневно через GitHub Actions.
    </footer>
  </div>

  <script>
    const HOSTERS = {hosters_json};
    const BENCHES = {benches_json};
    const CAT = {{ vpn_vps: 'VPN-VPS', web_hosting: 'Хостинг', site_builder: 'Конструктор' }};
    const FUP = {{ none: 'Без FUP', soft_shape: 'Шейп', hard_cap: 'Квота ТБ', channel_cap: 'Лимит канала', fair_use: 'Fair Use', unknown: 'Н/Д' }};
    let activeMode = 'all';

    function esc(s) {{
      const d = document.createElement('div');
      d.textContent = String(s ?? '');
      return d.innerHTML;
    }}

    function renderHosters() {{
      const q = document.getElementById('q').value.trim().toLowerCase();
      let rows = HOSTERS.filter((h) => {{
        if (activeMode === 'vpn' && !(h.vpn_ready && h.rf_accessible)) return false;
        if (activeMode === 'budget' && !((h.category === 'vpn_vps' || h.category === 'web_hosting') && h.min_price_rub != null && h.min_price_rub <= 300)) return false;
        if (activeMode === 'nofup' && !((h.category === 'vpn_vps' || h.category === 'web_hosting') && h.fup_policy === 'none')) return false;
        if (activeMode === 'web_hosting' && h.category !== 'web_hosting') return false;
        if (activeMode === 'site_builder' && h.category !== 'site_builder') return false;
        if (q) {{
          const hay = (h.name + ' ' + h.slug + ' ' + (h.locations || []).join(' ')).toLowerCase();
          if (!hay.includes(q)) return false;
        }}
        return true;
      }});
      if (activeMode === 'budget') {{
        rows = [...rows].sort((a, b) => (a.min_price_rub - b.min_price_rub) || (b.avg_rating - a.avg_rating));
      }}
      document.getElementById('hosters-body').innerHTML = rows.map((h, i) => `
        <tr>
          <td class="muted">${{i + 1}}</td>
          <td><a href="{SITE}/hoster/${{encodeURIComponent(h.slug)}}"><strong>${{esc(h.name)}}</strong></a></td>
          <td>${{esc(CAT[h.category] || h.category)}}</td>
          <td><strong>${{h.avg_rating.toFixed(2)}}</strong></td>
          <td>${{h.reviews_count}}</td>
          <td>${{h.min_price_rub != null ? h.min_price_rub + ' ₽' : '—'}}</td>
          <td>${{h.rf_ping_ms != null ? h.rf_ping_ms + ' мс' : '—'}}</td>
          <td class="${{h.vpn_ready ? 'ok' : 'muted'}}">${{h.vpn_ready ? 'Да' : 'Нет'}}</td>
          <td>${{esc(FUP[h.fup_policy] || 'Н/Д')}}</td>
          <td class="muted">${{esc((h.locations || []).slice(0, 4).join(', '))}}</td>
        </tr>`).join('');
    }}

    function renderBenches() {{
      document.getElementById('bench-body').innerHTML = BENCHES.map((b) => `
        <tr>
          <td><a href="{SITE}/bench/${{encodeURIComponent(b.short_id)}}"><code>${{esc(b.short_id)}}</code></a></td>
          <td>${{esc(b.hoster_name)}}</td>
          <td>${{esc(b.location)}}</td>
          <td><strong>${{b.computed_score != null ? Number(b.computed_score).toFixed(1) + '/100' : '—'}}</strong></td>
          <td>${{b.rf_ping_ms != null ? b.rf_ping_ms + ' мс' : '—'}}</td>
          <td>${{b.disk_read_mbs ? b.disk_read_mbs + ' MB/s' : '—'}}</td>
          <td class="muted">${{esc(b.created_at)}}</td>
        </tr>`).join('');
    }}

    document.getElementById('q').addEventListener('input', renderHosters);
    document.querySelectorAll('#filter-pills .pill').forEach((btn) => {{
      btn.addEventListener('click', () => {{
        document.querySelectorAll('#filter-pills .pill').forEach((p) => p.classList.remove('active'));
        btn.classList.add('active');
        activeMode = btn.dataset.mode || 'all';
        renderHosters();
      }});
    }});
    document.getElementById('copy-btn').addEventListener('click', async () => {{
      const btn = document.getElementById('copy-btn');
      try {{
        await navigator.clipboard.writeText('bash <(curl -fsSL https://hosterguide.com/bench.sh)');
        btn.textContent = 'Скопировано';
        setTimeout(() => (btn.textContent = 'Копировать'), 1800);
      }} catch {{}}
    }});

    renderHosters();
    renderBenches();
  </script>
</body>
</html>
"""


def main() -> None:
    DOCS.mkdir(parents=True, exist_ok=True)
    (DOCS / ".nojekyll").write_text("", encoding="utf-8", newline="\n")
    updated_utc = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    _summary = fetch_json(f"{SITE}/summary.json")
    hosters, total_hosters = fetch_all_hosters()
    benchmarks = fetch_json(f"{SITE}/api/v1/benchmarks?limit=50")
    if not isinstance(benchmarks, list):
        benchmarks = benchmarks.get("items") or []

    bench_script = fetch_text(f"{SITE}/bench.sh")
    validate_and_save_bench_script(bench_script)

    snapshot = {
        "updated_utc": updated_utc,
        "source": SITE,
        "total_hosters": total_hosters,
        "benchmarks_sample_count": len(benchmarks),
        "hosters": hosters,
        "benchmarks": benchmarks,
    }
    (DOCS / "data.json").write_text(
        json.dumps(snapshot, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )

    readme = render_readme(hosters, total_hosters, benchmarks, updated_utc)
    (ROOT / "README.md").write_text(readme, encoding="utf-8", newline="\n")

    readme_en = render_readme_en(hosters, total_hosters, benchmarks, updated_utc)
    (ROOT / "README.en.md").write_text(readme_en, encoding="utf-8", newline="\n")

    mirror_html = render_mirror_html(hosters, total_hosters, benchmarks, updated_utc)
    (DOCS / "index.html").write_text(mirror_html, encoding="utf-8", newline="\n")

    print(
        f"Sync OK: hosters={total_hosters}, benchmarks={len(benchmarks)}, bench.sh={len(bench_script)} bytes"
    )


if __name__ == "__main__":
    main()
