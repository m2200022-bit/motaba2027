#!/usr/bin/env python3
"""Make the same index.html behave as a safe staging copy when served from /staging/.
In production nothing changes (IS_STAGING is false). usage: staging.py <dir>"""
import sys, re
p = sys.argv[1] + '/index.html'; s = open(p, encoding='utf8').read()
def once(old, new):
    global s
    assert s.count(old) == 1, (old[:70], s.count(old)); s = s.replace(old, new)
guard = r'''<script>/* النسخة التجريبية: نفس النظام لكن داخل المجلد /staging/ فقط — تعرض البيانات الحقيقية ولا تكتب فيها شيئاً */
window.IS_STAGING=/\/staging\//.test(location.pathname);
if(window.IS_STAGING&&window.FB){const no=async()=>{};FB.setDoc=no;FB.deleteDoc=no;if(FB.updateDoc)FB.updateDoc=no;FB.addDoc=async()=>({id:'stg'});
 FB.writeBatch=()=>{const b={set(){return b},update(){return b},delete(){return b},commit:no};return b};
 document.addEventListener('DOMContentLoaded',()=>{const d=document.createElement('div');d.id='stgBadge';d.textContent='نسخة تجريبية — للمعاينة فقط، التعديلات هنا لا تُحفظ';
  d.style.cssText='position:fixed;bottom:10px;left:50%;transform:translateX(-50%);z-index:99999;background:#B8913A;color:#fff;font:700 13px Cairo,sans-serif;padding:6px 16px;border-radius:20px;box-shadow:0 2px 8px #0003;pointer-events:none';
  document.body.appendChild(d);const st=document.createElement('style');st.textContent='@media print{#stgBadge{display:none!important}}';document.head.appendChild(st);document.title='[تجريبي] '+document.title})}
</script>
'''
m = re.search(r'<script src="assets/firebase\.js\?v=\w+"></script>\n', s); s = s[:m.end()] + guard + s[m.end():]
once('const KEY="dawah_plans_v4", SKEY="dawah_session_v4";',
     'const KEY=(window.IS_STAGING?"stg_":"")+"dawah_plans_v4", SKEY=(window.IS_STAGING?"stg_":"")+"dawah_session_v4";')
once('async function abWrite(dir,quiet){\n', 'async function abWrite(dir,quiet){\n  if(window.IS_STAGING)return; /* النسخة التجريبية لا تكتب في مجلد النسخ الاحتياطية */\n')
once("async function bkCheck(){\n", "async function bkCheck(){\n  if(window.IS_STAGING)return;\n")
open(p, 'w', encoding='utf8').write(s); print('staging switch added')
