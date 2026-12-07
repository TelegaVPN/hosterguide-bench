#!/usr/bin/env bash
# ==============================================================================
# HosterGuide Bench v2.3 — Диагностика VPS, РФ-связность, 12+ GeoIP-баз, remnawave/geocheck (AI и стриминги)
# Использование:
#   bash <(curl -fsSL https://hosterguide.com/bench.sh)
#   wget -qO- https://hosterguide.com/bench.sh | bash
# ==============================================================================
set -euo pipefail

API_ENDPOINT="${HG_API_ENDPOINT:-https://hosterguide.com/api/v1/benchmarks/ingest}"
PROFILE="vpn"
TOKEN=""
HOSTER_SLUG=""
PLAN_NAME=""
LOCATION_OVERRIDE=""
VISIBILITY_MODE="ask"
NO_UPLOAD=0
JSON_ONLY=0
TERM_LOG=""

BOLD=$'\033[1m'
DIM=$'\033[2m'
RED=$'\033[0;31m'
GREEN=$'\033[0;32m'
YELLOW=$'\033[1;33m'
BLUE=$'\033[0;34m'
CYAN=$'\033[0;36m'
NC=$'\033[0m'

usage() {
  cat <<'EOF'
HosterGuide Bench v2.3 — диагностика VPS (CPU, NVMe, пинги РФ/мир, 12+ GeoIP, remnawave/geocheck AI и стриминги)

Опции:
  --hoster <slug>     Slug или название хостера (Enter = автоопределение по ASN)
  --plan <name>       Название тарифа/услуги
  --location <loc>    Локация вручную
  --token <token>     Персональный токен из бота/кабинета
  --public            Опубликовать в каталоге без вопроса
  --private           Приватный отчёт (только по ссылке)
  --no-upload         Только локальный вывод, без отправки
  --json              Вывести итоговый JSON
  -h, --help          Справка
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --hoster) HOSTER_SLUG="${2:-}"; shift 2 ;;
    --plan) PLAN_NAME="${2:-}"; shift 2 ;;
    --location) LOCATION_OVERRIDE="${2:-}"; shift 2 ;;
    --token) TOKEN="${2:-}"; shift 2 ;;
    --profile) PROFILE="${2:-vpn}"; shift 2 ;;
    --public) VISIBILITY_MODE="public"; shift ;;
    --private) VISIBILITY_MODE="private"; shift ;;
    --no-upload) NO_UPLOAD=1; shift ;;
    --json) JSON_ONLY=1; shift ;;
    -h|--help) usage; exit 0 ;;
    *) echo "Неизвестный параметр: $1" >&2; usage >&2; exit 2 ;;
  esac
done

log() {
  local plain
  plain=$(printf "%s" "$*" | sed -r 's/\x1B\[[0-9;]*[mK]//g')
  TERM_LOG+="${plain}"$'\n'
  [[ "$JSON_ONLY" -eq 1 ]] && return 0
  printf "%s\n" "$*"
}

need_cmd() { command -v "$1" >/dev/null 2>&1; }

START_TS=$(date +%s)
log ""
log "${BOLD}${CYAN}-------------------- HosterGuide Bench v2.4 --------------------${NC}"
log " $(printf '%-16s : %s' 'Version' "${CYAN}v2.4${NC} ${DIM}(CPU/NVMe + Unicast RF/World + remnawave/geocheck)${NC}")"
log " $(printf '%-16s : %s' 'Usage' "${YELLOW}bash <(curl -fsSL https://hosterguide.com/bench.sh)${NC}")"
log "${DIM}----------------------------------------------------------------${NC}"

# ------------------------------------------------------------------------------
# 1. Система и железо
# ------------------------------------------------------------------------------
CPU_MODEL=$(awk -F: '/model name/ {gsub(/^[ \t]+/, "", $2); print $2; exit}' /proc/cpuinfo 2>/dev/null || echo "Unknown CPU")
CPU_CORES=$(nproc 2>/dev/null || echo 1)
RAM_MB=$(awk '/MemTotal/ {printf "%d", $2/1024}' /proc/meminfo 2>/dev/null || echo 0)
VIRT=$(systemd-detect-virt 2>/dev/null || echo "unknown")
OS_NAME=$(awk -F= '/^PRETTY_NAME=/ {gsub(/"/, "", $2); print $2; exit}' /etc/os-release 2>/dev/null || uname -s)
KERNEL_VERSION=$(uname -r 2>/dev/null || echo "unknown")
DMI_VENDOR=$(cat /sys/class/dmi/id/sys_vendor 2>/dev/null | tr -d '\n' || echo "")
DMI_UUID=$(cat /sys/class/dmi/id/product_uuid 2>/dev/null | tr -d '\n' || echo "")
DISK_MODEL=$(lsblk -dno TYPE,MODEL 2>/dev/null | awk '$1=="disk" {$1=""; sub(/^[ \t]+/, ""); if (NF) {print; exit}}' || echo "")
DISK_SERIAL=$(lsblk -dno TYPE,SERIAL 2>/dev/null | awk '$1=="disk" {$1=""; sub(/^[ \t]+/, ""); if (NF) {print; exit}}' || echo "")
PRIMARY_MAC=$(ip -o link show 2>/dev/null | awk '$2 !~ /^lo:/ && /link\/ether/ {print $17; exit}' || echo "")
TCP_CC=$(sysctl -n net.ipv4.tcp_congestion_control 2>/dev/null || echo "unknown")
QDISC=$(sysctl -n net.core.default_qdisc 2>/dev/null || echo "unknown")
UPTIME_STR=$(uptime -p 2>/dev/null | sed 's/^up //' || echo "—")
LOAD_AVG=$(awk '{print $1" "$2" "$3}' /proc/loadavg 2>/dev/null || echo "—")
IPV6_OK="false"
ip -6 addr show scope global 2>/dev/null | grep -q inet6 && IPV6_OK="true"

PORT25_OPEN="false"
if need_cmd timeout; then
  timeout 2 bash -c 'cat < /dev/null > /dev/tcp/gmail-smtp-in.l.google.com/25' 2>/dev/null && PORT25_OPEN="true"
fi

HW_SEED="v1|${DMI_UUID}|${PRIMARY_MAC}|${CPU_MODEL}|${CPU_CORES}|${DISK_SERIAL:-$DISK_MODEL}"
HW_FINGERPRINT=""
need_cmd sha256sum && HW_FINGERPRINT=$(printf "%s" "$HW_SEED" | sha256sum | awk '{print substr($1, 1, 24)}')

CPU_STEAL_PCT="0.00"
if [[ -r /proc/stat ]]; then
  read -r _ u1 n1 s1 i1 w1 q1 sq1 st1 _ < /proc/stat
  sleep 1
  read -r _ u2 n2 s2 i2 w2 q2 sq2 st2 _ < /proc/stat
  dt=$(( (u2+n2+s2+i2+w2+q2+sq2+st2) - (u1+n1+s1+i1+w1+q1+sq1+st1) ))
  dst=$(( st2 - st1 ))
  (( dt > 0 )) && CPU_STEAL_PCT=$(awk -v dst="$dst" -v dt="$dt" 'BEGIN {printf "%.2f", (dst*100.0)/dt}')
fi

CPU_SCORE_SINGLE="null"
if need_cmd openssl; then
  SHA_K=$(openssl speed -seconds 1 -evp sha256 2>/dev/null | awk '/^sha256/ {gsub(/k/,"",$NF); printf "%d", $NF/1000}' || echo "")
  [[ -n "$SHA_K" && "$SHA_K" =~ ^[0-9]+$ && "$SHA_K" -gt 0 ]] && CPU_SCORE_SINGLE="$SHA_K"
fi

# 2. Замер диска
DISK_READ_MBS=0
TMP_DISK="/tmp/hg-bench-disk-$$.tmp"
trap 'rm -f "$TMP_DISK"' EXIT
if need_cmd dd; then
  DD_OUT=$(dd if=/dev/zero of="$TMP_DISK" bs=1M count=256 oflag=direct conv=fdatasync 2>&1 || dd if=/dev/zero of="$TMP_DISK" bs=1M count=256 conv=fdatasync 2>&1 || true)
  DISK_SPEED=$(echo "$DD_OUT" | grep -oE '[0-9]+([.,][0-9]+)? [MG]B/s' | tail -n1 || echo "")
  if [[ -n "$DISK_SPEED" ]]; then
    VAL=$(echo "$DISK_SPEED" | awk '{gsub(",", ".", $1); print $1}')
    UNIT=$(echo "$DISK_SPEED" | awk '{print $2}')
    if [[ "$UNIT" == "GB/s" ]]; then
      DISK_READ_MBS=$(awk -v v="$VAL" 'BEGIN {printf "%d", v*1024}')
    else
      DISK_READ_MBS=$(awk -v v="$VAL" 'BEGIN {printf "%d", v}')
    fi
  fi
  rm -f "$TMP_DISK"
fi

IPV6_BADGE=$( [[ "$IPV6_OK" == "true" ]] && echo "${GREEN}✓ Online${NC}" || echo "${RED}✗ Offline${NC}" )
P25_BADGE=$( [[ "$PORT25_OPEN" == "true" ]] && echo "${GREEN}✓ Open${NC}" || echo "${YELLOW}✗ Blocked${NC}" )
log ""
log "${BOLD}[1/5] Система и производительность${NC}"
log " $(printf '%-16s : %s' 'CPU Model' "${CYAN}${CPU_MODEL}${NC} (${GREEN}${CPU_CORES} vCPU${NC})")"
log " $(printf '%-16s : %s' 'RAM / Disk' "${CYAN}${RAM_MB} MB${NC} | ${DISK_MODEL:-Virtual Disk}")"
log " $(printf '%-16s : %s' 'OS / Kernel' "${CYAN}${OS_NAME}${NC} (${KERNEL_VERSION})")"
log " $(printf '%-16s : %s' 'Virt / TCP CC' "${CYAN}${VIRT}${NC} | ${GREEN}${TCP_CC} / ${QDISC}${NC}")"
log " $(printf '%-16s : %s' 'Uptime / Load' "${UPTIME_STR} | Load: ${LOAD_AVG}")"
log " $(printf '%-16s : %s' 'IPv6 / Port 25' "${IPV6_BADGE} | Port 25: ${P25_BADGE}")"
log " $(printf '%-16s : %s' 'Disk I/O' "${YELLOW}${DISK_READ_MBS} MB/s${NC} | CPU SHA256: ${GREEN}${CPU_SCORE_SINGLE} MB/s${NC} | Steal: ${GREEN}${CPU_STEAL_PCT}%${NC}")"

# ------------------------------------------------------------------------------
# 3. IP, ASN, 12 GeoIP-баз и DNSBL
# ------------------------------------------------------------------------------
IP_META=$(curl -fsS4 --max-time 5 "https://ipinfo.io/json" 2>/dev/null || echo "{}")
RAW_IP=$(echo "$IP_META" | sed -n 's/.*"ip"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/p' | head -n1 || echo "")
IP_MASKED=""
REV_IP=""
if [[ "$RAW_IP" =~ ^([0-9]+)\.([0-9]+)\.([0-9]+)\.([0-9]+)$ ]]; then
  IP_MASKED="${BASH_REMATCH[1]}.${BASH_REMATCH[2]}.*.*"
  REV_IP="${BASH_REMATCH[4]}.${BASH_REMATCH[3]}.${BASH_REMATCH[2]}.${BASH_REMATCH[1]}"
fi
SOURCE_ORG=$(echo "$IP_META" | sed -n 's/.*"org"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/p' | head -n1 || echo "")
SOURCE_ASN=$(echo "$SOURCE_ORG" | grep -oE 'AS[0-9]+' | tr -d 'AS' | head -n1 || echo "")
DETECTED_CITY=$(echo "$IP_META" | sed -n 's/.*"city"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/p' | head -n1 || echo "")
DETECTED_CC=$(echo "$IP_META" | sed -n 's/.*"country"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/p' | head -n1 || echo "")
LOCATION="${LOCATION_OVERRIDE:-${DETECTED_CITY:+${DETECTED_CITY} (${DETECTED_CC})}}"
[[ -z "$LOCATION" ]] && LOCATION="${DETECTED_CC:-Unknown}"

GEO_IPINFO="${DETECTED_CC:-N/A}"
IPAPI_COM=$(curl -fsS4 --max-time 4 "http://ip-api.com/json/?fields=countryCode,isp,hosting,proxy,mobile" 2>/dev/null || echo "{}")
GEO_IPAPICOM=$(echo "$IPAPI_COM" | sed -n 's/.*"countryCode"[[:space:]]*:[[:space:]]*"\([A-Z][A-Z]\)".*/\1/p' | head -n1 || echo "")
[[ -z "$GEO_IPAPICOM" ]] && GEO_IPAPICOM="N/A"
IP_TYPE="ISP"
echo "$IPAPI_COM" | grep -q '"hosting":true' && IP_TYPE="Hosting"
echo "$IPAPI_COM" | grep -q '"proxy":true' && IP_TYPE="Proxy/VPN"
echo "$IPAPI_COM" | grep -q '"mobile":true' && IP_TYPE="Mobile"

GEO_IPAPICO=$(curl -fsS4 --max-time 4 "https://ipapi.co/country/" 2>/dev/null | grep -oE '^[A-Z]{2}$' || echo "N/A")
GEO_IPWHO=$(curl -fsS4 --max-time 4 "https://ipwho.is/" 2>/dev/null | sed -n 's/.*"country_code"[[:space:]]*:[[:space:]]*"\([A-Z][A-Z]\)".*/\1/p' | head -n1 || echo "")
[[ -z "$GEO_IPWHO" ]] && GEO_IPWHO="N/A"
GEO_CF=$(curl -fsS4 --max-time 4 "https://www.cloudflare.com/cdn-cgi/trace" 2>/dev/null | awk -F= '/^loc=/ {print $2; exit}' || echo "N/A")
[[ -z "$GEO_CF" ]] && GEO_CF="N/A"
GEO_COUNTRYIS=$(curl -fsS4 --max-time 4 "https://api.country.is/" 2>/dev/null | sed -n 's/.*"country"[[:space:]]*:[[:space:]]*"\([A-Z][A-Z]\)".*/\1/p' | head -n1 || echo "")
[[ -z "$GEO_COUNTRYIS" ]] && GEO_COUNTRYIS="N/A"
GEO_GEOJS=$(curl -fsS4 --max-time 4 "https://get.geojs.io/v1/ip/country.json" 2>/dev/null | sed -n 's/.*"country"[[:space:]]*:[[:space:]]*"\([A-Z][A-Z]\)".*/\1/p' | head -n1 || echo "")
[[ -z "$GEO_GEOJS" ]] && GEO_GEOJS="N/A"
GEO_IFCONFIG=$(curl -fsS4 --max-time 4 "https://ifconfig.co/country-iso" 2>/dev/null | grep -oE '^[A-Z]{2}$' || echo "N/A")
GEO_IPSB=$(curl -fsS4 --max-time 4 "https://api.ip.sb/geoip" 2>/dev/null | sed -n 's/.*"country_code"[[:space:]]*:[[:space:]]*"\([A-Z][A-Z]\)".*/\1/p' | head -n1 || echo "")
[[ -z "$GEO_IPSB" ]] && GEO_IPSB="N/A"
GEO_MYIP=$(curl -fsS4 --max-time 4 "https://api.myip.com/" 2>/dev/null | sed -n 's/.*"cc"[[:space:]]*:[[:space:]]*"\([A-Z][A-Z]\)".*/\1/p' | head -n1 || echo "")
[[ -z "$GEO_MYIP" ]] && GEO_MYIP="N/A"
GEO_2IP=$(curl -fsS4 --max-time 4 "https://api.2ip.io/${RAW_IP}" 2>/dev/null | sed -n 's/.*"code"[[:space:]]*:[[:space:]]*"\([A-Z][A-Z]\)".*/\1/p' | head -n1 || echo "")
[[ -z "$GEO_2IP" ]] && GEO_2IP="N/A"
GEO_RIPE=$(curl -fsS4 --max-time 4 "https://stat.ripe.net/data/maxmind-geo-lite/data.json?resource=${RAW_IP}" 2>/dev/null | sed -n 's/.*"country"[[:space:]]*:[[:space:]]*"\([A-Z][A-Z]\)".*/\1/p' | head -n1 || echo "")
[[ -z "$GEO_RIPE" ]] && GEO_RIPE="N/A"

DNSBL_HITS=0
DNSBL_CHECKED=0
if [[ -n "$REV_IP" ]] && need_cmd getent; then
  for bl in zen.spamhaus.org bl.spamcop.net b.barracudacentral.org cbl.abuseat.org dnsbl.sorbs.net dnsbl-1.uceprotect.net; do
    DNSBL_CHECKED=$((DNSBL_CHECKED + 1))
    getent ahostsv4 "${REV_IP}.${bl}" >/dev/null 2>&1 && DNSBL_HITS=$((DNSBL_HITS + 1))
  done
fi

fmt_cc() {
  local cc="$1"
  if [[ "$cc" == "N/A" || -z "$cc" ]]; then
    printf '%s%-4s%s' "$DIM" "N/A" "$NC"
  else
    printf '%s%-4s%s' "$GREEN" "$cc" "$NC"
  fi
}

DNSBL_BADGE=$( [[ "$DNSBL_HITS" -eq 0 ]] && echo "${GREEN}✓ 0/${DNSBL_CHECKED} clean${NC}" || echo "${YELLOW}▲ ${DNSBL_HITS}/${DNSBL_CHECKED}${NC}" )
log ""
log "${BOLD}[2/5] IP, ASN и 12 GeoIP-баз${NC}"
log " $(printf '%-16s : %s' 'IP / Location' "${CYAN}${IP_MASKED:-masked}${NC} | ${LOCATION} | ${GREEN}AS${SOURCE_ASN:-?}${NC} (${SOURCE_ORG:-n/a})")"
log " $(printf '%-16s : %s' 'IP Reputation' "Type: ${CYAN}${IP_TYPE}${NC} | DNSBL: ${DNSBL_BADGE}")"
log "${DIM}------------------------------------------------------------------------${NC}"
log "$(printf ' %-14s %s | %-14s %s | %-14s %s' 'ipinfo.io' "$(fmt_cc "$GEO_IPINFO")" 'ip-api.com' "$(fmt_cc "$GEO_IPAPICOM")" 'cloudflare' "$(fmt_cc "$GEO_CF")")"
log "$(printf ' %-14s %s | %-14s %s | %-14s %s' 'ipapi.co' "$(fmt_cc "$GEO_IPAPICO")" 'ipwho.is' "$(fmt_cc "$GEO_IPWHO")" 'country.is' "$(fmt_cc "$GEO_COUNTRYIS")")"
log "$(printf ' %-14s %s | %-14s %s | %-14s %s' 'geojs.io' "$(fmt_cc "$GEO_GEOJS")" 'ifconfig.co' "$(fmt_cc "$GEO_IFCONFIG")" 'api.ip.sb' "$(fmt_cc "$GEO_IPSB")")"
log "$(printf ' %-14s %s | %-14s %s | %-14s %s' 'api.myip.com' "$(fmt_cc "$GEO_MYIP")" '2ip.io' "$(fmt_cc "$GEO_2IP")" 'ripe-maxmind' "$(fmt_cc "$GEO_RIPE")")"

# ------------------------------------------------------------------------------
# 4. Пинги (unicast РФ + Мир) и скорость канала (параллельно с жёсткими таймаутами)
# ------------------------------------------------------------------------------
show_progress() {
  if [[ "$JSON_ONLY" -eq 0 && -t 2 ]]; then
    printf '\r\033[K%s %s%s' "$DIM" "$1" "$NC" >&2
  fi
}
clear_progress() {
  if [[ "$JSON_ONLY" -eq 0 && -t 2 ]]; then
    printf '\r\033[K' >&2
  fi
}

ping_host() {
  local target="$1"
  local port="${2:-443}"
  if need_cmd ping; then
    local val
    val=$(ping -4 -c 2 -W 1 -i 0.2 "$target" 2>/dev/null | awk -F'/' '/rtt|round-trip/ {printf "%d", $5}' || echo "")
    if [[ -n "$val" && "$val" =~ ^[0-9]+$ ]]; then
      echo "$val"
      return
    fi
  fi
  if need_cmd curl; then
    local ms
    ms=$(curl -4 -sS -o /dev/null --connect-timeout 2 --max-time 2 -w '%{time_connect}' "http://${target}:${port}" 2>/dev/null || echo "")
    if [[ -n "$ms" && "$ms" != "0.000000" && "$ms" != "0" ]]; then
      awk -v t="$ms" 'BEGIN {printf "%d", t*1000}'
      return
    fi
  fi
  echo "null"
}

show_progress "[3/5] Замер пингов (12 узлов РФ и Мир)..."
PING_TMP=$(mktemp -d)

(v=$(ping_host "spd-rudp.hostkey.ru" "5201"); [[ "$v" == "null" ]] && v=$(ping_host "selectel.ru" "443"); echo "$v" > "$PING_TMP/msk") &
(v=$(ping_host "st.spb.ertelecom.ru" "5201"); [[ "$v" == "null" ]] && v=$(ping_host "sprinthost.ru" "443"); echo "$v" > "$PING_TMP/spb") &
(ping_host "st.kzn.ertelecom.ru" "5201" > "$PING_TMP/kzn") &
(ping_host "st.ekat.ertelecom.ru" "5201" > "$PING_TMP/ekb") &
(ping_host "adman.com" "443" > "$PING_TMP/nsk") &
(ping_host "voronezh-speedtest.corbina.net" "5201" > "$PING_TMP/vrn") &
(ping_host "speedtest.fra1.de.leaseweb.net" "5201" > "$PING_TMP/fra") &
(ping_host "iperf-ams-nl.eranium.net" "5201" > "$PING_TMP/ams") &
(ping_host "iperf3.moji.fr" "5200" > "$PING_TMP/par") &
(ping_host "speedtest.nyc1.us.leaseweb.net" "5201" > "$PING_TMP/nyc") &
(ping_host "speedtest.sin1.sg.leaseweb.net" "5201" > "$PING_TMP/sgp") &
(ping_host "speedtest.tyo11.jp.leaseweb.net" "5201" > "$PING_TMP/tyo") &
wait || true

read_tmp_val() {
  local f="$PING_TMP/$1"
  if [[ -f "$f" ]]; then
    cat "$f"
  else
    echo "null"
  fi
}

PING_MSK=$(read_tmp_val "msk")
PING_SPB=$(read_tmp_val "spb")
PING_KZN=$(read_tmp_val "kzn")
PING_EKB=$(read_tmp_val "ekb")
PING_NSK=$(read_tmp_val "nsk")
PING_VRN=$(read_tmp_val "vrn")
PING_FRA=$(read_tmp_val "fra")
PING_AMS=$(read_tmp_val "ams")
PING_PAR=$(read_tmp_val "par")
PING_NYC=$(read_tmp_val "nyc")
PING_SGP=$(read_tmp_val "sgp")
PING_TYO=$(read_tmp_val "tyo")

RF_PING_MS="$PING_MSK"
RF_ACCESSIBLE="false"
[[ "$RF_PING_MS" != "null" || "$PING_SPB" != "null" || "$PING_NSK" != "null" ]] && RF_ACCESSIBLE="true"

show_progress "[3/5] Замер скорости канала CDN и iPerf3 РФ..."
NET_DOWN_MBPS="null"
if need_cmd curl; then
  BPS=$(curl -4 -sS -o /dev/null --connect-timeout 3 --max-time 7 -w '%{speed_download}' "https://speed.cloudflare.com/__down?bytes=25000000" 2>/dev/null || echo "0")
  MBPS=$(awk -v b="$BPS" 'BEGIN {printf "%d", (b*8)/1000000}')
  [[ -n "$MBPS" && "$MBPS" =~ ^[0-9]+$ && "$MBPS" -gt 0 ]] && NET_DOWN_MBPS="$MBPS"
fi

# Быстрый iPerf3 до российских серверов (itdoginfo/russian-iperf3-servers)
IPERF_RF_DOWN_MBPS="null"
IPERF_RF_UP_MBPS="null"
IPERF_MSK="—"; IPERF_SPB="—"; IPERF_NN="—"
IPERF_MSK_JSON="null"; IPERF_SPB_JSON="null"; IPERF_NN_JSON="null"

if ! need_cmd iperf3 && [[ "${EUID:-$(id -u)}" -eq 0 ]]; then
  show_progress "[3/5] Установка iperf3 (таймаут 20с)..."
  if need_cmd apt-get; then
    timeout 20 bash -c 'DEBIAN_FRONTEND=noninteractive apt-get update -qq -o Acquire::http::Timeout=5 >/dev/null 2>&1 && DEBIAN_FRONTEND=noninteractive apt-get install -y -qq -o Acquire::http::Timeout=5 -o DPkg::Lock::Timeout=2 iperf3 >/dev/null 2>&1' || true
  elif need_cmd dnf; then
    timeout 20 dnf install -y -q iperf3 >/dev/null 2>&1 || true
  elif need_cmd apk; then
    timeout 20 apk add --no-cache -q iperf3 >/dev/null 2>&1 || true
  fi
fi

test_ru_iperf_node() {
  local hosts="$1" port="" host="" found_host=""
  for h in $hosts; do
    for p in 5201 5202; do
      if timeout 3 iperf3 -4 -c "$h" -p "$p" --connect-timeout 2000 -t 1 >/dev/null 2>&1; then
        found_host="$h"; port="$p"; break 2
      fi
    done
  done
  [[ -z "$found_host" ]] && echo "null|null" && return
  local down_mbps="null" up_mbps="null" out_d out_u
  out_d=$(timeout 6 iperf3 -4 -c "$found_host" -p "$port" --connect-timeout 2000 -t 2 -P 4 -R 2>/dev/null || echo "")
  down_mbps=$(echo "$out_d" | awk '/\[SUM\].*receiver/ {for(i=1;i<=NF;i++) if($(i+1)=="Mbits/sec"){printf "%d",$i; exit} else if($(i+1)=="Gbits/sec"){printf "%d",$i*1000; exit}}' || echo "")
  [[ -z "$down_mbps" ]] && down_mbps=$(echo "$out_d" | awk '/receiver/ {for(i=1;i<=NF;i++) if($(i+1)=="Mbits/sec"){printf "%d",$i; exit} else if($(i+1)=="Gbits/sec"){printf "%d",$i*1000; exit}}' || echo "")
  out_u=$(timeout 6 iperf3 -4 -c "$found_host" -p "$port" --connect-timeout 2000 -t 2 -P 4 2>/dev/null || echo "")
  up_mbps=$(echo "$out_u" | awk '/\[SUM\].*sender/ {for(i=1;i<=NF;i++) if($(i+1)=="Mbits/sec"){printf "%d",$i; exit} else if($(i+1)=="Gbits/sec"){printf "%d",$i*1000; exit}}' || echo "")
  [[ -z "$up_mbps" ]] && up_mbps=$(echo "$out_u" | awk '/sender/ {for(i=1;i<=NF;i++) if($(i+1)=="Mbits/sec"){printf "%d",$i; exit} else if($(i+1)=="Gbits/sec"){printf "%d",$i*1000; exit}}' || echo "")
  [[ -z "$down_mbps" ]] && down_mbps="null"
  [[ -z "$up_mbps" ]] && up_mbps="null"
  echo "${down_mbps}|${up_mbps}"
}

if need_cmd iperf3 && need_cmd timeout; then
  show_progress "[3/5] Параллельный замер iPerf3 до РФ (МСК / СПб / Н.Новгород)..."
  (test_ru_iperf_node "spd-rudp.hostkey.ru st.tver.ertelecom.ru" > "$PING_TMP/ip_msk") &
  (test_ru_iperf_node "st.spb.ertelecom.ru st.yar.ertelecom.ru" > "$PING_TMP/ip_spb") &
  (test_ru_iperf_node "st.nn.ertelecom.ru speed-nn.vtt.net" > "$PING_TMP/ip_nn") &
  wait || true

  R_IP_MSK=$(read_tmp_val "ip_msk"); [[ "$R_IP_MSK" == "null" ]] && R_IP_MSK="null|null"
  R_IP_SPB=$(read_tmp_val "ip_spb"); [[ "$R_IP_SPB" == "null" ]] && R_IP_SPB="null|null"
  R_IP_NN=$(read_tmp_val "ip_nn"); [[ "$R_IP_NN" == "null" ]] && R_IP_NN="null|null"

  sum_d=0; cnt_d=0; sum_u=0; cnt_u=0
  for pair_var in "IPERF_MSK:IPERF_MSK_JSON:$R_IP_MSK" "IPERF_SPB:IPERF_SPB_JSON:$R_IP_SPB" "IPERF_NN:IPERF_NN_JSON:$R_IP_NN"; do
    IFS=':' read -r disp_v json_v raw_v <<< "$pair_var"
    d_v="${raw_v%%|*}"; u_v="${raw_v#*|}"
    if [[ "$d_v" != "null" || "$u_v" != "null" ]]; then
      printf -v "$disp_v" "↓ %s / ↑ %s Mbps" "${d_v/null/—}" "${u_v/null/—}"
      printf -v "$json_v" '{"down_mbps":%s,"up_mbps":%s}' "$d_v" "$u_v"
      [[ "$d_v" =~ ^[0-9]+$ ]] && { sum_d=$((sum_d + d_v)); cnt_d=$((cnt_d + 1)); }
      [[ "$u_v" =~ ^[0-9]+$ ]] && { sum_u=$((sum_u + u_v)); cnt_u=$((cnt_u + 1)); }
    fi
  done
  (( cnt_d > 0 )) && IPERF_RF_DOWN_MBPS=$((sum_d / cnt_d))
  (( cnt_u > 0 )) && IPERF_RF_UP_MBPS=$((sum_u / cnt_u))
fi

rm -rf "$PING_TMP" 2>/dev/null || true
clear_progress

fmt_ms_col() {
  local v="$1"
  if [[ "$v" == "null" || -z "$v" ]]; then
    printf '%s%s%s' "$DIM" "$(pad_r "—" 9)" "$NC"
  elif [[ "$v" -le 60 ]]; then
    printf '%s%s%s' "$GREEN" "$(pad_r "${v} ms" 9)" "$NC"
  elif [[ "$v" -le 140 ]]; then
    printf '%s%s%s' "$YELLOW" "$(pad_r "${v} ms" 9)" "$NC"
  else
    printf '%s%s%s' "$RED" "$(pad_r "${v} ms" 9)" "$NC"
  fi
}
pad_r() {
  local s="$1" w="$2"
  local len=${#s}
  local pad=$(( w > len ? w - len : 0 ))
  printf '%s%*s' "$s" "$pad" ""
}
ping_row() {
  local l1="$1" v1="$2" l2="$3" v2="$4"
  printf ' %s %s | %s %s' "$(pad_r "$l1" 21)" "$(fmt_ms_col "$v1")" "$(pad_r "$l2" 16)" "$(fmt_ms_col "$v2")"
}

log ""
log "${BOLD}[3/5] Скорость канала и пинг-карта (unicast + iPerf3 РФ)${NC}"
log " $(printf '%-16s : %s' 'Download (CDN)' "${GREEN}${NET_DOWN_MBPS} Mbps${NC}")"
if [[ "$IPERF_RF_DOWN_MBPS" != "null" || "$IPERF_RF_UP_MBPS" != "null" ]]; then
  log " $(printf '%-16s : %s' 'iPerf3 РФ (ср.)' "${GREEN}↓ ${IPERF_RF_DOWN_MBPS/null/—} Mbps${NC} / ${CYAN}↑ ${IPERF_RF_UP_MBPS/null/—} Mbps${NC}")"
  [[ "$IPERF_MSK" != "—" ]] && log " $(printf '%-16s : %s' '  Москва' "$IPERF_MSK")"
  [[ "$IPERF_SPB" != "—" ]] && log " $(printf '%-16s : %s' '  СПб' "$IPERF_SPB")"
  [[ "$IPERF_NN" != "—" ]] && log " $(printf '%-16s : %s' '  Н.Новгород' "$IPERF_NN")"
fi
log "${DIM}------------------------------------------------------------------------${NC}"
log " $(pad_r 'Узел (РФ)' 21) $(pad_r 'Latency' 9) | $(pad_r 'Узел (Мир)' 16) Latency"
log "${DIM}------------------------------------------------------------------------${NC}"
log "$(ping_row 'Москва (РФ)' "$PING_MSK" 'Франкфурт (DE)' "$PING_FRA")"
log "$(ping_row 'Санкт-Петербург (РФ)' "$PING_SPB" 'Амстердам (NL)' "$PING_AMS")"
log "$(ping_row 'Казань (РФ)' "$PING_KZN" 'Париж (FR)' "$PING_PAR")"
log "$(ping_row 'Екатеринбург (РФ)' "$PING_EKB" 'Нью-Йорк (US)' "$PING_NYC")"
log "$(ping_row 'Воронеж (РФ)' "$PING_VRN" 'Сингапур (SG)' "$PING_SGP")"
log "$(ping_row 'Новосибирск (РФ)' "$PING_NSK" 'Токио (JP)' "$PING_TYO")"

# ------------------------------------------------------------------------------
# 5. Проверка сервисов, AI и стримингов (remnawave/geocheck + curl fallback)
# ------------------------------------------------------------------------------
UA="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"

check_chatgpt() {
  local loc
  loc=$(curl -4 -sS --max-time 5 "https://chatgpt.com/cdn-cgi/trace" 2>/dev/null | awk -F= '/^loc=/ {print $2; exit}' || echo "")
  [[ -z "$loc" ]] && loc="$GEO_CF"
  if [[ "$loc" =~ ^(RU|BY|CN|IR|KP|SY|CU|HK)$ || "$loc" == "N/A" ]]; then
    echo "false|Блок (${loc})"
  else
    echo "true|${loc}"
  fi
}

check_cf_service() {
  local host="$1"
  local loc code
  loc=$(curl -4 -sS --max-time 4 "https://${host}/cdn-cgi/trace" 2>/dev/null | awk -F= '/^loc=/ {print $2; exit}' || echo "")
  code=$(curl -4 -sS -o /dev/null --max-time 5 -L -A "$UA" -w '%{http_code}' "https://${host}/" 2>/dev/null || echo "000")
  if [[ "$code" =~ ^(200|204|301|302|307|308)$ ]]; then
    echo "true|${loc:-$GEO_CF}"
  else
    echo "false|Блок (${code})"
  fi
}

check_youtube_premium() {
  local html region
  html=$(curl -4 -sSL --max-time 7 -H "Accept-Language: en" -b "CONSENT=YES+cb.20220301-11-p0.en+FX+700" "https://www.youtube.com/premium" 2>/dev/null || echo "")
  if echo "$html" | grep -q "Premium is not available in your country"; then
    echo "false|Блок (RU/огр.)"
    return
  fi
  region=$(echo "$html" | grep -oE '"countryCode":"[A-Z]{2}"' | head -n1 | sed -n 's/.*"\([A-Z][A-Z]\)"/\1/p' || echo "")
  if [[ -n "$region" ]]; then
    echo "true|${region}"
  elif echo "$html" | grep -q "ad-free"; then
    echo "true|${GEO_IPINFO}"
  else
    echo "false|Нет ответа"
  fi
}

check_netflix() {
  local t1 t2 r1 r2 region
  t1=$(curl -4 -sSL --max-time 7 -A "$UA" "https://www.netflix.com/title/81280792" 2>/dev/null || echo "")
  t2=$(curl -4 -sSL --max-time 7 -A "$UA" "https://www.netflix.com/title/70143836" 2>/dev/null || echo "")
  r1=$(echo "$t1" | grep -oE '"isPlayable":(true|false)' | head -n1 | cut -d: -f2 || echo "")
  r2=$(echo "$t2" | grep -oE '"isPlayable":(true|false)' | head -n1 | cut -d: -f2 || echo "")
  if [[ "$r2" == "true" ]]; then
    region=$(echo "$t2" | grep -oE '"requestCountry":\{"id":"[A-Z]{2}"' | head -n1 | sed -n 's/.*"\([A-Z][A-Z]\)"/\1/p' || echo "$GEO_IPINFO")
    echo "true|Full (${region:-$GEO_IPINFO})"
  elif [[ "$r1" == "false" || "$r1" == "true" ]]; then
    echo "true|Originals"
  else
    echo "false|Блок"
  fi
}

check_spotify() {
  local res region launched status
  res=$(curl -4 -sS --max-time 6 -X POST "https://spclient.wg.spotify.com/signup/public/v1/account" \
    -d "birth_day=11&birth_month=11&birth_year=2000&collect_personal_info=undefined&creation_flow=&creation_point=https%3A%2F%2Fwww.spotify.com%2Fhk-en%2F&displayname=TestUser&gender=male&iagree=1&key=a1e486e2729f46d6bb368d6b2bcda326&platform=www&referrer=&send-email=0&thirdpartyemail=0&identifier_token=AgE6YTvEzkReHNfJpO114514" \
    -H "Accept-Language: en" 2>/dev/null || echo "{}")
  region=$(echo "$res" | sed -n 's/.*"country"[[:space:]]*:[[:space:]]*"\([A-Z][A-Z]\)".*/\1/p' | head -n1 || echo "")
  launched=$(echo "$res" | sed -n 's/.*"is_country_launched"[[:space:]]*:[[:space:]]*\(true\|false\).*/\1/p' | head -n1 || echo "")
  status=$(echo "$res" | sed -n 's/.*"status"[[:space:]]*:[[:space:]]*\([0-9]*\).*/\1/p' | head -n1 || echo "")
  if [[ "$status" == "311" && "$launched" == "true" ]]; then
    echo "true|${region:-$GEO_IPINFO}"
  elif [[ "$status" == "320" || "$status" == "120" ]]; then
    echo "false|Блок (${region:-IP})"
  else
    echo "true|${region:-$GEO_IPINFO}"
  fi
}

check_google() {
  local hdr
  hdr=$(curl -4 -sSI --max-time 5 -A "$UA" "https://www.google.com/search?q=test" 2>/dev/null || echo "")
  if echo "$hdr" | grep -qi "sorry/index"; then
    echo "false|Капча"
  elif echo "$hdr" | grep -qE "^HTTP/[0-9.]+ (200|301|302)"; then
    echo "true|${GEO_IPINFO} (без капчи)"
  else
    echo "false|Блок"
  fi
}

check_bing() {
  local html reg
  html=$(curl -4 -sS --max-time 5 -A "$UA" "https://www.bing.com/search?q=curl" 2>/dev/null || echo "")
  if echo "$html" | grep -q "cn.bing.com"; then
    echo "true|CN"
    return
  fi
  reg=$(echo "$html" | sed -n 's/.*Region:"\([A-Z][A-Z]\)".*/\1/p' | head -n1 || echo "")
  [[ -z "$reg" ]] && reg="$GEO_IPINFO"
  echo "true|${reg}"
}

check_simple_svc() {
  local url="$1"
  local code
  code=$(curl -4 -sS -o /dev/null --max-time 5 -L -A "$UA" -w '%{http_code}' "$url" 2>/dev/null || echo "000")
  if [[ "$code" =~ ^(200|204|301|302|307|308)$ ]]; then
    echo "true|${GEO_IPINFO}"
  else
    echo "false|Блок (${code})"
  fi
}

R_CHATGPT=""
R_CLAUDE=""
R_GEMINI=""
R_DEEPSEEK=""
R_QWEN=""
R_KIMI=""
R_GLM=""
R_YOUTUBE=""
R_GOOGLE=""
R_NETFLIX=""
R_SPOTIFY=""
R_BING=""
R_TIKTOK=""
R_REDDIT=""
R_STEAM=""
R_TWITCH=""
GC_AI_JSON="[]"
GC_FINDINGS_JSON="[]"
GC_REP_JSON="null"
GC_USED=0

GC_TMP=$(mktemp /tmp/hg_geocheck.XXXXXX.json 2>/dev/null || echo "/tmp/hg_geocheck_$$.json")
trap 'rm -f "$GC_TMP"' EXIT

run_remnawave_geocheck() {
  local ok=0
  if need_cmd geocheck; then
    if need_cmd timeout; then
      timeout 45 geocheck --json --mask --quiet >"$GC_TMP" 2>/dev/null && ok=1 || ok=0
    else
      geocheck --json --mask --quiet >"$GC_TMP" 2>/dev/null && ok=1 || ok=0
    fi
  elif need_cmd curl; then
    if need_cmd timeout; then
      timeout 55 bash -c 'curl -fsSL https://geocheck.ing | GEOCHECK_RUNTIME=binary sh -s -- --json --mask --quiet' >"$GC_TMP" 2>/dev/null && ok=1 || ok=0
    else
      curl -fsSL https://geocheck.ing | GEOCHECK_RUNTIME=binary sh -s -- --json --mask --quiet >"$GC_TMP" 2>/dev/null && ok=1 || ok=0
    fi
  fi
  [[ "$ok" -eq 1 && -s "$GC_TMP" ]] && return 0 || return 1
}

if run_remnawave_geocheck && need_cmd python3; then
  LOC_CHATGPT=$(curl -4 -sS --max-time 3 "https://chatgpt.com/cdn-cgi/trace" 2>/dev/null | awk -F= '/^loc=/ {print $2; exit}' || echo "")
  LOC_CLAUDE=$(curl -4 -sS --max-time 3 "https://claude.ai/cdn-cgi/trace" 2>/dev/null | awk -F= '/^loc=/ {print $2; exit}' || echo "")
  while IFS='=' read -r k v; do
    case "$k" in
      R_CHATGPT) R_CHATGPT="$v" ;;
      R_CLAUDE) R_CLAUDE="$v" ;;
      R_GEMINI) R_GEMINI="$v" ;;
      R_DEEPSEEK) R_DEEPSEEK="$v" ;;
      R_QWEN) R_QWEN="$v" ;;
      R_KIMI) R_KIMI="$v" ;;
      R_GLM) R_GLM="$v" ;;
      R_YOUTUBE) R_YOUTUBE="$v" ;;
      R_GOOGLE) R_GOOGLE="$v" ;;
      R_NETFLIX) R_NETFLIX="$v" ;;
      R_SPOTIFY) R_SPOTIFY="$v" ;;
      R_BING) R_BING="$v" ;;
      R_TIKTOK) R_TIKTOK="$v" ;;
      R_REDDIT) R_REDDIT="$v" ;;
      R_STEAM) R_STEAM="$v" ;;
      R_TWITCH) R_TWITCH="$v" ;;
      GC_IP_TYPE) [[ -n "$v" ]] && IP_TYPE="$v" ;;
      GC_AI_JSON) GC_AI_JSON="$v" ;;
      GC_FINDINGS_JSON) GC_FINDINGS_JSON="$v" ;;
      GC_REP_JSON) GC_REP_JSON="$v" ;;
      GC_OK) [[ "$v" == "1" ]] && GC_USED=1 ;;
    esac
  done < <(python3 - "$GC_TMP" "$GEO_IPINFO" "$LOC_CHATGPT" "$LOC_CLAUDE" <<'PYEOF'
import json, sys

path, fallback_cc, loc_chatgpt, loc_claude = sys.argv[1], sys.argv[2], sys.argv[3].strip(), sys.argv[4].strip()
try:
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        data = json.load(f)
except Exception:
    sys.exit(0)

ai_list = data.get("ai_endpoints") or []
ai = {item.get("id"): item for item in ai_list if isinstance(item, dict) and item.get("id")}
svc_list = (data.get("geo") or {}).get("services") or []
svc = {item.get("id"): item for item in svc_list if isinstance(item, dict) and item.get("id")}

def svc_val(sid):
    v = (svc.get(sid) or {}).get("ipv4") or {}
    return str(v.get("value") or "").strip()

BLOCKED_WESTERN_AI = {"RU", "BY", "CN", "IR", "KP", "SY", "CU", "HK"}

def fmt_ai(aid, country_sid=None, fallback_loc=""):
    item = ai.get(aid)
    if not item:
        return ""
    state = str(item.get("state") or "").lower()
    rtt = item.get("rtt_ms")
    code = item.get("http_status")
    cc = (svc_val(country_sid) if country_sid else "") or str(item.get("country") or item.get("region") or "").strip() or fallback_loc
    if aid in ("openai", "anthropic", "gemini") and cc.upper() in BLOCKED_WESTERN_AI:
        return f"false|Блок ({cc.upper()})"
    if state == "reachable":
        rtt_s = f"{int(round(rtt))} мс" if isinstance(rtt, (int, float)) else "OK"
        label = f"{cc} · {rtt_s}" if cc else f"Доступен ({rtt_s})"
        return f"true|{label}"
    return f"false|Блок ({cc + ' · ' if cc else ''}{code or state or 'err'})"

def fmt_country_svc(sid, avail_sid=None):
    cc = svc_val(sid)
    if avail_sid:
        av = svc_val(avail_sid).lower()
        if av == "no":
            return f"false|Блок ({cc or fallback_cc})"
        if av == "yes":
            return f"true|{cc or fallback_cc}"
    if cc:
        return f"true|{cc}"
    return ""

g_cc = svc_val("google")
g_cap = svc_val("google_captcha").lower()
if g_cc:
    r_google = f"false|Капча ({g_cc})" if g_cap == "yes" else f"true|{g_cc} (без капчи)"
else:
    r_google = ""

rep = data.get("reputation")
ip_type = ""
if isinstance(rep, dict) and rep.get("type"):
    ip_type = str(rep["type"])

out = {
    "GC_OK": "1",
    "R_CHATGPT": fmt_ai("openai", "chatgpt", loc_chatgpt),
    "R_CLAUDE": fmt_ai("anthropic", None, loc_claude),
    "R_GEMINI": fmt_ai("gemini", "google"),
    "R_DEEPSEEK": fmt_ai("deepseek"),
    "R_QWEN": fmt_ai("qwen_intl"),
    "R_KIMI": fmt_ai("moonshot"),
    "R_GLM": fmt_ai("zhipu"),
    "R_YOUTUBE": fmt_country_svc("youtube", "youtube_premium"),
    "R_GOOGLE": r_google,
    "R_NETFLIX": fmt_country_svc("netflix"),
    "R_SPOTIFY": fmt_country_svc("spotify", "spotify_signup"),
    "R_BING": fmt_country_svc("bing"),
    "R_TIKTOK": fmt_country_svc("tiktok"),
    "R_REDDIT": fmt_country_svc("reddit", "reddit_guest"),
    "R_STEAM": fmt_country_svc("steam"),
    "R_TWITCH": fmt_country_svc("twitch"),
    "GC_IP_TYPE": ip_type,
    "GC_AI_JSON": json.dumps(ai_list, ensure_ascii=False, separators=(",", ":")),
    "GC_FINDINGS_JSON": json.dumps(data.get("findings") or [], ensure_ascii=False, separators=(",", ":")),
    "GC_REP_JSON": json.dumps(rep, ensure_ascii=False, separators=(",", ":")) if isinstance(rep, dict) else "null",
}
for k, v in out.items():
    v_clean = str(v).replace("\r", "").replace("\n", " ")
    print(f"{k}={v_clean}")
PYEOF
)
fi

# Fallback на curl-проверки для всего, что не пришло из remnawave/geocheck
[[ -z "$R_CHATGPT" ]] && R_CHATGPT=$(check_chatgpt)
[[ -z "$R_CLAUDE" ]] && R_CLAUDE=$(check_cf_service "claude.ai")
[[ -z "$R_GEMINI" ]] && {
  if [[ "$GEO_IPINFO" =~ ^(RU|BY|CN|IR|KP|SY|CU|HK)$ ]]; then
    R_GEMINI="false|Блок (${GEO_IPINFO})"
  else
    R_GEMINI=$(check_simple_svc "https://gemini.google.com/")
  fi
}
[[ -z "$R_YOUTUBE" ]] && R_YOUTUBE=$(check_youtube_premium)
[[ -z "$R_GOOGLE" ]] && R_GOOGLE=$(check_google)
[[ -z "$R_NETFLIX" ]] && R_NETFLIX=$(check_netflix)
[[ -z "$R_SPOTIFY" ]] && R_SPOTIFY=$(check_spotify)
[[ -z "$R_BING" ]] && R_BING=$(check_bing)
[[ -z "$R_TIKTOK" ]] && R_TIKTOK=$(check_simple_svc "https://www.tiktok.com/")
[[ -z "$R_REDDIT" ]] && R_REDDIT=$(check_simple_svc "https://www.reddit.com/")
[[ -z "$R_STEAM" ]] && R_STEAM=$(check_simple_svc "https://store.steampowered.com/")
[[ -z "$R_TWITCH" ]] && R_TWITCH=$(check_simple_svc "https://www.twitch.tv/")

print_svc_row() {
  local label="$1" raw="$2"
  local avail="${raw%%|*}" reg="${raw#*|}"
  if [[ "$avail" == "true" ]]; then
    log " $(pad_r "$label" 21) : ${GREEN}✓ ${reg}${NC}"
  else
    log " $(pad_r "$label" 21) : ${RED}✗ ${reg}${NC}"
  fi
}

log ""
if [[ "$GC_USED" -eq 1 ]]; then
  log "${BOLD}[4/5] AI / Нейросети и сервисы (remnawave/geocheck)${NC}"
else
  log "${BOLD}[4/5] Доступность сервисов, AI и стримингов (fallback)${NC}"
fi
print_svc_row "OpenAI / ChatGPT" "$R_CHATGPT"
print_svc_row "Anthropic / Claude" "$R_CLAUDE"
print_svc_row "Google Gemini" "$R_GEMINI"
[[ -n "$R_DEEPSEEK" ]] && print_svc_row "DeepSeek" "$R_DEEPSEEK"
[[ -n "$R_QWEN" ]] && print_svc_row "Qwen (Intl)" "$R_QWEN"
[[ -n "$R_KIMI" ]] && print_svc_row "Kimi / Moonshot" "$R_KIMI"
[[ -n "$R_GLM" ]] && print_svc_row "Zhipu GLM" "$R_GLM"
log "${DIM}------------------------------------------------------------------------${NC}"
print_svc_row "YouTube Premium" "$R_YOUTUBE"
print_svc_row "Netflix" "$R_NETFLIX"
print_svc_row "Spotify" "$R_SPOTIFY"
print_svc_row "Google Search" "$R_GOOGLE"
print_svc_row "Bing Region" "$R_BING"
print_svc_row "TikTok" "$R_TIKTOK"
print_svc_row "Reddit" "$R_REDDIT"
print_svc_row "Steam" "$R_STEAM"
print_svc_row "Twitch" "$R_TWITCH"

# Проверка DPI / ТСПУ (по методике vernette/censorcheck)
DPI_DOMAINS=("youtube.com" "discord.com" "instagram.com" "x.com" "facebook.com" "rutracker.org" "api.telegram.org" "amnezia.org")
DPI_CLEAN=0
DPI_TOTAL=${#DPI_DOMAINS[@]}
DPI_BLOCKED=()
if need_cmd curl; then
  for d in "${DPI_DOMAINS[@]}"; do
    code=$(curl -4 -sS -o /dev/null --max-time 4 -A "$UA" -w '%{http_code}' "https://${d}" 2>/dev/null || echo "000")
    if [[ "$code" != "000" ]]; then
      DPI_CLEAN=$((DPI_CLEAN + 1))
    else
      DPI_BLOCKED+=("$d")
    fi
  done
fi
DPI_BLOCKED_CSV=$(IFS=,; echo "${DPI_BLOCKED[*]:-}")
if [[ "$DPI_CLEAN" -eq "$DPI_TOTAL" ]]; then
  log " $(pad_r 'DPI / ТСПУ' 21) : ${GREEN}✓ ${DPI_CLEAN}/${DPI_TOTAL} clean (без блокировок)${NC}"
else
  log " $(pad_r 'DPI / ТСПУ' 21) : ${RED}✗ ${DPI_CLEAN}/${DPI_TOTAL} clean (блок: ${DPI_BLOCKED_CSV})${NC}"
fi

svc_json() {
  local raw="$1"
  local avail="${raw%%|*}"
  local region
  region=$(printf "%s" "${raw#*|}" | tr -d '\000-\037"' | head -c 48)
  [[ "$avail" != "true" ]] && avail="false"
  printf '{"available":%s,"region":"%s"}' "$avail" "$region"
}

GEOCHECK_JSON=$(cat <<EOF
{
  "source": "$( [[ "$GC_USED" -eq 1 ]] && echo "remnawave/geocheck" || echo "curl-fallback" )",
  "ip_masked": "${IP_MASKED}",
  "ip_type": "${IP_TYPE}",
  "dnsbl_hits": ${DNSBL_HITS},
  "dnsbl_checked": ${DNSBL_CHECKED},
  "reputation": ${GC_REP_JSON},
  "findings": ${GC_FINDINGS_JSON},
  "ai_endpoints": ${GC_AI_JSON},
  "geoip_bases": {
    "ipinfo.io": "${GEO_IPINFO}",
    "ip-api.com": "${GEO_IPAPICOM}",
    "ipapi.co": "${GEO_IPAPICO}",
    "ipwho.is": "${GEO_IPWHO}",
    "cloudflare": "${GEO_CF}",
    "country.is": "${GEO_COUNTRYIS}",
    "geojs.io": "${GEO_GEOJS}",
    "ifconfig.co": "${GEO_IFCONFIG}",
    "api.ip.sb": "${GEO_IPSB}",
    "api.myip.com": "${GEO_MYIP}",
    "2ip.io": "${GEO_2IP}",
    "ripe-maxmind": "${GEO_RIPE}"
  },
  "services": {
    "chatgpt": $(svc_json "$R_CHATGPT"),
    "claude": $(svc_json "$R_CLAUDE"),
    "gemini": $(svc_json "$R_GEMINI"),
    "youtube": $(svc_json "$R_YOUTUBE"),
    "netflix": $(svc_json "$R_NETFLIX"),
    "spotify": $(svc_json "$R_SPOTIFY"),
    "google": $(svc_json "$R_GOOGLE"),
    "bing": $(svc_json "$R_BING"),
    "tiktok": $(svc_json "$R_TIKTOK"),
    "reddit": $(svc_json "$R_REDDIT"),
    "steam": $(svc_json "$R_STEAM"),
    "twitch": $(svc_json "$R_TWITCH")
  }
}
EOF
)

METRICS_JSON=$(cat <<EOF
{
  "tcp_cc": "${TCP_CC}",
  "qdisc": "${QDISC}",
  "uptime": "${UPTIME_STR}",
  "load_avg": "${LOAD_AVG}",
  "ipv6": ${IPV6_OK},
  "port25_open": ${PORT25_OPEN},
  "ip_type": "${IP_TYPE}",
  "dnsbl_hits": ${DNSBL_HITS},
  "dnsbl_checked": ${DNSBL_CHECKED},
  "cpu_sha256_mbs": ${CPU_SCORE_SINGLE},
  "iperf_rf": {
    "moscow": ${IPERF_MSK_JSON},
    "spb": ${IPERF_SPB_JSON},
    "nn": ${IPERF_NN_JSON}
  },
  "dpi": {
    "clean": ${DPI_CLEAN},
    "total": ${DPI_TOTAL},
    "blocked": "${DPI_BLOCKED_CSV}"
  },
  "rf_regions": {
    "moscow": ${PING_MSK},
    "spb": ${PING_SPB},
    "kazan": ${PING_KZN},
    "ekb": ${PING_EKB},
    "voronezh": ${PING_VRN},
    "nsk": ${PING_NSK}
  },
  "pings": {
    "moscow": ${PING_MSK},
    "spb": ${PING_SPB},
    "ekb": ${PING_EKB},
    "nsk": ${PING_NSK},
    "frankfurt": ${PING_FRA},
    "amsterdam": ${PING_AMS},
    "paris": ${PING_PAR},
    "newyork": ${PING_NYC},
    "singapore": ${PING_SGP},
    "tokyo": ${PING_TYO}
  }
}
EOF
)

# ------------------------------------------------------------------------------
# 6. Отправка отчёта
# ------------------------------------------------------------------------------
HOSTER_NAME=""
if [[ "$NO_UPLOAD" -eq 0 && "$JSON_ONLY" -eq 0 && -z "$HOSTER_SLUG" && -r /dev/tty ]]; then
  printf "\n%b[5/5] Укажите хостера (Enter — автоопределение по ASN AS%s):%b " "$BOLD" "${SOURCE_ASN:-?}" "$NC" >/dev/tty
  read -r HOSTER_ANS </dev/tty || HOSTER_ANS=""
  HOSTER_NAME="${HOSTER_ANS}"
  HOSTER_SLUG="${HOSTER_ANS}"
fi

IS_PUBLIC="true"
if [[ "$NO_UPLOAD" -eq 0 && "$JSON_ONLY" -eq 0 ]]; then
  if [[ "$VISIBILITY_MODE" == "private" ]]; then
    IS_PUBLIC="false"
  elif [[ "$VISIBILITY_MODE" == "ask" && -r /dev/tty ]]; then
    printf "%bСделать отчёт публичным в каталоге HosterGuide?%b [Y/n]: " "$BOLD" "$NC" >/dev/tty
    read -r PUB_ANS </dev/tty || PUB_ANS="y"
    case "${PUB_ANS,,}" in
      n|no|н|нет) IS_PUBLIC="false" ;;
      *) IS_PUBLIC="true" ;;
    esac
  fi
fi

json_str() {
  local s="${1:-}"
  s=${s//\\/\\\\}
  s=${s//\"/\\\"}
  s=${s//$'\r'/}
  s=${s//$'\n'/\\n}
  printf '"%s"' "$s"
}

PAYLOAD=$(cat <<EOF
{
  "token": $( [[ -n "$TOKEN" ]] && json_str "$TOKEN" || echo "null" ),
  "is_public": ${IS_PUBLIC},
  "hw_fingerprint": $( [[ -n "$HW_FINGERPRINT" ]] && json_str "$HW_FINGERPRINT" || echo "null" ),
  "hoster_slug": $( [[ -n "$HOSTER_SLUG" ]] && json_str "$HOSTER_SLUG" || echo "null" ),
  "hoster_name": $( [[ -n "$HOSTER_NAME" ]] && json_str "$HOSTER_NAME" || echo "null" ),
  "plan_name": $( [[ -n "$PLAN_NAME" ]] && json_str "$PLAN_NAME" || echo "null" ),
  "location": $(json_str "$LOCATION"),
  "ip_masked": $( [[ -n "$IP_MASKED" ]] && json_str "$IP_MASKED" || echo "null" ),
  "source_asn": ${SOURCE_ASN:-null},
  "source_org": $(json_str "$SOURCE_ORG"),
  "virtualization": $(json_str "$VIRT"),
  "os_name": $(json_str "$OS_NAME"),
  "kernel_version": $(json_str "$KERNEL_VERSION"),
  "disk_model": $(json_str "$DISK_MODEL"),
  "dmi_vendor": $(json_str "$DMI_VENDOR"),
  "cpu_model": $(json_str "$CPU_MODEL"),
  "cpu_cores": ${CPU_CORES:-1},
  "cpu_steal_pct": ${CPU_STEAL_PCT:-0.0},
  "ram_mb": ${RAM_MB:-0},
  "geekbench_single": ${CPU_SCORE_SINGLE},
  "disk_read_mbs": ${DISK_READ_MBS:-0},
  "net_down_mbps": ${NET_DOWN_MBPS},
  "iperf_rf_down_mbps": ${IPERF_RF_DOWN_MBPS},
  "iperf_rf_up_mbps": ${IPERF_RF_UP_MBPS},
  "rf_ping_ms": ${RF_PING_MS},
  "rf_accessible": ${RF_ACCESSIBLE},
  "geocheck": ${GEOCHECK_JSON},
  "metrics": ${METRICS_JSON},
  "terminal_log": $(json_str "$TERM_LOG")
}
EOF
)

if [[ "$JSON_ONLY" -eq 1 ]]; then
  printf "%s\n" "$PAYLOAD"
  exit 0
fi

ELAPSED=$(( $(date +%s) - START_TS ))
log "${DIM}------------------------------------------------------------------------${NC}"
log " $(printf '%-16s : %s' 'Finished in' "${CYAN}${ELAPSED} sec${NC}")"
log " $(printf '%-16s : %s' 'Timestamp' "$(date -u '+%Y-%m-%d %H:%M:%S UTC')")"
if [[ "$NO_UPLOAD" -eq 1 ]]; then
  log "${GREEN}Готово (--no-upload). Данные на сервер не отправлялись.${NC}"
  exit 0
fi

log "Отправка обезличенного отчёта (IP: ${IP_MASKED:-masked}, публичный: ${IS_PUBLIC})..."
RESP=$(curl -sS -w "\n%{http_code}" -X POST "$API_ENDPOINT" \
  -H "Content-Type: application/json" \
  -d "$PAYLOAD" 2>/dev/null || printf "\n000")

HTTP_CODE=$(echo "$RESP" | tail -n1)
BODY=$(echo "$RESP" | sed '$d')

if [[ "$HTTP_CODE" == "201" || "$HTTP_CODE" == "200" ]]; then
  REPORT_URL=$(echo "$BODY" | sed -n 's/.*"report_url"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/p')
  SHORT_ID=$(echo "$BODY" | sed -n 's/.*"short_id"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/p')
  MATCHED=$(echo "$BODY" | sed -n 's/.*"hoster_matched"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/p')
  NOTE_MSG=$(echo "$BODY" | sed -n 's/.*"note"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/p')
  SCORE=$(echo "$BODY" | sed -n 's/.*"computed_score"[[:space:]]*:[[:space:]]*\([0-9.]*\).*/\1/p')
  log "${GREEN}${BOLD}Отчёт сохранён!${NC}"
  log "  Хостер:  ${BOLD}${MATCHED:-auto}${NC} | Балл: ${BOLD}${SCORE:-—}/100${NC}"
  [[ -n "$NOTE_MSG" ]] && log "  Прим.:   ${YELLOW}${NOTE_MSG}${NC}"
  log "  Отчёт:   ${BLUE}${REPORT_URL:-https://hosterguide.com}${NC}"
  [[ -n "$SHORT_ID" ]] && log "  Репост в ТГ: ${CYAN}https://t.me/hosterguide_app?start=repost_bench_${SHORT_ID}${NC}"
else
  log "${YELLOW}Не удалось отправить отчёт (HTTP ${HTTP_CODE}).${NC}"
  [[ -n "$BODY" ]] && log "${DIM}Ответ сервера: ${BODY}${NC}"
fi
log ""
