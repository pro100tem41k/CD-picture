"""Собирает «CD Risunok UI.html» из «CD Risunok.html»: та же программа (все id те же), новое оформление.
Запуск: python3 make_ui.py  (из любой папки; пути относительно папки проекта)."""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC = os.path.join(ROOT, "CD Risunok.html")
OUT = os.path.join(ROOT, "CD Risunok UI.html")
s = open(SRC, encoding="utf-8").read()


def cut(a, b):
    i = s.index(a)
    j = s.index(b, i)
    return s[i:j]


view_inner = cut('<div class="vm"', '</div>\n<div>\n<h1>')
music = cut('<section><h2>Музыка</h2>', '\n\n<section><h2>Место на диске</h2>')
bar = cut('<div class="bar" id="bar">', '\n<label class="f"><span>Картинка от</span>')
spacec = cut('<label class="f"><span>Картинка от</span>', '</section>\n\n<section><h2>Рисунок</h2>')
g_text = cut('<label class="f"><span>Текст сверху</span>', '\n<h3>Сюжет</h3>')
g_scene = cut('<label class="f"><span>Узор</span>', '\n<h3>Картинка или фото</h3>')
g_photo = cut('<div class="row"><button id="bImg">', '\n<h3>Общее</h3>')
g_common = cut('<label class="f"><span>Повернуть всё</span>', '\n<h3>Оттенки и вид</h3>')
g_tones = cut('<label class="f"><span>Шаблон оттенков</span>', '</section>\n\n<section><h2>Диск в приводе</h2>')
reader = cut('<section><h2>Диск в приводе</h2>', '\n\n<section><h2>Болванка</h2>')
blank = cut('<section><h2>Болванка</h2>', '\n\n<section><h2>Готовый образ</h2>')
image = cut('<section><h2>Готовый образ</h2>', '\n\n<section><h2>Проект</h2>')
proj = cut('<section><h2>Проект</h2>', '</div>\n\n<div id="p1" hidden>')
p1 = cut('<div id="p1" hidden>', '\n</div></div></main>')
script = s[s.index("\n<script>\n", s.index("</div></div></main>")):]

# значки (Lucide-подобные, рисуются линией цвета текста)
def ic(d, size=18):
    return (f'<svg class="i" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            f'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{d}</svg>')

I = {
    "music": '<path d="M9 18V5l12-2v13"/><circle cx="6" cy="18" r="3"/><circle cx="18" cy="16" r="3"/>',
    "space": '<path d="M3 12h18"/><path d="M3 6h18"/><path d="M3 18h12"/>',
    "art": '<circle cx="13.5" cy="6.5" r="1.5"/><circle cx="17.5" cy="10.5" r="1.5"/><circle cx="8.5" cy="7.5" r="1.5"/><circle cx="6.5" cy="12.5" r="1.5"/><path d="M12 2a10 10 0 1 0 0 20c1 0 1.7-.8 1.7-1.7 0-.4-.2-.8-.4-1.1-.3-.3-.4-.7-.4-1.1 0-.9.8-1.7 1.7-1.7H16a6 6 0 0 0 6-6c0-4.4-4.5-8.4-10-8.4z"/>',
    "drive": '<circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="3"/>',
    "blank": '<path d="M12 2a10 10 0 1 0 10 10"/><path d="M12 8a4 4 0 1 0 4 4"/><path d="M22 2 12 12"/>',
    "burn": '<path d="M12 3v12"/><path d="m7 10 5 5 5-5"/><path d="M5 21h14"/>',
    "proj": '<path d="M19 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11l5 5v11a2 2 0 0 1-2 2z"/><path d="M17 21v-8H7v8"/><path d="M7 3v5h8"/>',
    "undo": '<path d="M9 14 4 9l5-5"/><path d="M4 9h10.5a5.5 5.5 0 0 1 0 11H11"/>',
    "redo": '<path d="m15 14 5-5-5-5"/><path d="M20 9H9.5a5.5 5.5 0 0 0 0 11H13"/>',
    "png": '<rect x="3" y="3" width="18" height="18" rx="2"/><circle cx="9" cy="9" r="2"/><path d="m21 15-3.1-3.1a2 2 0 0 0-2.8 0L6 21"/>',
    "full": '<path d="M8 3H5a2 2 0 0 0-2 2v3"/><path d="M21 8V5a2 2 0 0 0-2-2h-3"/><path d="M3 16v3a2 2 0 0 0 2 2h3"/><path d="M16 21h3a2 2 0 0 0 2-2v-3"/>',
    "info": '<circle cx="12" cy="12" r="10"/><path d="M12 16v-4"/><path d="M12 8h.01"/>',
    "gear": '<path d="M12 15a3 3 0 1 0 0-6 3 3 0 0 0 0 6z"/><path d="M19.4 15a1.7 1.7 0 0 0 .3 1.8l.1.1a2 2 0 1 1-2.8 2.8l-.1-.1a1.7 1.7 0 0 0-1.8-.3 1.7 1.7 0 0 0-1 1.5V21a2 2 0 1 1-4 0v-.1a1.7 1.7 0 0 0-1.1-1.5 1.7 1.7 0 0 0-1.8.3l-.1.1a2 2 0 1 1-2.8-2.8l.1-.1a1.7 1.7 0 0 0 .3-1.8 1.7 1.7 0 0 0-1.5-1H3a2 2 0 1 1 0-4h.1a1.7 1.7 0 0 0 1.5-1.1 1.7 1.7 0 0 0-.3-1.8l-.1-.1a2 2 0 1 1 2.8-2.8l.1.1a1.7 1.7 0 0 0 1.8.3H9a1.7 1.7 0 0 0 1-1.5V3a2 2 0 1 1 4 0v.1a1.7 1.7 0 0 0 1 1.5 1.7 1.7 0 0 0 1.8-.3l.1-.1a2 2 0 1 1 2.8 2.8l-.1.1a1.7 1.7 0 0 0-.3 1.8V9a1.7 1.7 0 0 0 1.5 1H21a2 2 0 1 1 0 4h-.1a1.7 1.7 0 0 0-1.5 1z"/>',
}


def head2(old, icon):
    return old.replace("<h2>", f'<h2>{ic(I[icon])}', 1)


music = head2(music, "music")
reader = head2(reader, "drive")
blank = head2(blank, "blank")
image = head2(image, "burn")
proj = head2(proj, "proj")

# ---------------------------------------------------------------- CSS
i_style = s.rfind("<style>", 0, s.index("</style></head><body><main>"))
CHEV = "url(\"data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='12' height='8' viewBox='0 0 12 8'%3E%3Cpath d='M1 1l5 5 5-5' fill='none' stroke='%23889' stroke-width='1.8' stroke-linecap='round'/%3E%3C/svg%3E\")"
css = """<style>
:root{--bg:#e9edee;--panel:rgba(250,252,252,.82);--card:#fff;--card2:#f4f7f7;--ink:#141c1b;--mut:#5f6c69;--line:#d9e0de;--line2:#e7ecea;
 --ac:#0d7a69;--ac2:#13a58d;--acInk:#fff;--acSoft:#dff1ec;--bad:#b3261e;--warn:#8a5a00;--ok:#14866d;
 --sh:0 1px 2px rgba(12,32,28,.05),0 8px 24px rgba(12,32,28,.07);--sh2:0 2px 6px rgba(12,32,28,.08),0 18px 50px rgba(12,32,28,.12);
 --stage:radial-gradient(120% 90% at 50% 35%,#ffffff 0%,#eef2f2 45%,#dfe5e5 100%)}
@media(prefers-color-scheme:dark){:root:not([data-theme=light]){--bg:#0d1211;--panel:rgba(20,27,26,.82);--card:#172020;--card2:#1c2626;--ink:#e6eeec;--mut:#98a6a3;--line:#2a3533;--line2:#222c2b;
 --ac:#46c4ad;--ac2:#6fd8c4;--acInk:#062019;--acSoft:#16342f;--bad:#ff8f84;--warn:#efc062;--ok:#5fd3b5;--sh:0 1px 2px rgba(0,0,0,.35);--sh2:0 10px 40px rgba(0,0,0,.45);
 --stage:radial-gradient(120% 90% at 50% 35%,#26302f 0%,#161d1c 55%,#0f1514 100%)}}
:root[data-theme=dark]{--bg:#0d1211;--panel:rgba(20,27,26,.82);--card:#172020;--card2:#1c2626;--ink:#e6eeec;--mut:#98a6a3;--line:#2a3533;--line2:#222c2b;
 --ac:#46c4ad;--ac2:#6fd8c4;--acInk:#062019;--acSoft:#16342f;--bad:#ff8f84;--warn:#efc062;--ok:#5fd3b5;--sh:0 1px 2px rgba(0,0,0,.35);--sh2:0 10px 40px rgba(0,0,0,.45);
 --stage:radial-gradient(120% 90% at 50% 35%,#26302f 0%,#161d1c 55%,#0f1514 100%)}
*{box-sizing:border-box}[hidden]{display:none!important}
html{scroll-behavior:smooth}body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.5 -apple-system,BlinkMacSystemFont,"SF Pro Text","Helvetica Neue",Arial,sans-serif;-webkit-font-smoothing:antialiased}
svg.i{flex:none;vertical-align:-3px}
/* верхняя панель */
.top{position:sticky;top:0;z-index:30;display:flex;align-items:center;gap:20px;padding:10px 24px;background:var(--panel);backdrop-filter:saturate(1.4) blur(14px);-webkit-backdrop-filter:saturate(1.4) blur(14px);border-bottom:1px solid var(--line)}
.brand{display:flex;align-items:center;gap:11px;white-space:nowrap}.logo{width:30px;height:30px;border-radius:50%;background:conic-gradient(from 200deg,#f6a,#6af,#6fd,#fd6,#f6a);position:relative;box-shadow:inset 0 0 0 1px rgba(0,0,0,.08)}
.logo::after{content:"";position:absolute;inset:11px;border-radius:50%;background:var(--bg);box-shadow:0 0 0 2px rgba(255,255,255,.6)}
.brand b{font-size:16px;letter-spacing:-.01em;display:block;line-height:1.15}.brand small{color:var(--mut);font-size:12px}
nav.steps{display:flex;gap:4px;flex-wrap:wrap;padding:4px;background:var(--card2);border:1px solid var(--line2);border-radius:999px}
nav.steps button{position:relative;border:0;background:none;padding:7px 14px 7px 8px;border-radius:999px;color:var(--mut);font-weight:550;display:flex;align-items:center;transition:background .15s,color .15s}
nav.steps button:hover{color:var(--ink)}nav.steps button[aria-current=step]{background:var(--card);color:var(--ink);box-shadow:var(--sh)}
.num{display:inline-grid;place-items:center;width:22px;height:22px;border-radius:50%;background:var(--line);color:var(--ink);font-size:12px;margin-right:8px;font-weight:700;transition:background .15s}
nav.steps button[aria-current=step] .num{background:var(--ac);color:var(--acInk)}
nav.steps button.ok .num{background:var(--ok);color:#fff}nav.steps button.ok .num::after{content:"✓"}nav.steps button.ok .num span{display:none}
nav.steps button .dot{position:absolute;top:5px;right:7px;width:7px;height:7px;border-radius:50%;background:var(--warn);display:none}nav.steps button.warn .dot{display:block}
.tools{margin-left:auto;display:flex;gap:6px;align-items:center}#saved{font-size:12.5px;color:var(--mut);min-width:96px;text-align:right}
.ib{width:38px;height:36px;padding:0;display:inline-grid;place-items:center}
/* раскладка */
main{display:grid;grid-template-columns:minmax(340px,1fr) minmax(400px,480px);gap:28px;max-width:1500px;margin:auto;padding:22px 24px}
.view{position:sticky;top:80px;align-self:start;min-width:0}
.stage{position:relative;background:var(--stage);border:1px solid var(--line);border-radius:22px;padding:18px 18px 12px;box-shadow:var(--sh2);text-align:center;overflow:hidden}
.stagebar{display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:6px;flex-wrap:wrap}
.stage canvas{width:100%;max-width:min(660px,calc(100vh - 300px));aspect-ratio:1;display:block;margin:4px auto 0;object-fit:contain;filter:drop-shadow(0 18px 26px rgba(0,0,0,.22))}
.stage:fullscreen{display:flex;flex-direction:column;justify-content:center;border-radius:0}.stage:fullscreen canvas{max-width:min(92vh,92vw)}
#cap{font-size:12.5px;color:var(--mut);margin:8px auto 2px;max-width:560px}
.spacebox{margin-top:12px;background:var(--card);border:1px solid var(--line);border-radius:16px;padding:12px 16px;box-shadow:var(--sh)}
/* карточки */
.stephead{display:flex;align-items:center;gap:12px;margin:4px 2px 14px}.stephead .big{display:grid;place-items:center;width:40px;height:40px;border-radius:12px;background:var(--acSoft);color:var(--ac);font-weight:800;font-size:18px}
.stephead h2{font-size:22px;margin:0;letter-spacing:-.015em}.stephead p{margin:0;color:var(--mut);font-size:13.5px}
section{background:var(--card);border:1px solid var(--line);border-radius:18px;padding:18px 20px 14px;margin-bottom:14px;box-shadow:var(--sh)}
h2{font-size:16px;margin:0 0 12px;display:flex;align-items:center;gap:9px;letter-spacing:-.01em}h2 svg.i{color:var(--ac)}
h3{font-size:12px;margin:18px 0 6px;color:var(--mut);text-transform:uppercase;letter-spacing:.06em}
p{margin:0 0 10px}.mut{color:var(--mut);font-size:13.5px}.bad{color:var(--bad)}.warn{color:var(--warn)}a{color:var(--ac)}
label.f{display:grid;grid-template-columns:132px 1fr 68px;gap:12px;align-items:center;margin:12px 0;font-size:14.5px}label.f>:nth-child(2):last-child{grid-column:2/4}
label.c{display:flex;gap:11px;align-items:center;margin:12px 0;font-size:14.5px;cursor:pointer}
input,select,button{font:inherit;color:inherit}
input[type=text],input[type=number],select{width:100%;min-width:0;padding:9px 11px;border:1px solid var(--line);border-radius:10px;background:var(--card2);transition:border-color .15s,box-shadow .15s}
select{appearance:none;-webkit-appearance:none;padding-right:32px;background-image:""" + CHEV + """;background-repeat:no-repeat;background-position:right 12px center;cursor:pointer}
input[type=text]:focus,input[type=number]:focus,select:focus{border-color:var(--ac);outline:none;box-shadow:0 0 0 4px var(--acSoft)}
/* ползунки */
input[type=range]{-webkit-appearance:none;appearance:none;width:100%;height:22px;background:none;cursor:pointer;--p:50%}
input[type=range]::-webkit-slider-runnable-track{height:6px;border-radius:6px;background:linear-gradient(90deg,var(--ac) 0 var(--p),var(--line) var(--p) 100%)}
input[type=range]::-webkit-slider-thumb{-webkit-appearance:none;width:20px;height:20px;border-radius:50%;background:#fff;border:0;margin-top:-7px;box-shadow:0 1px 3px rgba(0,0,0,.3),0 0 0 1px rgba(0,0,0,.06);transition:transform .1s}
input[type=range]:active::-webkit-slider-thumb{transform:scale(1.15)}
input[type=range]::-moz-range-track{height:6px;border-radius:6px;background:var(--line)}input[type=range]::-moz-range-progress{height:6px;border-radius:6px;background:var(--ac)}
input[type=range]::-moz-range-thumb{width:20px;height:20px;border-radius:50%;background:#fff;border:0;box-shadow:0 1px 3px rgba(0,0,0,.3)}
output{white-space:nowrap;font-variant-numeric:tabular-nums;text-align:right;font-size:13px;color:var(--mut);background:var(--card2);border-radius:7px;padding:2px 6px}
/* тумблеры вместо галочек */
input[type=checkbox]{-webkit-appearance:none;appearance:none;flex:none;width:38px;height:22px;border-radius:999px;background:var(--line);position:relative;cursor:pointer;transition:background .18s;margin:0}
input[type=checkbox]::after{content:"";position:absolute;top:2px;left:2px;width:18px;height:18px;border-radius:50%;background:#fff;box-shadow:0 1px 3px rgba(0,0,0,.25);transition:transform .18s}
input[type=checkbox]:checked{background:var(--ac)}input[type=checkbox]:checked::after{transform:translateX(16px)}
/* кнопки */
button{padding:9px 15px;border:1px solid var(--line);border-radius:11px;background:var(--card);cursor:pointer;font-weight:550;transition:border-color .15s,background .15s,transform .05s}
button:hover{border-color:var(--ac)}button:active{transform:translateY(1px)}
button.go{background:linear-gradient(180deg,var(--ac2),var(--ac));color:var(--acInk);border-color:transparent;box-shadow:0 2px 8px rgba(13,122,105,.25)}button.go:hover{filter:brightness(1.05)}
button:disabled{opacity:.42;cursor:default;transform:none}
:focus-visible{outline:2px solid var(--ac);outline-offset:2px}
.row{display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin:10px 0}
/* место */
.bar{display:flex;height:14px;border-radius:999px;overflow:hidden;margin:4px 0 10px;background:var(--card2);box-shadow:inset 0 0 0 1px var(--line2)}.bar i{display:block;transition:width .25s}
.k{display:flex;gap:16px;flex-wrap:wrap;font-size:13px;color:var(--mut)}.k b{display:inline-block;width:10px;height:10px;border-radius:50%;margin-right:6px;vertical-align:0}
.m{background:#5b84c4}.g{background:repeating-linear-gradient(45deg,var(--line) 0 3px,transparent 3px 6px)}.p{background:var(--ac)}
.drop{border:2px dashed var(--line);border-radius:16px;padding:26px 18px;text-align:center;background:var(--card2);transition:border-color .15s,background .15s}.drop.on{border-color:var(--ac);background:var(--acSoft)}
.drop p{font-weight:600;margin-bottom:12px}
details{border-top:1px solid var(--line2);padding:10px 0 2px;margin-top:6px}summary{cursor:pointer;color:var(--mut);font-weight:550}
.al{display:grid;grid-template-columns:1fr auto auto;gap:8px;align-items:center;margin-top:12px}.al+ol{margin:6px 0 0;padding-left:30px;font-size:13px;color:var(--mut);max-height:160px;overflow:auto}
code{display:block;background:var(--card2);border:1px solid var(--line);border-radius:10px;padding:10px;font:13px/1.45 ui-monospace,Menlo,monospace;overflow-wrap:anywhere;user-select:all;margin:6px 0}
progress{width:100%;accent-color:var(--ac);height:8px}ol.s{padding-left:20px;margin:6px 0}ol.s li{margin:6px 0}
.b6{display:grid;grid-template-columns:repeat(3,1fr);gap:8px}.b6 label{font-size:13px;color:var(--mut)}
.vm{display:inline-flex;padding:3px;gap:2px;border-radius:12px;background:var(--card2);border:1px solid var(--line2);max-width:100%}
.vm button{border:0;border-radius:9px;padding:6px 12px;font-size:13.5px;background:none;color:var(--mut)}.vm button[aria-pressed=true]{background:var(--card);color:var(--ink);box-shadow:var(--sh)}
.qa{display:flex;gap:6px}.qa button{width:36px;height:34px;padding:0;display:inline-grid;place-items:center;border-radius:10px}
#gl{touch-action:none;cursor:grab}#gl.drag{cursor:grabbing}#glBar{justify-content:center;margin:6px 0 0}
dl.kv{display:grid;grid-template-columns:max-content 1fr;gap:5px 16px;margin:8px 0;font-size:14px}dl.kv dt{color:var(--mut)}dl.kv dd{margin:0;font-variant-numeric:tabular-nums;overflow-wrap:anywhere}
.sub{display:flex;gap:2px;flex-wrap:wrap;padding:3px;margin:-4px 0 8px;background:var(--card2);border:1px solid var(--line2);border-radius:12px}
.sub button{border:0;border-radius:9px;padding:6px 12px;font-size:13.5px;background:none;color:var(--mut);flex:1 1 auto}.sub button[aria-selected=true]{background:var(--card);color:var(--ink);box-shadow:var(--sh)}
.step,.grp,#p1{animation:in .22s ease-out}@keyframes in{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:none}}
@media(prefers-reduced-motion:reduce){.step,.grp,#p1{animation:none}html{scroll-behavior:auto}}
.foot{display:flex;justify-content:space-between;gap:8px;margin:8px 0 34px}
dialog{border:1px solid var(--line);border-radius:20px;background:var(--card);color:var(--ink);max-width:580px;padding:24px 26px;box-shadow:var(--sh2)}dialog::backdrop{background:rgba(5,15,12,.45);backdrop-filter:blur(3px)}dialog ul{padding-left:18px;font-size:14px}dialog li{margin:6px 0}
@media(min-width:961px){body{height:100vh;overflow:hidden;display:flex;flex-direction:column}
 main{flex:1;min-height:0;width:100%;overflow:hidden;padding-bottom:16px}
 .view{position:static;height:100%;display:flex;flex-direction:column;min-height:0}
 .stage{flex:1;min-height:0;display:flex;flex-direction:column}
 .cvwrap{flex:1;min-height:0;position:relative}
 .stage canvas{position:absolute;inset:0;margin:auto;width:auto;height:auto;max-width:100%;max-height:100%}
 .panel{height:100%;overflow-y:auto;overscroll-behavior:contain;padding:0 8px 0 2px;scrollbar-gutter:stable}
 .foot{margin-bottom:12px}}
@media(max-width:960px){main{grid-template-columns:minmax(0,1fr);padding:14px;gap:16px}.view{position:static}label.f{grid-template-columns:104px 1fr 64px}.top{padding:10px 14px;gap:10px}.tools{margin-left:0}.brand small{display:none}nav.steps{order:3;width:100%}}
</style>"""

top = f'''<header class="top"><div class="brand"><span class="logo" aria-hidden="true"></span><div><b>Рисунок на CD</b><small>MP3-диск с картинкой на рабочей стороне</small></div></div>
<nav class="steps" aria-label="Шаги"><button data-step="1" aria-current="step"><span class="num"><span>1</span></span>Музыка<i class="dot"></i></button><button data-step="2"><span class="num"><span>2</span></span>Рисунок<i class="dot"></i></button><button data-step="3"><span class="num"><span>3</span></span>Болванка<i class="dot"></i></button><button data-step="4"><span class="num"><span>4</span></span>Запись<i class="dot"></i></button><button id="navCal" title="Калибровка пробными дисками">{ic(I["gear"],16)}<span style="margin-left:6px">Калибровка</span></button></nav>
<div class="tools"><span id="saved" role="status"></span><select id="lang" aria-label="Язык" style="width:auto;padding:7px 30px 7px 10px"></select><button class="ib" id="undo" title="Отменить (Cmd+Z)" aria-label="Отменить" disabled>{ic(I["undo"])}</button><button class="ib" id="redo" title="Вернуть (Cmd+Shift+Z)" aria-label="Вернуть" disabled>{ic(I["redo"])}</button><button class="ib" id="about" title="О программе" aria-label="О программе">{ic(I["info"])}</button></div></header>'''

# переносим переключатель видов в верхнюю строку сцены, рядом - быстрые кнопки
vm_end = view_inner.index("</div>") + len("</div>")
vm, rest = view_inner[:vm_end], view_inner[vm_end:]
rest = rest.replace('<canvas id="cv"', '<div class="cvwrap"><canvas id="cv"', 1)
i_gl = rest.index('</canvas>', rest.index('<canvas id="gl"')) + len('</canvas>')
rest = rest[:i_gl] + '</div>' + rest[i_gl:]
stage = f'''<div class="view"><div class="stage" id="stage"><div class="stagebar">{vm}<div class="qa"><button id="qPng" title="Сохранить картинку-превью" aria-label="Картинка-превью">{ic(I["png"])}</button><button id="qFull" title="Во весь экран" aria-label="Во весь экран">{ic(I["full"])}</button></div></div>{rest}</div>
<div class="spacebox" id="spacebox">{bar}</div></div>'''

def stephead(n, title, sub):
    return f'<div class="stephead"><span class="big">{n}</span><div><h2>{title}</h2><p>{sub}</p></div></div>'

body = top + "\n<main>\n" + stage + '''
<div class="panel">
<div class="tabs" role="tablist" hidden><button role="tab" id="t0" aria-selected="true">Диск</button><button role="tab" id="t1" aria-selected="false">Калибровка</button></div>
<div id="p0">
<div class="step" data-step="1">''' + stephead(1, "Музыка", "Перетащи папки с альбомами и выбери, где на диске будет картинка") + "\n" + music + '''
<section><h2>''' + ic(I["space"]) + '''Место на диске</h2>
''' + spacec + '''</section></div>
<div class="step" data-step="2" hidden>''' + stephead(2, "Рисунок", "Меняй настройки и смотри на диск слева") + '''
<section><div class="sub" role="tablist" aria-label="Части рисунка"><button role="tab" data-g="text" aria-selected="true">Текст</button><button role="tab" data-g="scene" aria-selected="false">Сюжет</button><button role="tab" data-g="photo" aria-selected="false">Фото</button><button role="tab" data-g="common" aria-selected="false">Линия и шкала</button><button role="tab" data-g="tones" aria-selected="false">Оттенки</button></div>
<div class="grp" data-g="text">''' + g_text + '''</div>
<div class="grp" data-g="scene" hidden>''' + g_scene + '''</div>
<div class="grp" data-g="photo" hidden>''' + g_photo + '''</div>
<div class="grp" data-g="common" hidden>''' + g_common + '''</div>
<div class="grp" data-g="tones" hidden>''' + g_tones + '''</div></section></div>
<div class="step" data-step="3" hidden>''' + stephead(3, "Болванка", "Какой диск и насколько точно известна его спираль") + "\n" + reader + "\n" + blank + '''
<p class="mut" style="margin:4px 4px 12px">Нет записанного диска для замера? <a href="#" id="goCal">Калибровка пробными дисками</a>.</p></div>
<div class="step" data-step="4" hidden>''' + stephead(4, "Запись", "Образ диска, проверка после записи и файл проекта") + "\n" + image + "\n" + proj + '''</div>
<div class="foot"><button id="prev">← Назад</button><button class="go" id="next">Далее →</button></div>
</div>
''' + p1 + '''
<div class="foot"><button id="calBack">← Вернуться к диску</button></div>
</div></div></main>
<dialog id="aboutDlg" aria-labelledby="abH"><h2 id="abH"><span class="logo" aria-hidden="true" style="width:26px;height:26px"></span>Рисунок на CD</h2>
<p>MP3-диск с видимым рисунком на рабочей стороне. Всё считается здесь, в браузере, без интернета.</p>
<ul><li>Спираль болванки измеряется приводом через помощника: discprobe-macos (NaiveTomcat) и disc-probe (Ashley-QwQ), GPL-3.0.</li>
<li>Числа болванок: DiscImageStudio (JiaFeiMiao-K-Cat) и база disc-probe.</li>
<li>Шрифты: Nunito, M PLUS Rounded, Comfortaa, Rubik, Balsamiq Sans, Unbounded, Russo One, Oswald, Jura, Lobster, Pacifico, Caveat, Press Start 2P. Лицензия SIL OFL 1.1, тексты в SHRIFTY-LICENZII.txt.</li></ul>
<p class="mut">Cmd+Z: отменить. Cmd+Shift+Z: вернуть. В 3D: тянуть, колесо, двойной щелчок.</p>
<form method="dialog" style="text-align:right"><button class="go">Закрыть</button></form></dialog>
'''

ui_js = r'''<script>
// ===== Оформление: шаги, вкладки, отмена, автосохранение, отметки готовности =====
(()=>{const top0=()=>{document.querySelector('.panel').scrollTop=0;scrollTo({top:0})};let step=1;const steps=[...document.querySelectorAll('.step')],nav=[...document.querySelectorAll('nav.steps button[data-step]')],NAMES=['','Музыка','Рисунок','Болванка','Запись'];
 function go(n){if(tab)$('t0').click();step=Math.max(1,Math.min(4,n));steps.forEach(e=>e.hidden=+e.dataset.step!=step);
  nav.forEach(b=>{if(+b.dataset.step==step)b.setAttribute('aria-current','step');else b.removeAttribute('aria-current')});$('navCal').removeAttribute('aria-current');
  $('prev').disabled=step==1;$('next').hidden=step==4;$('spacebox').hidden=step!=1;if(step<4)$('next').textContent='Далее: '+NAMES[step+1]+' →';try{localStorage.setItem('cd-step',step)}catch(e){}top0()}
 nav.forEach(b=>b.onclick=()=>go(+b.dataset.step));$('prev').onclick=()=>go(step-1);$('next').onclick=()=>go(step+1);
 const cal=()=>{$('t1').click();nav.forEach(b=>b.removeAttribute('aria-current'));$('navCal').setAttribute('aria-current','step');$('spacebox').hidden=true;top0()};
 $('navCal').onclick=cal;$('goCal').onclick=e=>{e.preventDefault();cal()};$('calBack').onclick=()=>go(step);
 document.querySelectorAll('.sub button').forEach(b=>b.onclick=()=>{document.querySelectorAll('.sub button').forEach(x=>x.setAttribute('aria-selected',x==b));document.querySelectorAll('.grp').forEach(g=>g.hidden=g.dataset.g!=b.dataset.g);try{localStorage.setItem('cd-grp',b.dataset.g)}catch(e){}});
 $('about').onclick=()=>$('aboutDlg').showModal();$('qPng').onclick=()=>$('pPng').click();
 $('qFull').onclick=()=>{const st=$('stage');document.fullscreenElement?document.exitFullscreen():st.requestFullscreen&&st.requestFullscreen()};
 // закраска ползунков слева от бегунка
 const fillR=()=>document.querySelectorAll('input[type=range]').forEach(r=>{const p=(r.value-r.min)/(r.max-r.min)*100;r.style.setProperty('--p',p+'%')});
 addEventListener('input',e=>{if(e.target.type=='range')fillR()});
 // отметки готовности у шагов
 const mark=()=>{const b=nav;b[0].classList.toggle('ok',albums.length>0);
  b[1].classList.toggle('warn',/warn/.test($('thinMsg').innerHTML));b[1].classList.toggle('ok',!/warn/.test($('thinMsg').innerHTML));
  const bl=val('blank'),good=SRC[bl]=='meas'||bl in mine;b[2].classList.toggle('ok',good);b[2].classList.toggle('warn',!good);
  b[3].classList.toggle('ok',!!$('how0').querySelector('h3'))};
 setInterval(()=>{mark();fillR()},700);
 // --- отмена и автосохранение ---
 const snap=()=>{const v={};projIds().forEach(id=>{const e=$(id);v[id]=e.type=='checkbox'?e.checked:e.value});return JSON.stringify(v)};
 async function apply(js){const v=JSON.parse(js);for(const[id,x]of Object.entries(v)){const el=$(id);if(!el||el.type=='file')continue;el.type=='checkbox'?el.checked=!!x:el.value=x}
  const a=+v.tr0,b=+v.dtr;if(a>2e4&&b>1&&(Math.abs(a-G.tr0)>1e-6||Math.abs(b-G.dtr)>1e-9))setG({tr0:a,dtr:b},(v.blank in PRE||v.blank in mine)?v.blank:'*');
  fillTpl();await loadFont();outs();fillR();space();redraw()}
 let undo=[],redo=[],cur=snap(),t=0;const ui=()=>{$('undo').disabled=!undo.length;$('redo').disabled=!redo.length};
 const save=()=>{try{const o={v:1,values:cur,img:imgSrc,font:customFont&&{name:customFont.name,data:customFont.data},at:Date.now()};
   try{localStorage.setItem('cd-autosave',JSON.stringify(o))}catch(e){o.img=null;localStorage.setItem('cd-autosave',JSON.stringify(o))}
   $('saved').textContent='Сохранено '+new Date().toLocaleTimeString('ru-RU',{hour:'2-digit',minute:'2-digit'})}catch(e){$('saved').textContent='Не сохраняется'}};
 const commit=()=>{const n=snap();if(n==cur)return;undo.push(cur);if(undo.length>80)undo.shift();redo=[];cur=n;ui();save()};
 const later=()=>{clearTimeout(t);t=setTimeout(commit,450)};
 $('p0').addEventListener('input',e=>{if(e.target.type!='file')later()});$('p0').addEventListener('change',e=>{if(e.target.type!='file')later()});
 for(const id of['xImg','iImg','iFont','iProj'])$(id).addEventListener(id=='xImg'?'click':'change',()=>setTimeout(()=>{cur=snap();save()},600));
 async function back(fromU){const A=fromU?undo:redo,B=fromU?redo:undo;if(!A.length)return;B.push(cur);cur=A.pop();ui();await apply(cur);save()}
 $('undo').onclick=()=>back(true);$('redo').onclick=()=>back(false);
 addEventListener('keydown',e=>{if(!(e.metaKey||e.ctrlKey)||e.key.toLowerCase()!='z')return;const a=document.activeElement;if(a&&(a.type=='text'||a.type=='number'))return;e.preventDefault();back(!e.shiftKey)});
 (async()=>{try{const o=JSON.parse(localStorage.getItem('cd-autosave')||'null');if(o&&o.values){if(o.font&&o.font.data)await addFont(o.font.name,o.font.data);await apply(o.values);if(o.img)await setImg(o.img);cur=snap();$('saved').textContent='Восстановлено'}}catch(e){}
  try{const st=+localStorage.getItem('cd-step');go(st||1);const g=localStorage.getItem('cd-grp');const b=g&&document.querySelector('.sub button[data-g='+g+']');if(b)b.click()}catch(e){go(1)}fillR();mark()})();
})();
</script>'''

i_end = script.rindex("</body>")
out = s[:i_style] + css + "</head><body>\n" + body + script[:i_end] + ui_js + script[i_end:]
open(OUT, "w", encoding="utf-8").write(out)
print("written", OUT, len(out) // 1024, "KB")
