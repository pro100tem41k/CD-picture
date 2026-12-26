#!/bin/bash
# Помощник CD Risunok: даёт странице CD Risunok.html читать диск. Только чтение.
# macOS не пускает к приводу программу из папки «Документы», поэтому помощник
# копируется в ~/Library/Application Support/CD Risunok и запускается оттуда.
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
SRC="$HERE/pomoshnik"
DEST="$HOME/Library/Application Support/CD Risunok"
mkdir -p "$DEST"

/usr/bin/rsync -a --delete --exclude __pycache__ "$SRC/discprobe/" "$DEST/discprobe/"
cp "$SRC/server.py" "$SRC/LICENSE" "$SRC/AVTORY.txt" "$DEST/"
cp "$HERE/CD Risunok.html" "$DEST/index.html" 2>/dev/null || true

if [ ! -x "$DEST/discprobe-spt" ] || ! cmp -s "$SRC/discprobe-spt.c" "$DEST/discprobe-spt.c"; then
  echo "Собираю программу доступа к приводу (один раз)..."
  if ! command -v /usr/bin/clang >/dev/null || ! /usr/bin/xcode-select -p >/dev/null 2>&1; then
    echo "Нужны инструменты Xcode. Выполни в Терминале: xcode-select --install"; read -r -p "Enter, чтобы закрыть"; exit 1
  fi
  cp "$SRC/discprobe-spt.c" "$DEST/discprobe-spt.c"
  /usr/bin/clang -O2 -std=c11 -o "$DEST/discprobe-spt" "$DEST/discprobe-spt.c" \
    -framework IOKit -framework CoreFoundation -framework DiskArbitration
fi

PY=""
for c in /opt/homebrew/bin/python3.13 /opt/homebrew/bin/python3.12 /opt/homebrew/bin/python3.11 /opt/homebrew/bin/python3.10 \
         /usr/local/bin/python3.13 /usr/local/bin/python3.12 /usr/local/bin/python3.11 /usr/local/bin/python3.10 \
         /opt/homebrew/bin/python3 /usr/local/bin/python3 /usr/bin/python3; do
  if [ -x "$c" ] && "$c" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)' 2>/dev/null; then PY="$c"; break; fi
done
if [ -z "$PY" ]; then
  echo "Нужен Python 3.10 или новее (например: brew install python)."; read -r -p "Enter, чтобы закрыть"; exit 1
fi

echo "Страница с помощником: http://127.0.0.1:8743  (или просто открой CD Risunok.html)"
exec "$PY" -I "$DEST/server.py"
