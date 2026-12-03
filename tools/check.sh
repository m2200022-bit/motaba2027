#!/bin/sh
# فحص آلي قبل النشر: يصوّر كل الصفحات والتقارير المطبوعة في النسخة الرسمية والنسخة التجريبية
# ببيانات اختبار محلية (لا يتصل بقاعدة البيانات) ثم يقارنهما بكسلاً بكسلاً.
# الاستعمال: sh tools/check.sh   (من جذر المستودع؛ يتطلب node + playwright و python3 + Pillow + pdftoppm)
set -e
ROOT=$(cd "$(dirname "$0")/.." && pwd); T=${TMPDIR:-/tmp}/motaba-check; rm -rf "$T"; mkdir -p "$T"
(cd "$ROOT" && python3 -m http.server 8781 >/dev/null 2>&1 & echo $! > "$T/pid")
sleep 1
node "$ROOT/tools/vr.js" http://localhost:8781/ "$T/prod"
node "$ROOT/tools/vr.js" http://localhost:8781/staging/ "$T/staging"
kill "$(cat "$T/pid")" 2>/dev/null || true
python3 "$ROOT/tools/cmp.py" "$T/prod" "$T/staging" "$T/diff" && echo "لا فرق بين التجريبية والرسمية" || echo "الفروق أعلاه (صور الفرق في $T/diff) — يجب أن تكون هي التعديلات المقصودة فقط"
