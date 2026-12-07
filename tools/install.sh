#!/bin/sh
# install.sh -- pasang koleksi skill ini ke OpenCode. macOS, Linux, WSL, Git Bash.
#
# Tidak butuh Python untuk memasang. Untuk menyunting JSON, skrip ini memakai
# yang tersedia lebih dulu: python3 -> jq -> node. Kalau tidak ada satu pun,
# skrip mencetak cuplikan untuk ditempel manual.
#
# Pemakaian:
#   curl -fsSL https://<user>.github.io/<repo>/tools/install.sh | sh -s -- --url https://<user>.github.io/<repo>/skills/
#   sh tools/install.sh                       # sumber = skills/ di repo ini
#   sh tools/install.sh --project             # ./opencode.json
#   sh tools/install.sh --url https://.../skills/
#   sh tools/install.sh --print
#   sh tools/install.sh --remove
#   sh tools/install.sh --dry-run
#
# Catatan: skill-nya sendiri butuh Python 3.11+. Skrip ini memperingatkan
# bila Python tidak ditemukan, tetapi tetap bisa memasang.

set -eu

# Delegasi ke install.py bila Python tersedia: menu, deteksi pembaruan, dan
# perbaikan hanya ada di sana. Skrip ini tetap berdiri sendiri tanpa Python.
# Ditaruh sebelum parsing argumen supaya "$@" masih utuh.
if [ "${SKILLS_NO_DELEGATE:-}" != "1" ]; then
    SELF_DIR=""
    case "$0" in
        */*) SELF_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd) ;;
    esac
    if [ -n "$SELF_DIR" ] && [ -f "$SELF_DIR/install.py" ]; then
        if command -v python3 >/dev/null 2>&1; then
            SKILLS_NO_DELEGATE=1 exec python3 "$SELF_DIR/install.py" "$@"
        elif command -v python >/dev/null 2>&1; then
            SKILLS_NO_DELEGATE=1 exec python "$SELF_DIR/install.py" "$@"
        fi
    fi
fi

URL=""
SOURCE=""
CONFIG=""
PROJECT=0
REMOVE=0
PRINT_ONLY=0
DRY_RUN=0

while [ $# -gt 0 ]; do
    case "$1" in
        --url)      URL="${2:-}"; shift 2 ;;
        --source)   SOURCE="${2:-}"; shift 2 ;;
        --config)   CONFIG="${2:-}"; shift 2 ;;
        --project)  PROJECT=1; shift ;;
        --remove)   REMOVE=1; shift ;;
        --print)    PRINT_ONLY=1; shift ;;
        --dry-run)  DRY_RUN=1; shift ;;
        -h|--help)  sed -n '2,20p' "$0" 2>/dev/null || true; exit 0 ;;
        *) echo "! argumen tidak dikenal: $1" >&2; exit 2 ;;
    esac
done

say()  { printf '%-9s: %s\n' "$1" "$2"; }
det()  { printf '%-9s  %s\n' "" "$1"; }

refuse() {
    printf '\nDITOLAK: %s\n' "$1" >&2
    printf '\nTambahkan manual ke %s:\n\n' "${CONFIG:-opencode.json}" >&2
    printf '{\n  "skills": [\n    "%s"\n  ]\n}\n' "$ENTRY" >&2
    exit 2
}

have() { command -v "$1" >/dev/null 2>&1; }

# Uji/debug: paksa backend tertentu, mis. SKILLS_JSON_ENGINE=node
FORCE_ENGINE="${SKILLS_JSON_ENGINE:-}"
use_engine() {
    [ -z "$FORCE_ENGINE" ] || [ "$FORCE_ENGINE" = "$1" ]
}

# ---------------------------------------------------------------- sumber

if [ -n "$URL" ] && [ -n "$SOURCE" ]; then
    echo "! pilih salah satu: --url atau --source" >&2
    exit 2
fi

RAW="${URL:-$SOURCE}"

if [ -z "$RAW" ]; then
    # coba tebak dari lokasi berkas ini (gagal saat dipipe lewat stdin)
    SELF="$0"
    case "$SELF" in
        */*) BASEDIR=$(CDPATH= cd -- "$(dirname -- "$SELF")" && pwd) ;;
        *)   BASEDIR="" ;;
    esac
    if [ -n "$BASEDIR" ] && [ -d "$BASEDIR/../skills" ]; then
        RAW=$(CDPATH= cd -- "$BASEDIR/../skills" && pwd)
    fi
fi

if [ -z "$RAW" ]; then
    echo "! tidak tahu sumbernya. Sebutkan --url atau --source." >&2
    echo "  Contoh: sh install.sh --url https://<user>.github.io/<repo>/skills/" >&2
    exit 2
fi

# normalisasi: buang garis miring akhir, samakan pemisah path
case "$RAW" in
    http://*|https://*) ENTRY=$(printf '%s' "$RAW" | sed 's:/*$::') ;;
    *) ENTRY=$(printf '%s' "$RAW" | tr '\\' '/' | sed 's:/*$::') ;;
esac

# ---------------------------------------------------------------- verifikasi

say "sumber" "$ENTRY"

case "$ENTRY" in
    http://*|https://*)
        INDEX_URL="$ENTRY/index.json"
        if have curl; then
            BODY=$(curl -fsSL --max-time 15 "$INDEX_URL" 2>/dev/null) || BODY=""
        elif have wget; then
            BODY=$(wget -q -T 15 -O - "$INDEX_URL" 2>/dev/null) || BODY=""
        else
            BODY=""
            echo "! butuh curl atau wget untuk memeriksa katalog" >&2
        fi
        if [ -z "$BODY" ]; then
            echo "! tidak bisa mengambil $INDEX_URL" >&2
            exit 2
        fi
        COUNT=$(printf '%s' "$BODY" | grep -c '"name"' || true)
        det "katalog terbaca: $COUNT skill"
        ;;
    *)
        if [ ! -d "$ENTRY" ]; then
            echo "! folder tidak ada: $ENTRY" >&2
            exit 2
        fi
        FOUND=$(find "$ENTRY" -mindepth 2 -maxdepth 2 -name SKILL.md 2>/dev/null | wc -l | tr -d ' ')
        if [ "$FOUND" -eq 0 ]; then
            echo "! tidak ada <id>/SKILL.md di $ENTRY" >&2
            exit 2
        fi
        NAMES=$(cd "$ENTRY" && ls -d */ 2>/dev/null | sed 's:/$::' | head -8 | paste -sd', ' - || true)
        det "$FOUND skill: $NAMES"
        ;;
esac

if [ "$PRINT_ONLY" -eq 1 ]; then
    printf '\ntambahkan ke opencode.json:\n\n'
    printf '{\n  "skills": [\n    "%s"\n  ]\n}\n' "$ENTRY"
    exit 0
fi

# ---------------------------------------------------------------- config

if [ -n "$CONFIG" ]; then
    :
elif [ "$PROJECT" -eq 1 ]; then
    for c in ./opencode.json ./opencode.jsonc ./.opencode/opencode.json ./.opencode/opencode.jsonc; do
        if [ -f "$c" ]; then CONFIG="$c"; break; fi
    done
    CONFIG="${CONFIG:-./opencode.json}"
else
    BASES=""
    [ -n "${XDG_CONFIG_HOME:-}" ] && BASES="$XDG_CONFIG_HOME/opencode"
    BASES="$BASES
$HOME/.config/opencode"
    OLDIFS=$IFS; IFS='
'
    for b in $BASES; do
        for n in opencode.json opencode.jsonc; do
            if [ -f "$b/$n" ]; then CONFIG="$b/$n"; fi
            [ -n "$CONFIG" ] && break
        done
        [ -n "$CONFIG" ] && break
    done
    IFS=$OLDIFS
    if [ -z "$CONFIG" ]; then
        FIRST=$(printf '%s' "$BASES" | head -1)
        CONFIG="$FIRST/opencode.json"
    fi
fi

EXISTS=0
[ -f "$CONFIG" ] && EXISTS=1
if [ "$EXISTS" -eq 1 ]; then say "config" "$CONFIG"; else say "config" "$CONFIG  (akan dibuat)"; fi

# ---------------------------------------------------------------- sunting JSON

# $1 = mode (add|remove). Hasil: variabel ACTION.
edit_json() {
    MODE="$1"
    ACTION=""

    if use_engine python && { have python3 || have python; }; then
        PY=python3; have python3 || PY=python
        ACTION=$("$PY" - "$CONFIG" "$ENTRY" "$MODE" "$EXISTS" <<'PYEOF'
import json, sys
from pathlib import Path

cfg, entry, mode, exists = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4] == "1"
p = Path(cfg)

if not exists:
    data = {}
else:
    raw = p.read_text(encoding="utf-8-sig")
    try:
        data = json.loads(raw) if raw.strip() else {}
    except json.JSONDecodeError:
        print("REFUSE:komentar atau JSON tidak sah", end="")
        raise SystemExit(0)
    if not isinstance(data, dict):
        print("REFUSE:bukan objek JSON", end="")
        raise SystemExit(0)

cur = data.get("skills")
if mode == "remove":
    if not isinstance(cur, list):
        print("tidak ada entri skills", end=""); raise SystemExit(0)
    kept = [x for x in cur if str(x).strip().rstrip("/") != entry]
    if len(kept) == len(cur):
        print("entri tidak ditemukan", end=""); raise SystemExit(0)
    if kept: data["skills"] = kept
    else: data.pop("skills", None)
    action = "dicabut"
else:
    if cur is None:
        data["skills"] = [entry]; action = "ditambahkan (kunci baru)"
    elif not isinstance(cur, list):
        print("REFUSE:kunci skills bukan array", end=""); raise SystemExit(0)
    elif any(str(x).strip().rstrip("/") == entry for x in cur):
        print("sudah terpasang", end=""); raise SystemExit(0)
    else:
        data["skills"] = cur + [entry]; action = "ditambahkan ke array yang sudah ada"

if exists:
    import shutil, datetime
    stamp = datetime.datetime.now().strftime("%Y%m%dT%H%M%S")
    shutil.copy2(p, f"{p}.bak-{stamp}")

p.parent.mkdir(parents=True, exist_ok=True)
p.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(action, end="")
PYEOF
)
    elif use_engine jq && have jq; then
        if [ "$EXISTS" -eq 0 ]; then
            printf '{"skills":["%s"]}\n' "$ENTRY" > "$CONFIG"
            ACTION="ditambahkan (kunci baru)"
            return 0
        fi
        if ! jq -e . "$CONFIG" >/dev/null 2>&1; then
            refuse "$CONFIG memuat komentar atau JSON tidak sah"
        fi
        if [ "$MODE" = "remove" ]; then
            jq --arg e "$ENTRY" '
                if (.skills // []) | index($e) then
                    .skills |= map(select(. != $e)) |
                    if (.skills | length) == 0 then del(.skills) else . end
                else error("absent") end
            ' "$CONFIG" > "$CONFIG.tmp" 2>/dev/null || {
                rm -f "$CONFIG.tmp"; ACTION="entri tidak ditemukan"; return 0; }
            ACTION="dicabut"
        else
            jq --arg e "$ENTRY" '
                if (.skills // []) | index($e) then .
                else .skills = ((.skills // []) + [$e]) end
            ' "$CONFIG" > "$CONFIG.tmp" || { rm -f "$CONFIG.tmp"; refuse "jq gagal"; }
            if grep -q "\"$ENTRY\"" "$CONFIG" 2>/dev/null; then
                ACTION="sudah terpasang"
            else
                ACTION="ditambahkan"
            fi
        fi
        cp "$CONFIG" "$CONFIG.bak-$(date +%Y%m%dT%H%M%S)"
        mv "$CONFIG.tmp" "$CONFIG"
    elif use_engine node && have node; then
        ACTION=$(node - "$CONFIG" "$ENTRY" "$MODE" "$EXISTS" <<'JSEOF'
const fs = require('fs');
const [cfg, entry, mode, exists] = process.argv.slice(2);
let data = {};
if (exists === '1') {
  const raw = fs.readFileSync(cfg, 'utf8').replace(/^\uFEFF/, '');
  try { data = raw.trim() ? JSON.parse(raw) : {}; }
  catch (e) { process.stdout.write('REFUSE:komentar atau JSON tidak sah'); process.exit(0); }
}
const cur = data.skills;
if (mode === 'remove') {
  if (!Array.isArray(cur)) { process.stdout.write('tidak ada entri skills'); process.exit(0); }
  const kept = cur.filter(x => String(x).trim().replace(/\/+$/, '') !== entry);
  if (kept.length === cur.length) { process.stdout.write('entri tidak ditemukan'); process.exit(0); }
  if (kept.length) data.skills = kept; else delete data.skills;
  var action = 'dicabut';
} else {
  if (cur === undefined) { data.skills = [entry]; var action = 'ditambahkan (kunci baru)'; }
  else if (!Array.isArray(cur)) { process.stdout.write('REFUSE:kunci skills bukan array'); process.exit(0); }
  else if (cur.some(x => String(x).trim().replace(/\/+$/, '') === entry)) {
    process.stdout.write('sudah terpasang'); process.exit(0);
  } else { data.skills = cur.concat([entry]); var action = 'ditambahkan ke array yang sudah ada'; }
}
if (exists === '1') {
  const d = new Date().toISOString().replace(/[-:]/g, '').slice(0, 15);
  fs.copyFileSync(cfg, cfg + '.bak-' + d);
}
fs.writeFileSync(cfg, JSON.stringify(data, null, 2) + '\n', 'utf8');
process.stdout.write(action);
JSEOF
)
    else
        refuse "butuh python3, jq, atau node untuk menyunting JSON dengan aman"
    fi

    case "$ACTION" in
        REFUSE:*) refuse "$CONFIG memuat komentar atau JSON tidak sah" ;;
    esac
}

edit_json "$([ "$REMOVE" -eq 1 ] && echo remove || echo add)"

say "tindakan" "$ACTION"

if [ "$DRY_RUN" -eq 1 ]; then
    printf '\n(dry-run: tidak ada berkas ditulis)\n'
    exit 0
fi

case "$ACTION" in
    "sudah terpasang"|"entri tidak ditemukan"|"tidak ada entri skills")
        exit 0 ;;
esac

say "ditulis" "$CONFIG"

if ! have python3 && ! have python; then
    printf '\n'
    det "PERHATIAN: Python tidak ditemukan."
    det "Skill nulis-id butuh Python 3.11+ untuk menjalankan script-nya."
    det "Pasang Python dulu, atau skill hanya bisa dipakai sebagai panduan."
fi

printf '\nlangkah berikutnya:\n'
printf '  1. jalankan /reload di OpenCode (atau simpan ulang config)\n'
printf '  2. panggil skill dengan @<id>, mis. @nulis-id\n'
exit 0