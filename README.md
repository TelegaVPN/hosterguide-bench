# Аренда VPS и рейтинг хостингов 2026 — HosterGuide (тесты bench.sh, РФ, VPN)

> **🇷🇺 Русский** | [🇬🇧 English](./README.en.md)

[![Сайт HosterGuide](https://img.shields.io/badge/HosterGuide-52_провайдеров-3B82F6)](https://hosterguide.com/) [![Мини-зеркало](https://img.shields.io/badge/GitHub_Pages-Зеркало-10B981)](https://telegavpn.github.io/hosterguide-bench/) [![Отчёты bench.sh](https://img.shields.io/badge/Тесты_bench.sh-47+-6366F1)](https://hosterguide.com/benchmarks) [![Обновлено](https://img.shields.io/badge/UTC-2026-12-10_22:22_UTC-334155)](#общий-рейтинг-провайдеров)

Актуальный независимый рейтинг для тех, кто выбирает **аренду VPS/VDS в 2026 году** (Россия, Европа, США, Азия): реальные замеры NVMe/CPU и Steal через открытый скрипт [`bench.sh`](./bench.sh), проверка доступности подсетей из РФ (ТСПУ), FUP-условия по трафику, поддержка оплаты СБП/Мир/крипто и честные отзывы.

- **Основной сайт и скринер тарифов:** https://hosterguide.com/plans
- **Мини-зеркало (GitHub Pages):** https://telegavpn.github.io/hosterguide-bench/
- **Провайдеров в базе:** `52` | **VPS для VPN из РФ:** `28` | **Бюджетных до 300 ₽:** `19` | **Без FUP:** `7`
- **Отзывов пользователей:** `355` | **Обновлено (UTC):** `2026-12-10 22:22 UTC`

## Оглавление
- [Топ VPS для VPN (VLESS / Reality / AmneziaWG) с доступом из РФ](#топ-vps-для-vpn-vless--reality--amneziawg-с-доступом-из-рф)
- [Бюджетные VPS в аренду (до 300 ₽/мес)](#бюджетные-vps-в-аренду-до-300-мес)
- [VPS без FUP и шейпа трафика](#vps-без-fup-и-шейпа-трафика)
- [Общий рейтинг провайдеров](#общий-рейтинг-провайдеров)
- [Последние публичные замеры bench.sh](#последние-публичные-замеры-benchsh)
- [Инструкция по скрипту проверки VPS (bench.sh)](#инструкция-по-скрипту-проверки-vps-benchsh)
- [Как выбрать VPS в аренду в 2026 году](#как-выбрать-vps-в-аренду-в-2026-году)
- [FAQ: частые вопросы по аренде VPS](#faq-частые-вопросы-по-аренде-vps)

---

## Топ VPS для VPN (VLESS / Reality / AmneziaWG) с доступом из РФ

Провайдеры с подтверждённой доступностью из России и лояльной политикой ToS под личный VPN ([подробнее в разделе VPN-VPS →](https://hosterguide.com/vpn-vps)):

| # | Провайдер | Рейтинг | Отзывы | Цена от | Пинг РФ | FUP | Локации | Оплата |
| :---: | :--- | :---: | :---: | :---: | :---: | :--- | :--- | :--- |
| 1 | [ProCloud](https://hosterguide.com/hoster/procloud) | **5.00** | 4 | 300 ₽ | 953 мс | Лимит канала | RU, PL, US, PH | Мир, Карты РФ, Безнал |
| 2 | [Pirs.host](https://hosterguide.com/hoster/pirs) | **5.00** | 3 | 299 ₽ | 614 мс | Без FUP | FR, DE, NL, PL | СБП, Crypto, usdt |
| 3 | [Infrawire](https://hosterguide.com/hoster/infrawire) | **5.00** | 1 | 855 ₽ | 351 мс | Шейп | FR, DE, NL, GB +5 | СБП, Мир, Карты РФ |
| 4 | [AuroraHost](https://hosterguide.com/hoster/aurorahost) | **5.00** | 1 | 290 ₽ | 126 мс | Шейп | NL, DE, FI, ES +8 | Crypto, usdt, Visa/MC |
| 5 | [Waicore](https://hosterguide.com/hoster/waicore) | **5.00** | 1 | 450 ₽ | 313 мс | Квота ТБ | DE, FI, PL | Карты РФ, Crypto, Безнал |
| 6 | [Fornex](https://hosterguide.com/hoster/fornex) | **4.95** | 21 | 490 ₽ | 157 мс | Н/Д | DE, NL, CH, ES +1 | card_rf, Visa/MC, Crypto |
| 7 | [HostVDS](https://hosterguide.com/hoster/hostvds) | **4.79** | 19 | 155 ₽ | 801 мс | Квота ТБ | HK, LV, NL, US +2 | Мир, Crypto, usdt |
| 8 | [Play2Go](https://hosterguide.com/hoster/play2go) | **4.71** | 7 | 189 ₽ | 377 мс | Шейп | DE, FI, SE, NL +1 | Мир, СБП, Карты РФ |
| 9 | [Timeweb Cloud](https://hosterguide.com/hoster/timeweb-cloud) | **4.52** | 27 | 300 ₽ | 889 мс | Fair Use | RU, KZ, NL, DE +1 | Мир, СБП, Карты РФ |
| 10 | [AlfaHost](https://hosterguide.com/hoster/alfahost) | **4.43** | 0 | 695 ₽ | 446 мс | Шейп | NL, EE | Crypto, usdt, Карты РФ |
| 11 | [Rawi Host](https://hosterguide.com/hoster/rawi) | **4.29** | 0 | 523 ₽ | 447 мс | Шейп | PL, NL | Мир, СБП, Карты РФ |
| 12 | [Senko Digital](https://hosterguide.com/hoster/senko) | **4.25** | 4 | 258 ₽ | 669 мс | Квота ТБ | DE, FI, NL | Crypto, usdt, Карты РФ |
| 13 | [Akenai](https://hosterguide.com/hoster/akenai) | **4.22** | 0 | 595 ₽ | 863 мс | Шейп | DE, GB, NL | Visa/MC, Crypto |
| 14 | [NovaHosting](https://hosterguide.com/hoster/novahosting) | **4.20** | 0 | 334 ₽ | 999 мс | Fair Use | RU | Мир, Карты РФ |
| 15 | [DoubleServers](https://hosterguide.com/hoster/doubleservers) | **4.18** | 0 | 599 ₽ | 205 мс | Fair Use | PL, FR, US, SG +2 | СБП, Мир, Карты РФ |

---

## Бюджетные VPS в аренду (до 300 ₽/мес)

Недорогие виртуальные серверы для пет-проектов, ботов, прокси и тестовых стендов ([все тарифы и скидки →](https://hosterguide.com/deals)):

| # | Провайдер | Рейтинг | Отзывы | Цена от | Пинг РФ | FUP | Локации | Оплата |
| :---: | :--- | :---: | :---: | :---: | :---: | :--- | :--- | :--- |
| 1 | [CloudCore](https://hosterguide.com/hoster/cloudcore) | **1.00** | 1 | 59 ₽ | 522 мс | Квота ТБ | RU | Мир, СБП, Crypto |
| 2 | [H2NEXUS](https://hosterguide.com/hoster/h2nexus) | **1.00** | 3 | 95 ₽ | 606 мс | Без FUP | DE, PL, FI, GE | Visa/MC, Crypto |
| 3 | [ProfitServer](https://hosterguide.com/hoster/profitserver) | **4.67** | 6 | 100 ₽ | 721 мс | Шейп | RU, NL, DE, GB +12 | СБП, Мир, Карты РФ |
| 4 | [RUVDS](https://hosterguide.com/hoster/ruvds) | **4.09** | 22 | 149 ₽ | 999 мс | Шейп | RU, KZ, BY, AM +5 | Мир, СБП, Карты РФ |
| 5 | [XorekCloud (horek.cloud)](https://hosterguide.com/hoster/xorek) | **2.00** | 2 | 149 ₽ | 527 мс | Шейп | RU, DE, NL, FI | Мир, СБП, Карты РФ |
| 6 | [HostVDS](https://hosterguide.com/hoster/hostvds) | **4.79** | 19 | 155 ₽ | 801 мс | Квота ТБ | HK, LV, NL, US +2 | Мир, Crypto, usdt |
| 7 | [UX.Cloud](https://hosterguide.com/hoster/ux-cloud) | **4.07** | 0 | 180 ₽ | 999 мс | Квота ТБ | DE, NL, RU | Мир, СБП, card_rf |
| 8 | [Play2Go](https://hosterguide.com/hoster/play2go) | **4.71** | 7 | 189 ₽ | 377 мс | Шейп | DE, FI, SE, NL +1 | Мир, СБП, Карты РФ |
| 9 | [Aeza](https://hosterguide.com/hoster/aeza) | **4.13** | 24 | 199 ₽ | 776 мс | Без FUP | PL, RU, DE, FR +8 | Карты РФ, Мир, СБП |
| 10 | [FreakHosting](https://hosterguide.com/hoster/freakhosting) | **4.00** | 4 | 214 ₽ | 397 мс | Н/Д | DE, US | Visa/MC, Crypto |
| 11 | [JustHost](https://hosterguide.com/hoster/justhost) | **4.80** | 15 | 229 ₽ | 999 мс | Fair Use | RU, NL, DE, FI +10 | Мир, Карты РФ, Безнал |
| 12 | [Senko Digital](https://hosterguide.com/hoster/senko) | **4.25** | 4 | 258 ₽ | 669 мс | Квота ТБ | DE, FI, NL | Crypto, usdt, Карты РФ |
| 13 | [Vyrex](https://hosterguide.com/hoster/vyrex) | **4.03** | 0 | 258 ₽ | 337 мс | Шейп | NL, DE, PL | Мир, СБП, Crypto |
| 14 | [Selectel](https://hosterguide.com/hoster/selectel) | **4.77** | 22 | 281 ₽ | 814 мс | Квота ТБ | RU, KZ, UZ, KE | Мир, Карты РФ, Безнал |
| 15 | [Fourplex](https://hosterguide.com/hoster/fourplex) | **4.03** | 0 | 285 ₽ | 999 мс | Шейп | US | Visa/MC, Crypto |

---

## VPS без FUP и шейпа трафика

Провайдеры без скрытого урезания скорости канала (Fair Use Policy) при высокой нагрузке на сеть ([подробнее про FUP →](https://hosterguide.com/guides/vps-bez-fup-i-sheipa-trafika-2026)):

| # | Провайдер | Рейтинг | Отзывы | Цена от | Пинг РФ | FUP | Локации | Оплата |
| :---: | :--- | :---: | :---: | :---: | :---: | :--- | :--- | :--- |
| 1 | [Pirs.host](https://hosterguide.com/hoster/pirs) | **5.00** | 3 | 299 ₽ | 614 мс | Без FUP | FR, DE, NL, PL | СБП, Crypto, usdt |
| 2 | [Datalix](https://hosterguide.com/hoster/datalix) | **4.50** | 4 | 415 ₽ | 370 мс | Без FUP | DE | Visa/MC, Crypto |
| 3 | [Aeza](https://hosterguide.com/hoster/aeza) | **4.13** | 24 | 199 ₽ | 776 мс | Без FUP | PL, RU, DE, FR +8 | Карты РФ, Мир, СБП |
| 4 | [TurtleGuard Cloud](https://hosterguide.com/hoster/turtleguard) | **4.07** | 0 | 429 ₽ | 999 мс | Без FUP | DE, PL, CA, NL +1 | Visa/MC, Crypto |
| 5 | [Serverspace](https://hosterguide.com/hoster/serverspace) | **4.00** | 6 | 630 ₽ | 309 мс | Без FUP | RU, US, CA, BR +4 | Мир, СБП, Карты РФ |
| 6 | [HSHP](https://hosterguide.com/hoster/hshp) | **3.25** | 4 | 320 ₽ | 548 мс | Без FUP | DE, FI | Мир, СБП, Crypto |
| 7 | [H2NEXUS](https://hosterguide.com/hoster/h2nexus) | **1.00** | 3 | 95 ₽ | 606 мс | Без FUP | DE, PL, FI, GE | Visa/MC, Crypto |

---

## Общий рейтинг провайдеров

Полный список из 52 активных площадок (VPS/VDS, веб-хостинги, конструкторы — [фильтры и сравнения на сайте →](https://hosterguide.com/catalog)):

| # | Провайдер | Категория | Рейтинг | Отзывы | Цена от | Пинг РФ | VPN-ready | FUP |
| :---: | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| 1 | [ProCloud](https://hosterguide.com/hoster/procloud) | Хостинг | **5.00** | 4 | 300 ₽ | 953 мс | Да | Лимит канала |
| 2 | [Pirs.host](https://hosterguide.com/hoster/pirs) | VPN-VPS | **5.00** | 3 | 299 ₽ | 614 мс | Да | Без FUP |
| 3 | [Infrawire](https://hosterguide.com/hoster/infrawire) | VPN-VPS | **5.00** | 1 | 855 ₽ | 351 мс | Да | Шейп |
| 4 | [AuroraHost](https://hosterguide.com/hoster/aurorahost) | VPN-VPS | **5.00** | 1 | 290 ₽ | 126 мс | Да | Шейп |
| 5 | [Waicore](https://hosterguide.com/hoster/waicore) | VPN-VPS | **5.00** | 1 | 450 ₽ | 313 мс | Да | Квота ТБ |
| 6 | [Fornex](https://hosterguide.com/hoster/fornex) | VPN-VPS | **4.95** | 21 | 490 ₽ | 157 мс | Да | Н/Д |
| 7 | [JustHost](https://hosterguide.com/hoster/justhost) | VPN-VPS | **4.80** | 15 | 229 ₽ | 999 мс | Нет | Fair Use |
| 8 | [HostVDS](https://hosterguide.com/hoster/hostvds) | VPN-VPS | **4.79** | 19 | 155 ₽ | 801 мс | Да | Квота ТБ |
| 9 | [FirstVDS](https://hosterguide.com/hoster/firstvds) | Хостинг | **4.78** | 9 | 729 ₽ | 898 мс | Нет | Шейп |
| 10 | [Selectel](https://hosterguide.com/hoster/selectel) | Хостинг | **4.77** | 22 | 281 ₽ | 814 мс | Нет | Квота ТБ |
| 11 | [FastVPS](https://hosterguide.com/hoster/fastvps) | VPN-VPS | **4.77** | 13 | 490 ₽ | 999 мс | Нет | Н/Д |
| 12 | [Sprinthost](https://hosterguide.com/hoster/sprinthost) | Хостинг | **4.75** | 16 | 399 ₽ | 999 мс | Нет | Шейп |
| 13 | [Play2Go](https://hosterguide.com/hoster/play2go) | VPN-VPS | **4.71** | 7 | 189 ₽ | 377 мс | Да | Шейп |
| 14 | [Hetzner Cloud](https://hosterguide.com/hoster/hetzner) | VPN-VPS | **4.71** | 7 | 549 ₽ | 800 мс | Да | Квота ТБ |
| 15 | [ProfitServer](https://hosterguide.com/hoster/profitserver) | VPN-VPS | **4.67** | 6 | 100 ₽ | 721 мс | Нет | Шейп |
| 16 | [Timeweb Cloud](https://hosterguide.com/hoster/timeweb-cloud) | Хостинг | **4.52** | 27 | 300 ₽ | 889 мс | Да | Fair Use |
| 17 | [Datalix](https://hosterguide.com/hoster/datalix) | VPN-VPS | **4.50** | 4 | 415 ₽ | 370 мс | Да | Без FUP |
| 18 | [Beget](https://hosterguide.com/hoster/beget) | Хостинг | **4.44** | 25 | 330 ₽ | 839 мс | Нет | Шейп |
| 19 | [AlfaHost](https://hosterguide.com/hoster/alfahost) | VPN-VPS | **4.43** | 0 | 695 ₽ | 446 мс | Да | Шейп |
| 20 | [REG.RU](https://hosterguide.com/hoster/reg-ru) | Хостинг | **4.33** | 15 | 513 ₽ | 281 мс | Нет | Fair Use |
| 21 | [Rawi Host](https://hosterguide.com/hoster/rawi) | VPN-VPS | **4.29** | 0 | 523 ₽ | 447 мс | Да | Шейп |
| 22 | [Senko Digital](https://hosterguide.com/hoster/senko) | VPN-VPS | **4.25** | 4 | 258 ₽ | 669 мс | Да | Квота ТБ |
| 23 | [Alwyzon](https://hosterguide.com/hoster/alwyzon) | VPN-VPS | **4.25** | 4 | 465 ₽ | 487 мс | Да | Квота ТБ |
| 24 | [Akenai](https://hosterguide.com/hoster/akenai) | VPN-VPS | **4.22** | 0 | 595 ₽ | 863 мс | Да | Шейп |
| 25 | [NovaHosting](https://hosterguide.com/hoster/novahosting) | VPN-VPS | **4.20** | 0 | 334 ₽ | 999 мс | Да | Fair Use |
| 26 | [DoubleServers](https://hosterguide.com/hoster/doubleservers) | VPN-VPS | **4.18** | 0 | 599 ₽ | 205 мс | Да | Fair Use |
| 27 | [Aeza](https://hosterguide.com/hoster/aeza) | VPN-VPS | **4.13** | 24 | 199 ₽ | 776 мс | Да | Без FUP |
| 28 | [RUVDS](https://hosterguide.com/hoster/ruvds) | VPN-VPS | **4.09** | 22 | 149 ₽ | 999 мс | Нет | Шейп |
| 29 | [TurtleGuard Cloud](https://hosterguide.com/hoster/turtleguard) | VPN-VPS | **4.07** | 0 | 429 ₽ | 999 мс | Да | Без FUP |
| 30 | [UX.Cloud](https://hosterguide.com/hoster/ux-cloud) | VPN-VPS | **4.07** | 0 | 180 ₽ | 999 мс | Да | Квота ТБ |
| 31 | [H1Cloud](https://hosterguide.com/hoster/h1cloud) | VPN-VPS | **4.07** | 0 | 350 ₽ | 982 мс | Да | Шейп |
| 32 | [Soulful Host](https://hosterguide.com/hoster/soulful) | VPN-VPS | **4.07** | 0 | 450 ₽ | 421 мс | Да | Шейп |
| 33 | [Datagio](https://hosterguide.com/hoster/datagio) | VPN-VPS | **4.03** | 0 | 330 ₽ | 118 мс | Да | Квота ТБ |
| 34 | [Xytor](https://hosterguide.com/hoster/xytor) | VPN-VPS | **4.03** | 0 | 690 ₽ | 999 мс | Да | Н/Д |
| 35 | [Vyrex](https://hosterguide.com/hoster/vyrex) | VPN-VPS | **4.03** | 0 | 258 ₽ | 337 мс | Да | Шейп |
| 36 | [SharpTech](https://hosterguide.com/hoster/sharptech) | VPN-VPS | **4.03** | 0 | 455 ₽ | 182 мс | Да | Н/Д |
| 37 | [Fourplex](https://hosterguide.com/hoster/fourplex) | VPN-VPS | **4.03** | 0 | 285 ₽ | 999 мс | Нет | Шейп |
| 38 | [Serverspace](https://hosterguide.com/hoster/serverspace) | VPN-VPS | **4.00** | 6 | 630 ₽ | 309 мс | Нет | Без FUP |
| 39 | [U1Host](https://hosterguide.com/hoster/u1host) | VPN-VPS | **4.00** | 4 | 429 ₽ | 610 мс | Нет | Квота ТБ |
| 40 | [FreakHosting](https://hosterguide.com/hoster/freakhosting) | VPN-VPS | **4.00** | 4 | 214 ₽ | 397 мс | Да | Н/Д |
| 41 | [Hostup](https://hosterguide.com/hoster/hostup) | VPN-VPS | **3.75** | 4 | 475 ₽ | 385 мс | Да | Н/Д |
| 42 | [HostDzire](https://hosterguide.com/hoster/hostdzire) | VPN-VPS | **3.75** | 4 | 1040 ₽ | 337 мс | Нет | Квота ТБ |
| 43 | [AdminVPS](https://hosterguide.com/hoster/adminvps) | VPN-VPS | **3.67** | 21 | 349 ₽ | 999 мс | Нет | Fair Use |
| 44 | [PS.kz](https://hosterguide.com/hoster/ps-kz) | Хостинг | **3.67** | 3 | 715 ₽ | 999 мс | Нет | Шейп |
| 45 | [HostKey](https://hosterguide.com/hoster/hostkey) | VPN-VPS | **3.60** | 10 | 343 ₽ | 999 мс | Нет | Квота ТБ |
| 46 | [Kamatera](https://hosterguide.com/hoster/kamatera) | Хостинг | **3.50** | 4 | 380 ₽ | 401 мс | Нет | Квота ТБ |
| 47 | [HSHP](https://hosterguide.com/hoster/hshp) | VPN-VPS | **3.25** | 4 | 320 ₽ | 548 мс | Да | Без FUP |
| 48 | [ishosting](https://hosterguide.com/hoster/ishosting) | VPN-VPS | **3.17** | 12 | 485 ₽ | 994 мс | Нет | Шейп |
| 49 | [4VPS](https://hosterguide.com/hoster/4vps) | VPN-VPS | **2.33** | 3 | 590 ₽ | 631 мс | Да | Fair Use |
| 50 | [XorekCloud (horek.cloud)](https://hosterguide.com/hoster/xorek) | VPN-VPS | **2.00** | 2 | 149 ₽ | 527 мс | Да | Шейп |
| 51 | [H2NEXUS](https://hosterguide.com/hoster/h2nexus) | VPN-VPS | **1.00** | 3 | 95 ₽ | 606 мс | Да | Без FUP |
| 52 | [CloudCore](https://hosterguide.com/hoster/cloudcore) | Хостинг | **1.00** | 1 | 59 ₽ | 522 мс | Нет | Квота ТБ |

---

## Последние публичные замеры `bench.sh`

10 свежих проверок с живых серверов из [ленты бенчмарков →](https://hosterguide.com/benchmarks):

| Отчёт | Провайдер | Локация | Балл | Пинг РФ | Диск | Дата |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: |
| [`2a949dc83c`](https://hosterguide.com/bench/2a949dc83c) | Aeza | Russia/Moscow | **81.1**/100 | 1 мс | 540 MB/s | 2026-12-04 |
| [`2fbd2c5584`](https://hosterguide.com/bench/2fbd2c5584) | Aeza | USA | **74.5**/100 | 124 мс | 228 MB/s | 2026-12-03 |
| [`01a0bc541c`](https://hosterguide.com/bench/01a0bc541c) | Aeza | Sweden, Stockholm | **88.9**/100 | 26 мс | 473 MB/s | 2026-12-03 |
| [`accf0b5c65`](https://hosterguide.com/bench/accf0b5c65) | Aeza | USA | **78.8**/100 | 119 мс | 147 MB/s | 2026-12-03 |
| [`ba1e85c34f`](https://hosterguide.com/bench/ba1e85c34f) | Aeza | Russia, Moscow | **86.3**/100 | 1 мс | 1740 MB/s | 2026-12-03 |
| [`91213cef74`](https://hosterguide.com/bench/91213cef74) | Aeza | Russia, Saint Petersburg | **82.5**/100 | 8 мс | 639 MB/s | 2026-12-03 |
| [`5581d25672`](https://hosterguide.com/bench/5581d25672) | Aeza | Sweden, Stockholm | **87.4**/100 | 22 мс | 651 MB/s | 2026-12-03 |
| [`b8d0db515a`](https://hosterguide.com/bench/b8d0db515a) | Aeza | USA, Charlotte | **81.3**/100 | 122 мс | 1536 MB/s | 2026-12-03 |
| [`06f8d5df66`](https://hosterguide.com/bench/06f8d5df66) | Aeza | Austria, Vienna | **87.0**/100 | 42 мс | 709 MB/s | 2026-12-03 |
| [`58552144c6`](https://hosterguide.com/bench/58552144c6) | Aeza | Vienna (AT) | **86.0**/100 | 43 мс | 655 MB/s | 2026-12-03 |

---

## Инструкция по скрипту проверки VPS (`bench.sh`)

Перед тем как переносить продакшн или настраивать VPN на новом сервере, прогоните быструю диагностику прямо на VPS:

```bash
bash <(curl -fsSL https://hosterguide.com/bench.sh)
```

Резервная команда через GitHub (если основной домен недоступен с узла):

```bash
bash <(curl -fsSL https://raw.githubusercontent.com/TelegaVPN/hosterguide-bench/main/bench.sh)
```

### Что проверяет `bench.sh`
1. **Железо и виртуализация:** модель CPU, количество vCPU, RAM, тип виртуализации (`systemd-detect-virt`), ядро Linux, TCP congestion control (`bbr`/`cubic`) и `qdisc`.
2. **Производительность и оверселл:** тест `CPU SHA256` (single-thread через `openssl`), замер `CPU Steal %` по `/proc/stat`, последовательная запись диска 256 МБ (`dd oflag=direct conv=fdatasync`), проверка IPv6 и 25-го порта SMTP.
3. **IP, ASN и 12+ GeoIP-баз:** определение ASN и провайдера, сверка страны по 12 GeoIP-источникам (`ipinfo`, `ip-api`, `Cloudflare`, `RIPE`, `2ip` и др.), тип IP (`Hosting`/`ISP`/`Proxy`), проверка по DNSBL.
4. **Связность с РФ и миром:** замеры пинга до российских и зарубежных узлов.
5. **Гео-разблокировка AI и стримингов:** доступность OpenAI/ChatGPT, Claude, Gemini, YouTube, Netflix, Spotify и других сервисов.

### Параметры командной строки

| Флаг | Описание |
| :--- | :--- |
| `--hoster <slug>` | Указать slug или название провайдера вручную (по умолчанию определяется по ASN) |
| `--plan <name>` | Название тарифа (например, `"NVMe Start 1vCPU"`) |
| `--location <loc>` | Переопределить локацию вручную |
| `--token <token>` | Привязать отчёт к аккаунту (токен из кабинета/бота HosterGuide) |
| `--public` | Опубликовать отчёт в общей ленте без интерактивного вопроса |
| `--private` | Скрытый отчёт, доступный только по прямой ссылке |
| `--no-upload` | Только локальный вывод в терминале — **ничего не отправляет на сервер** |
| `--json` | Вывести итоговый отчёт в формате JSON |
| `-h`, `--help` | Показать справку |

### Приватность и безопасность
- Исходный код [`bench.sh`](./bench.sh) полностью открыт и синхронизируется с продакшн-версией автоматически.
- На сервер передаётся только **маскированный IPv4** вида `12.34.*.*` и обезличенный SHA-256 отпечаток железа; полный IP в публичных отчётах не хранится.
- Для полностью офлайн-проверки используйте `--no-upload`.

---

## Как выбрать VPS в аренду в 2026 году

1. **Смотрите на `CPU Steal %` и скорость NVMe:** на перегруженных нодах `CPU Steal` превышает 3–5%, а скорость `dd` падает ниже 200 MB/s — проверяйте сразу после покупки через `bench.sh`.
2. **Проверяйте условия FUP (Fair Use Policy):** дешёвый безлимитный порт «1 Гбит/с» часто режется до 10–100 Мбит/с после 1–5 ТБ трафика.
3. **Учитывайте связность с РФ:** для пользователей из России важны прямые маршруты до Москвы/СПб без потерь и незаблокированные ТСПУ подсети.
4. **Проверяйте чистоту IP под задачи:** если нужен доступ к ChatGPT, Gemini или зарубежным сервисам, смотрите в отчёте блок GeoIP и `remnawave/geocheck`.
5. **Удобство оплаты и смена IP:** заранее уточняйте оплату через СБП/карты РФ/крипту и стоимость замены IP при попадании подсети под фильтрацию.

---

## FAQ: частые вопросы по аренде VPS

### Какой VPS арендовать для личного VPN (VLESS / Reality / AmneziaWG) из РФ?
Выбирайте локации с низким пингом до РФ (Финляндия, Германия, Нидерланды, Латвия, Польша) и лояльным ToS — актуальный список с тестами собран на странице [VPS для VPN →](https://hosterguide.com/vpn-vps) и в [гайде по выбору VPS для VPN 2026 →](https://hosterguide.com/guides/kak-vybrat-vps-dlya-vpn-iz-rf-2026).

### Какие самые дешёвые VPS с оплатой из России?
Актуальные тарифы до 300 ₽/мес с оплатой по СБП, картами Мир или криптовалютой можно отсортировать в [скринере тарифов →](https://hosterguide.com/plans) и разделе [акций и промокодов →](https://hosterguide.com/deals).

### Что делать, если IP на арендованном VPS не открывается из РФ (заблокирован ТСПУ)?
Запросить смену IP у провайдера или сменить подсеть/локацию — пошаговый разбор есть в гайде [что делать при блокировке IP ТСПУ →](https://hosterguide.com/guides/kak-smenit-ip-na-vps-esli-zablokirovali-tspu).

### Как сравнить двух хостинг-провайдеров между собой?
Откройте [матрицу сравнений A vs B →](https://hosterguide.com/compare), где сопоставлены цены, пинг, FUP, локации и отзывы.

### Насколько безопасен запуск `bench.sh` на сервере?
Скрипт не требует установки бинарников, использует стандартные системные утилиты и имеет открытый код в этом репозитории. С флагом `--no-upload` все замеры остаются только у вас в терминале.
