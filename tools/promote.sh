#!/bin/sh
# نقل النسخة التجريبية المعتمدة إلى النظام الرسمي (بعد موافقة صاحب النظام فقط)
set -e
ROOT=$(cd "$(dirname "$0")/.." && pwd)
cp "$ROOT/staging/index.html" "$ROOT/index.html"
cp "$ROOT/staging/theme.css" "$ROOT/theme.css"
rm -rf "$ROOT/assets" && cp -r "$ROOT/staging/assets" "$ROOT/assets"
echo "تم النقل إلى الرسمي — راجع git diff ثم انشر"
