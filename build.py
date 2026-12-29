#!/usr/bin/env python3
"""يبني صفحات المتجر كـHTML ثابت من apps.json.

بيطلع نسختين من نفس المحتوى في نفس التشغيل:
  index.html و app/<id>.html   → النسخة اللي رندر بيقدمها (مسارات نسبية)
  index.xhtml و app/<id>.xhtml → نسخة jsDelivr (مسارات مطلقة على الـCDN)

النسختين بيتولّدوا من نفس المصدر في نفس الأمر، فمفيش فرصة إنهم يختلفوا.

Run: python3 build.py
"""
import html
import json
import os

ROOT = os.path.dirname(os.path.abspath(__file__))
CDN = "https://cdn.jsdelivr.net/gh/9nndr/apps-anir@main/"

CATS = [
    ("music", "موسيقى"),
    ("browser", "متصفحات"),
    ("photo", "صور"),
    ("tool", "أدوات"),
    ("media", "وسائط"),
]
MONTHS = ["يناير", "فبراير", "مارس", "أبريل", "مايو", "يونيو",
          "يوليو", "أغسطس", "سبتمبر", "أكتوبر", "نوفمبر", "ديسمبر"]

DL_ICON = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
           'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
           '<path d="M12 4v11"/><path d="M7.5 10.5 12 15l4.5-4.5"/><path d="M5 19h14"/></svg>')
BACK_ICON = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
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


def script(files_js, font_href, mode):
    """سكربت واحد صغير: تنقل، تحميل من غير رابط، تحميل الخط، وشيل بدائل no-JS."""
    return f"""<script>/*<![CDATA[*/
(function(){{
var F={files_js};
function killNs(){{
  var n=document.querySelectorAll('.ns');
  for(var i=0;i<n.length;i++){{ n[i].parentNode.removeChild(n[i]); }}
}}
killNs();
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
/*]]>*/</script>"""


def page(title, description, body, files, css, mode, page_prefix):
    """mode: html (رندر) أو xhtml (jsDelivr). page_prefix بادئة مسارات الأصول والصفحات."""
    ext = "xhtml" if mode == "xhtml" else "html"
    font_href = page_prefix + "fonts.css"
    body = body.replace("{EXT}", ext)
    files_js = json.dumps(files, ensure_ascii=False, separators=(",", ":"))
    head = (
        f'<meta charset="utf-8"{" /" if mode == "xhtml" else ""}>\n'
        f'<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover"{" /" if mode == "xhtml" else ""}>\n'
        f"<title>{esc(title)}</title>\n"
        f'<meta name="description" content="{esc(description)}"{" /" if mode == "xhtml" else ""}>\n'
        f'<meta name="theme-color" content="#f3efe6"{" /" if mode == "xhtml" else ""}>\n'
        f'<link rel="manifest" href="{page_prefix}manifest.webmanifest"{" /" if mode == "xhtml" else ""}>\n'
        f'<link rel="icon" href="{page_prefix}favicon.svg" type="image/svg+xml"{" /" if mode == "xhtml" else ""}>\n'
        f'<link rel="apple-touch-icon" href="{page_prefix}icon-192.png"{" /" if mode == "xhtml" else ""}>\n'
        f"<style>{css}{NS_CSS}</style>"
    )
    open_tag = ('<html xmlns="http://www.w3.org/1999/xhtml" lang="ar" dir="rtl">'
                if mode == "xhtml" else '<html lang="ar" dir="rtl">')
    xml_decl = '<?xml version="1.0" encoding="UTF-8"?>\n' if mode == "xhtml" else ""
    doctype = "<!DOCTYPE html>\n"
    return (f"{xml_decl}{doctype}{open_tag}\n<head>\n{head}\n</head>\n<body>\n"
            f'<div class="wrap">\n{body}\n</div>\n{script(files_js, font_href, mode)}\n</body>\n</html>\n')


def row(app, mode, page_prefix):
    ext = "xhtml" if mode == "xhtml" else "html"
    icon = page_prefix + app["icon"]
    close = " /" if mode == "xhtml" else ""
    fallback = (
        f'<div class="ns"><a href="{page_prefix}app/{esc(app["id"])}.{ext}">صفحة {esc(app["name"])}</a>'
        f'<a href="{esc(app["url"])}">تحميل {esc(app["name"])}</a></div>'
    )
    if mode == "html":
        fallback = f"<noscript>{fallback}</noscript>"
    return f"""  <div class="item">
    <button type="button" class="open" data-go="{page_prefix}app/{esc(app['id'])}.{ext}">
      <img class="icon" src="{icon}" width="56" height="56" alt="" loading="lazy" decoding="async"{close}>
      <span class="text"><span class="name">{esc(app['name'])}</span><span class="desc">{esc(app['desc'])}</span></span>
    </button>
    <button type="button" class="get" data-get="{esc(app['id'])}" aria-label="تحميل {esc(app['name'])}">{DL_ICON}</button>
  </div>
  {fallback}"""


def build():
    apps = json.load(open(os.path.join(ROOT, "apps.json"), encoding="utf-8"))
    css = open(os.path.join(ROOT, "assets/style.css"), encoding="utf-8").read().strip()
    files = {a["id"]: [a["url"], fname(a)] for a in apps}

    variants = [("html", ""), ("xhtml", CDN)]

    for mode, base in variants:
        ext = "xhtml" if mode == "xhtml" else "html"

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
            parts.extend(row(a, mode, base) for a in group)
            parts.append('</section>')
        parts.append('</main>')
        parts.append('<footer><span>تحميل مباشر من مستودعات جيت هاب</span>'
                     '<button type="button" class="contact" data-contact="1">تواصل</button></footer>')
        out = page("متجر أنير — تطبيقاتي",
                   "تطبيقات أندرويد من حسابي على جيت هاب.",
                   "\n".join(parts), files, css, mode, base)
        open(os.path.join(ROOT, "index." + ext), "w", encoding="utf-8").write(out)

        os.makedirs(os.path.join(ROOT, "app"), exist_ok=True)
        close = " /" if mode == "xhtml" else ""
        for a in apps:
            facts = ""
            if a.get("bullets"):
                items = "".join(f"<li>{esc(b)}</li>" for b in a["bullets"])
                facts = f'<h2 class="section-title">اللي فيه</h2><ul class="facts">{items}</ul>'
            req = (f'<div><span>يتطلب</span><span>أندرويد {esc(a["req"])}</span></div>'
                   if a.get("req") else "")
            ns = (f'<div class="ns"><a href="{esc(a["url"])}">تحميل APK ({esc(a["size"])})</a></div>')
            ns_block = f"<noscript>{ns}</noscript>" if mode == "html" else ns
            body = f"""<p class="backrow"><button type="button" class="back" data-go="{base}index.{ext}">{BACK_ICON} كل التطبيقات</button></p>
<div class="app-head">
  <img class="icon" src="{base}{esc(a['icon'])}" width="84" height="84" alt=""{close}>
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
{ns_block}
{facts}
<p class="note">بعد التحميل: افتح الملف، ولو أندرويد سأل، اسمح بالتثبيت من هذا المصدر. التطبيق بيتحدّث من نفس مستودعه على جيت هاب.</p>
<footer><span>تحميل مباشر من مستودع التطبيق على جيت هاب</span><button type="button" class="contact" data-contact="1">تواصل</button></footer>"""
            out = page(f"{a['name']} — متجر أنير", a["desc"], body,
                       {a["id"]: files[a["id"]]}, css, mode, base)
            open(os.path.join(ROOT, "app", f"{a['id']}.{ext}"), "w", encoding="utf-8").write(out)

    print("built html and xhtml for", len(apps), "apps")


if __name__ == "__main__":
    build()
