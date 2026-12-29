#!/usr/bin/env python3
"""يبني صفحات المتجر كـHTML ثابت من apps.json.

الملفات الناتجة: index.html و app/<id>.html
كل صفحة فيها CSS مضمّن، ومفيش أي طلب شبكة لازم الصفحة تتلوّن من غيره.
الخط بيتحمّل بعد الرسم عن طريق سكربت صغير، ولو مشي على شبكة بطيئة بيتخطاه.

Run: python3 build.py
"""
import html
import json
import os
import re

ROOT = os.path.dirname(os.path.abspath(__file__))
CATS = [
    ("music", "موسيقى"),
    ("browser", "متصفحات"),
    ("photo", "صور"),
    ("tool", "أدوات"),
    ("media", "وسائط"),
]
MONTHS = ["يناير", "فبراير", "مارس", "أبريل", "مايو", "يونيو",
          "يوليو", "أغسطس", "سبتمبر", "أكتوبر", "نوفمبر", "ديسمبر"]

DL_ICON = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
           'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
           '<path d="M12 4v11"/><path d="M7.5 10.5 12 15l4.5-4.5"/><path d="M5 19h14"/></svg>')
BACK_ICON = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
             'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
             '<path d="M9 6l6 6-6 6"/></svg>')

NS_CSS = """
.ns { display: flex; gap: 12px; flex-wrap: wrap; margin-top: 6px; }
.ns a { font-size: 13px; color: var(--accent); text-decoration: underline; }
"""


def esc(s):
    return html.escape(str(s), quote=True)


def date_ar(iso):
    p = str(iso).split("-")
    if len(p) != 3:
        return ""
    return f"{int(p[2])} {MONTHS[int(p[1]) - 1]} {p[0]}"


def fname(app):
    return app["url"].split("/")[-1] or (app["id"] + ".apk")


def page(title, description, body, font_href, files, css, prefix=""):
    files_js = json.dumps(files, ensure_ascii=False, separators=(",", ":"))
    script = f"""<script>
(function(){{
var F={files_js};
document.addEventListener('click',function(e){{
  var b=e.target.closest?e.target.closest('[data-go],[data-get],[data-contact]'):null;
  if(!b) return;
  e.preventDefault();
  var g=b.getAttribute('data-go');
  if(g){{location.href=g;return;}}
  var k=b.getAttribute('data-get');
  if(k&&F[k]){{
    var a=document.createElement('a');
    a.href=F[k][0];a.download=F[k][1];a.rel='noopener';a.style.display='none';
    document.body.appendChild(a);a.click();a.remove();
    return;
  }}
  if(b.hasAttribute('data-contact')) window.open('https://t.me/k9_9i','_blank','noopener');
}},false);
function font(){{
  try{{
    var c=navigator.connection;
    if(c&&c.saveData) return;
    if(c&&/2g/.test(c.effectiveType||'')) return;
    var l=document.createElement('link');l.rel='stylesheet';l.href='{font_href}';
    document.head.appendChild(l);
  }}catch(err){{}}
}}
setTimeout(font,900);
}})();
</script>"""
    return f"""<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
<meta name="theme-color" content="#f3efe6">
<link rel="manifest" href="{prefix}manifest.webmanifest">
<link rel="icon" href="{prefix}favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="{prefix}icon-192.png">
<style>{css}{NS_CSS}</style>
</head>
<body>
<div class="wrap">
{body}
</div>
{script}
</body>
</html>
"""


def row(app):
    icon = esc(app["icon"])
    return f"""  <div class="item">
    <button type="button" class="open" data-go="app/{esc(app['id'])}.html">
      <img class="icon" src="{icon}" width="56" height="56" alt="" loading="lazy" decoding="async">
      <span class="text"><span class="name">{esc(app['name'])}</span><span class="desc">{esc(app['desc'])}</span></span>
    </button>
    <button type="button" class="get" data-get="{esc(app['id'])}" aria-label="تحميل {esc(app['name'])}">{DL_ICON}</button>
  </div>
  <noscript><div class="ns"><a href="app/{esc(app['id'])}.html">صفحة {esc(app['name'])}</a><a href="{esc(app['url'])}">تحميل {esc(app['name'])}</a></div></noscript>"""


def build():
    apps = json.load(open(os.path.join(ROOT, "apps.json"), encoding="utf-8"))
    css = open(os.path.join(ROOT, "assets/style.css"), encoding="utf-8").read().strip()
    files = {a["id"]: [a["url"], fname(a)] for a in apps}

    # ---------- home ----------
    parts = ['<header class="masthead">',
             '<h1>متجر أنير</h1>',
             f'<p>{len(apps)} تطبيقات أندرويد، من حسابي على جيت هاب</p>',
             '<div class="rule"></div>',
             '</header>',
             '<main>']
    for cid, label in CATS:
        group = [a for a in apps if a["cat"] == cid]
        if not group:
            continue
        parts.append(f'<section class="group"><h2>{esc(label)}</h2>')
        parts.extend(row(a) for a in group)
        parts.append('</section>')
    parts.append('</main>')
    parts.append('<footer><span>تحميل مباشر من مستودعات جيت هاب</span>'
                 '<button type="button" class="contact" data-contact>تواصل</button></footer>')
    home = page("متجر أنير — تطبيقاتي",
                "تطبيقات أندرويد من حسابي على جيت هاب.",
                "\n".join(parts), "fonts.css", files, css, "")
    open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8").write(home)

    # ---------- one page per app ----------
    os.makedirs(os.path.join(ROOT, "app"), exist_ok=True)
    for a in apps:
        facts = ""
        if a.get("bullets"):
            items = "".join(f"<li>{esc(b)}</li>" for b in a["bullets"])
            facts = f'<h2 class="section-title">اللي فيه</h2><ul class="facts">{items}</ul>'
        req = (f'<div><span>يتطلب</span><span>أندرويد {esc(a["req"])}</span></div>'
               if a.get("req") else "")
        body = f"""<p class="backrow"><button type="button" class="back" data-go="../index.html">{BACK_ICON} كل التطبيقات</button></p>
<div class="app-head">
  <img class="icon" src="../{esc(a['icon'])}" width="84" height="84" alt="">
  <div>
    <h1>{esc(a['name'])}</h1>
    <p class="tag">{esc(date_ar(a['date']))} · <bdi dir="ltr">{esc(a['size'])}</bdi></p>
  </div>
</div>
<p class="lead">{esc(a['desc'])}</p>
<div class="meta">
  <div><span>الإصدار</span><span><bdi dir="ltr">{esc(a['ver'])}</bdi></span></div>
  <div><span>الحجم</span><span><bdi dir="ltr">{esc(a['size'])}</bdi></span></div>
  <div><span>آخر تحديث</span><span>{esc(date_ar(a['date']))}</span></div>
  {req}
</div>
<button type="button" class="download" data-get="{esc(a['id'])}">{DL_ICON} تحميل APK</button>
<noscript><div class="ns"><a href="{esc(a['url'])}">تحميل APK ({esc(a['size'])})</a></div></noscript>
{facts}
<p class="note">بعد التحميل: افتح الملف، ولو أندرويد سأل، اسمح بالتثبيت من هذا المصدر. التطبيق بيتحدّث من نفس مستودعه على جيت هاب.</p>
<footer><span>تحميل مباشر من مستودع التطبيق على جيت هاب</span><button type="button" class="contact" data-contact>تواصل</button></footer>"""
        out = page(f"{a['name']} — متجر أنير", a["desc"], body,
                   "../fonts.css", {a["id"]: files[a["id"]]}, css, "../")
        open(os.path.join(ROOT, "app", a["id"] + ".html"), "w", encoding="utf-8").write(out)

    print("built index.html and", len(apps), "app pages")


if __name__ == "__main__":
    build()
