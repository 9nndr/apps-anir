(function () {
  var CATS = [
    { id: "music", label: "موسيقى" },
    { id: "browser", label: "متصفحات" },
    { id: "photo", label: "صور" },
    { id: "tool", label: "أدوات" },
    { id: "media", label: "وسائط" }
  ];

  var MONTHS = [
    "يناير", "فبراير", "مارس", "أبريل", "مايو", "يونيو",
    "يوليو", "أغسطس", "سبتمبر", "أكتوبر", "نوفمبر", "ديسمبر"
  ];

  var TELEGRAM = "https://t.me/k9_9i";

  var DL_ICON = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 4v11"/><path d="M7.5 10.5 12 15l4.5-4.5"/><path d="M5 19h14"/></svg>';

  var BACK_ICON = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 6l6 6-6 6"/></svg>';

  function esc(s) {
    return String(s).replace(/[&<>"]/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c];
    });
  }

  function dateAr(iso) {
    var p = String(iso).split("-");
    if (p.length !== 3) return "";
    return Number(p[2]) + " " + MONTHS[Number(p[1]) - 1] + " " + p[0];
  }

  function byId(id) {
    for (var i = 0; i < window.APPS.length; i++) {
      if (window.APPS[i].id === id) return window.APPS[i];
    }
    return null;
  }

  // The file is fetched and saved without any link element staying in the page,
  // so nothing on the site can be long-pressed, previewed or copied as a URL.
  function saveFile(app) {
    var name = app.url.split("/").pop() || (app.id + ".apk");
    var a = document.createElement("a");
    a.href = app.url;
    a.download = name;
    a.rel = "noopener";
    a.style.display = "none";
    document.body.appendChild(a);
    a.click();
    a.remove();
  }

  function go(href) {
    location.href = href;
  }

  function wire(root) {
    root.addEventListener("click", function (e) {
      var el = e.target.closest ? e.target.closest("[data-act]") : null;
      if (!el) return;
      e.preventDefault();
      var act = el.getAttribute("data-act");
      if (act === "open") {
        go("app.html?id=" + encodeURIComponent(el.getAttribute("data-id")));
      } else if (act === "home") {
        go("index.html");
      } else if (act === "get") {
        var app = byId(el.getAttribute("data-id"));
        if (app) saveFile(app);
      } else if (act === "contact") {
        window.open(TELEGRAM, "_blank", "noopener");
      }
    });
  }

  function renderHome(root) {
    var html = "";
    CATS.forEach(function (cat) {
      var apps = window.APPS.filter(function (a) { return a.cat === cat.id; });
      if (!apps.length) return;
      html += '<section class="group"><h2>' + esc(cat.label) + "</h2>";
      apps.forEach(function (a) {
        html +=
          '<div class="item">' +
            '<button type="button" class="open" data-act="open" data-id="' + esc(a.id) + '">' +
              '<img class="icon" src="' + esc(a.icon) + '" width="56" height="56" alt="" loading="lazy">' +
              '<span class="text">' +
                '<span class="name">' + esc(a.name) + "</span>" +
                '<span class="desc">' + esc(a.desc) + "</span>" +
              "</span>" +
            "</button>" +
            '<button type="button" class="get" data-act="get" data-id="' + esc(a.id) + '" aria-label="تحميل ' + esc(a.name) + '">' + DL_ICON + "</button>" +
          "</div>";
      });
      html += "</section>";
    });
    root.innerHTML = html;
  }

  function renderApp(root) {
    var id = new URLSearchParams(location.search).get("id");
    var a = id ? byId(id) : null;

    if (!a) {
      document.title = "التطبيق مش موجود — متجر أنير";
      root.innerHTML =
        '<p class="backrow"><button type="button" class="back" data-act="home">' + BACK_ICON + " كل التطبيقات</button></p>" +
        '<p class="lead">مفيش تطبيق بالاسم ده.</p>';
      return;
    }

    document.title = a.name + " — متجر أنير";
    var facts = "";
    if (a.bullets && a.bullets.length) {
      facts = '<h2 class="section-title">اللي فيه</h2><ul class="facts">';
      a.bullets.forEach(function (b) { facts += "<li>" + esc(b) + "</li>"; });
      facts += "</ul>";
    }

    root.innerHTML =
      '<p class="backrow"><button type="button" class="back" data-act="home">' + BACK_ICON + " كل التطبيقات</button></p>" +
      '<div class="app-head enter">' +
        '<img class="icon" src="' + esc(a.icon) + '" width="84" height="84" alt="">' +
        "<div>" +
          "<h1>" + esc(a.name) + "</h1>" +
          '<p class="tag">' + esc(dateAr(a.date)) + " · <bdi dir=\"ltr\">" + esc(a.size) + "</bdi></p>" +
        "</div>" +
      "</div>" +
      '<p class="lead">' + esc(a.desc) + "</p>" +
      '<div class="meta">' +
        "<div><span>الإصدار</span><span><bdi dir=\"ltr\">" + esc(a.ver) + "</bdi></span></div>" +
        "<div><span>الحجم</span><span><bdi dir=\"ltr\">" + esc(a.size) + "</bdi></span></div>" +
        "<div><span>آخر تحديث</span><span>" + esc(dateAr(a.date)) + "</span></div>" +
        (a.req ? "<div><span>يتطلب</span><span>أندرويد " + esc(a.req) + "</span></div>" : "") +
      "</div>" +
      '<button type="button" class="download" data-act="get" data-id="' + esc(a.id) + '">' + DL_ICON + " تحميل APK</button>" +
      facts +
      '<p class="note">بعد التحميل: افتح الملف، ولو أندرويد سأل، اسمح بالتثبيت من هذا المصدر. التطبيق بيتحدّث من نفس مستودعه على جيت هاب.</p>';
  }

  function wireFooter() {
    var btns = document.querySelectorAll("[data-act='contact']");
    for (var i = 0; i < btns.length; i++) {
      btns[i].addEventListener("click", function (e) {
        e.preventDefault();
        window.open(TELEGRAM, "_blank", "noopener");
      });
    }
  }

  var root = document.getElementById("app-root");
  if (root) {
    wire(root);
    if (document.body.dataset.page === "app") renderApp(root);
    else renderHome(root);
    wireFooter();
  }
})();
