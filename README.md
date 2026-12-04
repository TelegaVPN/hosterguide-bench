# HosterGuide Bench & Live Rating

[![Сайт HosterGuide](https://img.shields.io/badge/HosterGuide-38_провайдеров-3B82F6)](https://hosterguide.com/) [![Мини-зеркало](https://img.shields.io/badge/GitHub_Pages-Зеркало-10B981)](https://telegavpn.github.io/hosterguide-bench/) [![Отчёты bench.sh](https://img.shields.io/badge/Тесты_bench.sh-38+-6366F1)](https://hosterguide.com/benchmarks) [![Обновлено](https://img.shields.io/badge/UTC-2026-12-04_13:11_UTC-334155)](#ежедневный-рейтинг-провайдеров)

Открытый скрипт диагностики VPS (`bench.sh`) и ежедневно обновляемый рейтинг хостингов, VPS для VPN и конструкторов с реальными замерами YABS/NVMe, проверкой связности из РФ и FUP-ограничений от **[HosterGuide](https://hosterguide.com/)**.

- **Основной сайт:** https://hosterguide.com/
- **Мини-зеркало (GitHub Pages):** https://telegavpn.github.io/hosterguide-bench/
- **Активных провайдеров:** `38` (доступны из РФ: `38`, VPN-ready: `30`)
- **Суммарно отзывов в базе:** `278`
- **Последних публичных отчётов `bench.sh` в ленте:** `38`
- **Обновлено (UTC):** `2026-12-04 13:11 UTC`

---

## Быстрый запуск `bench.sh`

Основная команда (актуальная версия с основного домена):

```bash
bash <(curl -fsSL https://hosterguide.com/bench.sh)
```

Резервная команда через GitHub (если основной домен временно недоступен):

```bash
bash <(curl -fsSL https://raw.githubusercontent.com/TelegaVPN/hosterguide-bench/main/bench.sh)
```

### Что проверяет скрипт
1. **Железо и виртуализация:** модель CPU, количество vCPU, RAM, тип виртуализации (`systemd-detect-virt`), ядро, TCP congestion control (`bbr`/`cubic`) и `qdisc`.
2. **Производительность:** тест `CPU SHA256` (single-thread через `openssl`), замер `CPU Steal %` по `/proc/stat`, последовательная запись диска 256 МБ (`dd oflag=direct conv=fdatasync`), проверка IPv6 и 25-го порта SMTP.
3. **IP, ASN и 12+ GeoIP-баз:** определение ASN и провайдера, проверка консистентности страны по 12 GeoIP-источникам (`ipinfo`, `ip-api`, `Cloudflare`, `RIPE`, `2ip` и др.), тип IP (`Hosting`/`ISP`/`Proxy`), проверка DNSBL.
4. **Связность из РФ и мира:** замеры пинга до российских и зарубежных узлов.
5. **Гео-разблокировка AI и стримингов:** проверка доступности ChatGPT/OpenAI, Claude, Gemini, YouTube, Netflix, Spotify и других сервисов.

### Параметры командной строки

| Флаг | Описание |
| :--- | :--- |
| `--hoster <slug>` | Указать slug или название провайдера вручную (по умолчанию определяется по ASN) |
| `--plan <name>` | Название тарифа (например, `"Promo 1vCPU"`) |
| `--location <loc>` | Переопределить локацию вручную |
| `--token <token>` | Привязать отчёт к аккаунту (токен из кабинета/бота HosterGuide) |
| `--public` | Сразу опубликовать отчёт в общей ленте без интерактивного вопроса |
| `--private` | Скрытый отчёт, доступный только по прямой ссылке |
| `--no-upload` | Только локальный тест в терминале — **ничего не отправляет на сервер** |
| `--json` | Вывести итоговый отчёт в формате JSON |
| `-h`, `--help` | Показать справку |

### Приватность и безопасность
- Код [`bench.sh`](./bench.sh) полностью открыт и синхронизируется с продакшн-версией автоматически.
- На сервер передаётся только **маскированный IPv4** вида `12.34.*.*` и обезличенный SHA-256 отпечаток железа; полный IP в публичных отчётах не хранится и не показывается.
- Для полностью офлайн-диагностики используй флаг `--no-upload`.

---

## Ежедневный рейтинг провайдеров

Топ-20 провайдеров по рейтингу и отзывам ([полный каталог из 38 хостеров →](https://hosterguide.com/catalog)):

| # | Провайдер | Категория | Рейтинг | Отзывы | Цена от | Пинг РФ | VPN-ready | FUP |
| :---: | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| 1 | [Play2Go](https://hosterguide.com/hoster/play2go) | VPN-VPS | **4.43** | 0 | 189 ₽ | 310 мс | Да | Шейп |
| 2 | [Aeza](https://hosterguide.com/hoster/aeza) | VPN-VPS | **4.20** | 24 | 199 ₽ | 721 мс | Да | Без FUP |
| 3 | [Sprinthost](https://hosterguide.com/hoster/sprinthost) | Хостинг | **4.17** | 17 | 99 ₽ | 999 мс | Нет | Шейп |
| 4 | [Timeweb Cloud](https://hosterguide.com/hoster/timeweb-cloud) | Хостинг | **4.15** | 26 | 300 ₽ | 821 мс | Да | Fair Use |
| 5 | [FirstVDS](https://hosterguide.com/hoster/firstvds) | Хостинг | **4.15** | 9 | 729 ₽ | 760 мс | Да | Шейп |
| 6 | [Beget](https://hosterguide.com/hoster/beget) | Хостинг | **4.10** | 26 | 330 ₽ | 739 мс | Нет | Шейп |
| 7 | [REG.RU](https://hosterguide.com/hoster/reg-ru) | Хостинг | **4.09** | 15 | 513 ₽ | 211 мс | Нет | Fair Use |
| 8 | [Fornex](https://hosterguide.com/hoster/fornex) | VPN-VPS | **4.06** | 18 | 490 ₽ | 139 мс | Да | Н/Д |
| 9 | [ProCloud](https://hosterguide.com/hoster/procloud) | Хостинг | **4.05** | 0 | 300 ₽ | 789 мс | Да | Лимит канала |
| 10 | [JustHost](https://hosterguide.com/hoster/justhost) | VPN-VPS | **4.04** | 15 | 229 ₽ | 999 мс | Да | Fair Use |
| 11 | [Selectel](https://hosterguide.com/hoster/selectel) | Хостинг | **4.02** | 23 | 281 ₽ | 781 мс | Нет | Квота ТБ |
| 12 | [VDSina](https://hosterguide.com/hoster/vdsina) | VPN-VPS | **4.01** | 7 | 2400 ₽ | 440 мс | Да | Квота ТБ |
| 13 | [Pirs.host](https://hosterguide.com/hoster/pirs) | VPN-VPS | **3.96** | 0 | 299 ₽ | 478 мс | Да | Шейп |
| 14 | [Infrawire](https://hosterguide.com/hoster/infrawire) | VPN-VPS | **3.96** | 0 | 855 ₽ | 404 мс | Да | Шейп |
| 15 | [DoubleServers](https://hosterguide.com/hoster/doubleservers) | VPN-VPS | **3.96** | 0 | 599 ₽ | 215 мс | Да | Fair Use |
| 16 | [AlfaHost](https://hosterguide.com/hoster/alfahost) | VPN-VPS | **3.96** | 0 | 695 ₽ | 505 мс | Да | Шейп |
| 17 | [4VPS](https://hosterguide.com/hoster/4vps) | VPN-VPS | **3.96** | 0 | 590 ₽ | 350 мс | Да | Fair Use |
| 18 | [Rawi Host](https://hosterguide.com/hoster/rawi) | VPN-VPS | **3.96** | 0 | 523 ₽ | 279 мс | Да | Шейп |
| 19 | [NovaHosting](https://hosterguide.com/hoster/novahosting) | VPN-VPS | **3.96** | 0 | 334 ₽ | 826 мс | Да | Fair Use |
| 20 | [RUVDS](https://hosterguide.com/hoster/ruvds) | VPN-VPS | **3.91** | 23 | 149 ₽ | 999 мс | Нет | Шейп |

---

## Последние публичные замеры `bench.sh`

10 свежих замеров из [живой ленты тестов →](https://hosterguide.com/benchmarks):

| Отчёт | Провайдер | Локация | Балл | Пинг РФ | Диск | Дата |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: |
| [`2ef4a0c527`](https://hosterguide.com/bench/2ef4a0c527) | PS.kz | Kazakhstan, Astana | **74.1**/100 | 63 мс | 719 MB/s | 2026-12-04 |
| [`2a949dc83c`](https://hosterguide.com/bench/2a949dc83c) | Aeza | Russia/Moscow | **81.1**/100 | 1 мс | 540 MB/s | 2026-12-04 |
| [`33e9408787`](https://hosterguide.com/bench/33e9408787) | Selectel | Russia | **76.1**/100 | 1 мс | 321 MB/s | 2026-12-04 |
| [`6c66b5c688`](https://hosterguide.com/bench/6c66b5c688) | Rawi Host | Poland | **85.2**/100 | 62 мс | 2764 MB/s | 2026-12-04 |
| [`2fbd2c5584`](https://hosterguide.com/bench/2fbd2c5584) | Aeza | USA | **74.5**/100 | 124 мс | 228 MB/s | 2026-12-03 |
| [`2ee5c2affc`](https://hosterguide.com/bench/2ee5c2affc) | NovaHosting | Russia/Novosibirsk | **79.7**/100 | 42 мс | 404 MB/s | 2026-12-03 |
| [`fbf53782b9`](https://hosterguide.com/bench/fbf53782b9) | Infrawire | USA | **75.4**/100 | 105 мс | 2867 MB/s | 2026-12-03 |
| [`164744b13b`](https://hosterguide.com/bench/164744b13b) | Infrawire | Turkey | **82.4**/100 | 68 мс | 2457 MB/s | 2026-12-03 |
| [`66e2ac4e74`](https://hosterguide.com/bench/66e2ac4e74) | ProCloud | USA | **70.8**/100 | 179 мс | 2150 MB/s | 2026-12-03 |
| [`991d2d1ba3`](https://hosterguide.com/bench/991d2d1ba3) | ProCloud | Russia | **70.8**/100 | 2 мс | 584 MB/s | 2026-12-03 |

---

## Полезные разделы HosterGuide
- [Каталог всех хостингов](https://hosterguide.com/catalog) — фильтры по цене, локации, FUP и оплате из РФ
- [VPS для VPN](https://hosterguide.com/vpn-vps) — проверенные серверы под VLESS / AmneziaWG с оплатой СБП и криптой
- [Сравнение провайдеров](https://hosterguide.com/compare) — детальные таблицы A vs B
- [Гайды и тесты](https://hosterguide.com/guides) — разборы ТСПУ, FUP-политик и выбора локаций
- [Скринер тарифов](https://hosterguide.com/plans) и [акции/промокоды](https://hosterguide.com/deals)
