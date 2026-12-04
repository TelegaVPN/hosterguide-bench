#!/usr/bin/env python3
"""Синхронизация публичных данных HosterGuide, bench.sh, README.md и мини-зеркала docs/index.html."""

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

CATEGORY_LABELS = {
    "vpn_vps": "VPN-VPS",
    "web_hosting": "Хостинг",
    "site_builder": "Конструктор",
}

FUP_LABELS = {
    "none": "Без FUP",
    "soft_shape": "Шейп",
    "hard_cap": "Квота ТБ",
    "channel_cap": "Лимит канала",
    "fair_use": "Fair Use",
    "unknown": "Н/Д",
}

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
    if v is None:
        return "—"
    return f"{int(v)} ₽"


def fmt_ping(v) -> str:
    if v is None:
        return "—"
    return f"{int(v)} мс"


def fmt_date(iso_str: str | None) -> str:
    if not iso_str:
        return "—"
    return iso_str[:10]


def render_readme(
    summary: dict,
    hosters: list[dict],
    total_hosters: int,
    benchmarks: list[dict],
    updated_utc: str,
) -> str:
    total_reviews = sum(int(h.get("reviews_count") or 0) for h in hosters)
    vpn_ready_count = sum(1 for h in hosters if h.get("vpn_ready"))
    rf_ok_count = sum(1 for h in hosters if h.get("rf_accessible"))

    lines = [
        "# HosterGuide Bench & Live Rating",
        "",
        f"[![Сайт HosterGuide](https://img.shields.io/badge/HosterGuide-{total_hosters}_провайдеров-3B82F6)]({SITE}/) "
        f"[![Мини-зеркало](https://img.shields.io/badge/GitHub_Pages-Зеркало-10B981)]({MIRROR_URL}) "
        f"[![Отчёты bench.sh](https://img.shields.io/badge/Тесты_bench.sh-{len(benchmarks)}+-6366F1)]({SITE}/benchmarks) "
        f"[![Обновлено](https://img.shields.io/badge/UTC-{updated_utc.replace(' ', '_')}-334155)](#ежедневный-рейтинг-провайдеров)",
        "",
        "Открытый скрипт диагностики VPS (`bench.sh`) и ежедневно обновляемый рейтинг хостингов, VPS для VPN и конструкторов с реальными замерами YABS/NVMe, проверкой связности из РФ и FUP-ограничений от **[HosterGuide](https://hosterguide.com/)**.",
        "",
        f"- **Основной сайт:** {SITE}/",
        f"- **Мини-зеркало (GitHub Pages):** {MIRROR_URL}",
        f"- **Активных провайдеров:** `{total_hosters}` (доступны из РФ: `{rf_ok_count}`, VPN-ready: `{vpn_ready_count}`)",
        f"- **Суммарно отзывов в базе:** `{total_reviews}`",
        f"- **Последних публичных отчётов `bench.sh` в ленте:** `{len(benchmarks)}`",
        f"- **Обновлено (UTC):** `{updated_utc}`",
        "",
        "---",
        "",
        "## Быстрый запуск `bench.sh`",
        "",
        "Основная команда (актуальная версия с основного домена):",
        "",
        "```bash",
        "bash <(curl -fsSL https://hosterguide.com/bench.sh)",
        "```",
        "",
        "Резервная команда через GitHub (если основной домен временно недоступен):",
        "",
        "```bash",
        "bash <(curl -fsSL https://raw.githubusercontent.com/TelegaVPN/hosterguide-bench/main/bench.sh)",
        "```",
        "",
        "### Что проверяет скрипт",
        "1. **Железо и виртуализация:** модель CPU, количество vCPU, RAM, тип виртуализации (`systemd-detect-virt`), ядро, TCP congestion control (`bbr`/`cubic`) и `qdisc`.",
        "2. **Производительность:** тест `CPU SHA256` (single-thread через `openssl`), замер `CPU Steal %` по `/proc/stat`, последовательная запись диска 256 МБ (`dd oflag=direct conv=fdatasync`), проверка IPv6 и 25-го порта SMTP.",
        "3. **IP, ASN и 12+ GeoIP-баз:** определение ASN и провайдера, проверка консистентности страны по 12 GeoIP-источникам (`ipinfo`, `ip-api`, `Cloudflare`, `RIPE`, `2ip` и др.), тип IP (`Hosting`/`ISP`/`Proxy`), проверка DNSBL.",
        "4. **Связность из РФ и мира:** замеры пинга до российских и зарубежных узлов.",
        "5. **Гео-разблокировка AI и стримингов:** проверка доступности ChatGPT/OpenAI, Claude, Gemini, YouTube, Netflix, Spotify и других сервисов.",
        "",
        "### Параметры командной строки",
        "",
        "| Флаг | Описание |",
        "| :--- | :--- |",
        "| `--hoster <slug>` | Указать slug или название провайдера вручную (по умолчанию определяется по ASN) |",
        "| `--plan <name>` | Название тарифа (например, `\"Promo 1vCPU\"`) |",
        "| `--location <loc>` | Переопределить локацию вручную |",
        "| `--token <token>` | Привязать отчёт к аккаунту (токен из кабинета/бота HosterGuide) |",
        "| `--public` | Сразу опубликовать отчёт в общей ленте без интерактивного вопроса |",
        "| `--private` | Скрытый отчёт, доступный только по прямой ссылке |",
        "| `--no-upload` | Только локальный тест в терминале — **ничего не отправляет на сервер** |",
        "| `--json` | Вывести итоговый отчёт в формате JSON |",
        "| `-h`, `--help` | Показать справку |",
        "",
        "### Приватность и безопасность",
        "- Код [`bench.sh`](./bench.sh) полностью открыт и синхронизируется с продакшн-версией автоматически.",
        "- На сервер передаётся только **маскированный IPv4** вида `12.34.*.*` и обезличенный SHA-256 отпечаток железа; полный IP в публичных отчётах не хранится и не показывается.",
        "- Для полностью офлайн-диагностики используй флаг `--no-upload`.",
        "",
        "---",
        "",
        "## Ежедневный рейтинг провайдеров",
        "",
        "Топ-20 провайдеров по рейтингу и отзывам ([полный каталог из "
        f"{total_hosters} хостеров →]({SITE}/catalog)):",
        "",
        "| # | Провайдер | Категория | Рейтинг | Отзывы | Цена от | Пинг РФ | VPN-ready | FUP |",
        "| :---: | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- |",
    ]

    for idx, h in enumerate(hosters[:20], start=1):
        slug = h.get("slug", "")
        name = h.get("name", slug)
        cat = CATEGORY_LABELS.get(h.get("category", ""), h.get("category", "—"))
        rating = float(h.get("avg_rating") or 0)
        reviews = int(h.get("reviews_count") or 0)
        price = fmt_price(h.get("min_price_rub"))
        ping = fmt_ping(h.get("rf_ping_ms"))
        vpn = "Да" if h.get("vpn_ready") else "Нет"
        fup = FUP_LABELS.get(h.get("fup_policy", "unknown"), "Н/Д")
        lines.append(
            f"| {idx} | [{name}]({SITE}/hoster/{slug}) | {cat} | **{rating:.2f}** | {reviews} | {price} | {ping} | {vpn} | {fup} |"
        )

    lines.extend(
        [
            "",
            "---",
            "",
            "## Последние публичные замеры `bench.sh`",
            "",
            f"10 свежих замеров из [живой ленты тестов →]({SITE}/benchmarks):",
            "",
            "| Отчёт | Провайдер | Локация | Балл | Пинг РФ | Диск | Дата |",
            "| :--- | :--- | :--- | :---: | :---: | :---: | :---: |",
        ]
    )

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
            "## Полезные разделы HosterGuide",
            f"- [Каталог всех хостингов]({SITE}/catalog) — фильтры по цене, локации, FUP и оплате из РФ",
            f"- [VPS для VPN]({SITE}/vpn-vps) — проверенные серверы под VLESS / AmneziaWG с оплатой СБП и криптой",
            f"- [Сравнение провайдеров]({SITE}/compare) — детальные таблицы A vs B",
            f"- [Гайды и тесты]({SITE}/guides) — разборы ТСПУ, FUP-политик и выбора локаций",
            f"- [Скринер тарифов]({SITE}/plans) и [акции/промокоды]({SITE}/deals)",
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
    vpn_ready_count = sum(1 for h in hosters if h.get("vpn_ready"))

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
  <title>HosterGuide — Мини-зеркало рейтинга хостингов и bench.sh</title>
  <meta name="description" content="Ежедневно обновляемое зеркало рейтинга VPS и хостингов HosterGuide: цены, пинг РФ, FUP и живые замеры bench.sh." />
  <link rel="canonical" href="{SITE}/" />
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
    .wrap {{ max-width: 1120px; margin: 0 auto; padding: 24px 16px 56px; }}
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
    .controls {{ display: flex; flex-wrap: wrap; gap: 10px; align-items: center; margin: 20px 0 12px; }}
    input, select {{
      background: var(--surface); border: 1px solid var(--border); color: var(--text);
      padding: 8px 12px; border-radius: 8px; font-size: 14px;
    }}
    input {{ flex: 1 1 240px; }}
    .table-wrap {{ overflow-x: auto; background: var(--surface); border: 1px solid var(--border); border-radius: 12px; }}
    table {{ width: 100%; border-collapse: collapse; font-size: 14px; }}
    th, td {{ padding: 10px 12px; text-align: left; border-bottom: 1px solid var(--border); white-space: nowrap; }}
    th {{ color: var(--muted); font-weight: 600; font-size: 12px; background: var(--surface-2); }}
    tr:last-child td {{ border-bottom: 0; }}
    .ok {{ color: var(--ok); }}
    .muted {{ color: var(--muted); }}
    h2 {{ margin: 28px 0 12px; font-size: 18px; }}
    footer {{ margin-top: 32px; padding-top: 16px; border-top: 1px solid var(--border); font-size: 13px; color: var(--muted); }}
  </style>
</head>
<body>
  <div class="wrap">
    <div class="topbar">
      <div>
        <div class="brand">HosterGuide <span class="badge">GitHub Mirror</span></div>
        <div class="muted" style="font-size:13px;margin-top:4px;">Независимый рейтинг VPS и хостингов • Обновлено {html.escape(updated_utc)}</div>
      </div>
      <div style="display:flex;gap:8px;flex-wrap:wrap;">
        <a class="btn" href="{SITE}/">Открыть основной сайт →</a>
        <a class="btn btn-ghost" href="{REPO_URL}">Репозиторий GitHub</a>
      </div>
    </div>

    <div class="grid">
      <div class="card"><div class="kpi-label">Провайдеров в каталоге</div><div class="kpi-val">{total_hosters}</div></div>
      <div class="card"><div class="kpi-label">VPN-ready провайдеров</div><div class="kpi-val">{vpn_ready_count}</div></div>
      <div class="card"><div class="kpi-label">Отзывов пользователей</div><div class="kpi-val">{total_reviews}</div></div>
      <div class="card"><div class="kpi-label">Свежих тестов bench.sh</div><div class="kpi-val">{len(benchmarks)}</div></div>
    </div>

    <div class="card">
      <div style="font-weight:600;font-size:15px;">Быстрая проверка VPS скриптом bench.sh</div>
      <div class="muted" style="font-size:13px;margin-top:2px;">Замеры CPU/NVMe, пинга до РФ, 12+ GeoIP-баз и AI-разблокировки. Для офлайн-теста добавь <code>--no-upload</code>.</div>
      <div class="cmd-box">
        <code id="bench-cmd">bash &lt;(curl -fsSL https://hosterguide.com/bench.sh)</code>
        <button class="btn" type="button" id="copy-btn">Копировать</button>
      </div>
    </div>

    <h2>Рейтинг провайдеров</h2>
    <div class="controls">
      <input id="q" type="search" placeholder="Поиск по названию (Aeza, Timeweb, Beget...)" />
      <select id="cat">
        <option value="">Все категории</option>
        <option value="vpn_vps">VPN-VPS</option>
        <option value="web_hosting">Хостинги</option>
        <option value="site_builder">Конструкторы</option>
      </select>
    </div>
    <div class="table-wrap">
      <table>
        <thead>
          <tr>
            <th>#</th><th>Провайдер</th><th>Категория</th><th>Рейтинг</th><th>Отзывы</th><th>Цена от</th><th>Пинг РФ</th><th>VPN</th><th>FUP</th>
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

    <footer>
      Это лёгкое статическое зеркало <a href="{SITE}/">hosterguide.com</a>. Данные обновляются автоматически раз в сутки через GitHub Actions.
    </footer>
  </div>

  <script>
    const HOSTERS = {hosters_json};
    const BENCHES = {benches_json};
    const CAT = {{ vpn_vps: 'VPN-VPS', web_hosting: 'Хостинг', site_builder: 'Конструктор' }};
    const FUP = {{ none: 'Без FUP', soft_shape: 'Шейп', hard_cap: 'Квота ТБ', channel_cap: 'Лимит канала', fair_use: 'Fair Use', unknown: 'Н/Д' }};

    function esc(s) {{
      const d = document.createElement('div');
      d.textContent = String(s ?? '');
      return d.innerHTML;
    }}

    function renderHosters() {{
      const q = document.getElementById('q').value.trim().toLowerCase();
      const cat = document.getElementById('cat').value;
      const rows = HOSTERS.filter((h) => {{
        if (cat && h.category !== cat) return false;
        if (q && !h.name.toLowerCase().includes(q) && !h.slug.toLowerCase().includes(q)) return false;
        return true;
      }});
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
    document.getElementById('cat').addEventListener('change', renderHosters);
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
    updated_utc = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    summary = fetch_json(f"{SITE}/summary.json")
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

    readme = render_readme(summary, hosters, total_hosters, benchmarks, updated_utc)
    (ROOT / "README.md").write_text(readme, encoding="utf-8", newline="\n")

    mirror_html = render_mirror_html(hosters, total_hosters, benchmarks, updated_utc)
    (DOCS / "index.html").write_text(mirror_html, encoding="utf-8", newline="\n")

    print(
        f"Sync OK: hosters={total_hosters}, benchmarks={len(benchmarks)}, bench.sh={len(bench_script)} bytes"
    )


if __name__ == "__main__":
    main()
