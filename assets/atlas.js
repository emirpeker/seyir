export default function ({ parentElement, data, setTriggerValue }) {
  const root = parentElement.querySelector("#atlas");
  const names = [
    "Bozulmuş",
    "Birleşen",
    "Yuvarlak düzgün",
    "Ara yuvarlaklıkta düzgün",
    "Uzamış düzgün",
    "Çubuklu spiral",
    "Sıkı kollu çubuksuz spiral",
    "Gevşek kollu çubuksuz spiral",
    "İnce disk (kenardan)",
    "Merkezi şişkin disk (kenardan)",
  ];
  const descriptions = [
    "Düzensiz ışık dağılımı ve asimetrik dış hatlar, bu galaksileri diğer sınıflardan ayırır.",
    "Yakınlaşan galaksilerde birden fazla parlak merkez ve birbirine uzanan yapılar görülebilir.",
    "Merkezden dışa doğru yumuşakça azalan parlaklığı ve dairesel dış hatlarıyla tanınır.",
    "Hafif oval bir ışık profili vardır. Belirgin bir disk ya da spiral kol görülmez.",
    "Işık bir eksen boyunca uzanır. Düzgün dış çizgiler ve ince, oval bir görünüm öne çıkar.",
    "Merkezdeki parlak çubuğun iki ucundan çıkan spiral kollar, galaksinin dışına doğru kıvrılır.",
    "Spiral kollar merkezin çevresine sıkıca sarılır. Merkezde belirgin bir çubuk görülmez.",
    "Spiral kollar geniş bir açıyla dışa açılır. Merkezde belirgin bir çubuk görülmez.",
    "Disk kenardan ince bir şerit gibi görünür. Merkezinde belirgin bir kalınlaşma yoktur.",
    "Kenardan görülen ince diskin ortasında parlak ve kalın bir merkez bölgesi bulunur.",
  ];
  const paths = {
    bookmark: '<path d="M6 4a1 1 0 0 1 1-1h10a1 1 0 0 1 1 1v17l-6-4-6 4V4Z"/>',
    saved: '<path fill="currentColor" d="M6 4a1 1 0 0 1 1-1h10a1 1 0 0 1 1 1v17l-6-4-6 4V4Z"/>',
    help: '<circle cx="12" cy="12" r="9"/><path d="M9 9a3 3 0 1 1 4 2.85c-.75.3-1 1-1 2M12 17v.1"/>',
    back: '<path d="M21 12H3m7-7-7 7 7 7"/>',
    scan: '<path d="M4 8V4h4m8 0h4v4m0 8v4h-4M8 20H4v-4"/><circle cx="12" cy="12" r="4"/>',
    search: '<circle cx="10" cy="10" r="7"/><path d="m15 15 6 6"/>',
    file: '<path d="M14 3H5v18h14V8Zm0 0v6h5M9 13h6m-6 4h4"/>',
    crop: '<path d="M6 2v14a2 2 0 0 0 2 2h14M2 6h14a2 2 0 0 1 2 2v14"/>',
    info: '<circle cx="12" cy="12" r="9"/><path d="M12 16v-5m0-4v.2"/>',
    upRight: '<path d="M5 19 19 5M6 5h13v13"/>',
    book: '<path d="M12 6Q7 3 2 5v14q5-2 10 1 5-3 10-1V5q-5-2-10 1v14"/>',
    expand: '<path d="M4 9V4h5m6 0h5v5M4 15v5h5m6 0h5v-5"/>',
    upload: '<path d="M12 16V3m-5 5 5-5 5 5M4 14v5a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-5"/>',
    down: '<path d="M12 3v13m-5-5 5 5 5-5M4 16v4h16v-4"/>',
    close: '<path d="m6 6 12 12M6 18 18 6"/>',
    left: '<path d="m15 6-6 6 6 6"/>',
    right: '<path d="m9 6 6 6-6 6"/>',
    plus: '<path d="M5 12h14M12 5v14"/>',
    minus: '<path d="M5 12h14"/>',
    rotate: '<path d="M3 4v6h6m-6 0a9 9 0 1 1 2 8"/>',
    tick: '<path d="m5 12 4 4L19 6"/>',
    arrow: '<path d="M3 12h17m-6-6 6 6-6 6"/>',
  };
  const icon = (name, w = 18) =>
    `<svg width="${w}" height="${w}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${paths[name]}</svg>`;
  const fmt = (v, n = 2) =>
    Number(v).toLocaleString("tr-TR", { minimumFractionDigits: n, maximumFractionDigits: n });
  const pct = (v, n = 2) => "%" + fmt(v, n);
  const btn = (cmd, content, cls = "", label = "") =>
    `<button type="button" data-cmd="${cmd}" class="${cls}" ${label ? 'aria-label="' + label + '" title="' + label + '"' : ""}>${content}</button>`;
  const labels = ["0°", "90°", "180°", "270°", "TTA"];
  const {gallery, metrics, logo} = data;
  const hubble = gallery.filter(im => im.id), decals = gallery.filter(im => im.idx !== undefined);
  const uploaded = data.upload;
  const keyOf = im => im.id || String(im.idx);
  const original = im => im.gallery_index == null ? undefined : gallery[im.gallery_index];
  const title = im => original(im) ? title(original(im)) : im.name || (im.idx !== undefined ? "DECaLS #" + im.idx : "Fotoğrafın");
  const source = im => original(im) ? source(original(im)) : im.id ? "Hubble" : im.idx !== undefined ? "Galaxy10 DECaLS" : "Yüklenen fotoğraf";
  const rank = (im, angle) => im.scores[angle].map((p,k)=>({p,k})).sort((a,b)=>b.p-a.p);
  const framingLabel = im => im.framing?.mode === "full" ? "Tüm fotoğraf"
    : im.framing ? "Seçilen kadraj" : "Merkez kadraj";
  const displayedImage = im => s.modelView ? im.model_src : im.src;
  const link = (url,label) => `<a href="${url}" target="_blank" rel="noopener noreferrer">${label} ${icon("upRight",14)}</a>`;
  const storage = "seyir.saved.v1";
  function readSaved() {
    try {
      const list = JSON.parse(localStorage.getItem(storage) || "[]");
      return new Set(list.filter(id=>gallery.some(im=>keyOf(im)===id)));
    } catch { return new Set(); }
  }
  const s = root.session ||= {
    page:"home", selected:0, angle:0, tab:0, hero:0, modal:"", query:"",
    saved:readSaved(), back:"home", filter:-1, error:"", busy:false
  };
  const current = () => s.selected === -1 ? uploaded : gallery[s.selected];
  function openResult(index) {
    if (s.page !== "result") s.back = s.page;
    s.fromCard = false;
    Object.assign(s,{page:"result", selected:index, all:false, angle:0, modelView:false, modal:"", error:""});
  }
  if (uploaded && uploaded.token !== s.token) {
    s.token=uploaded.token;
    const angle = s.angle;
    openResult(-1);
    if (uploaded.edited) Object.assign(s, {angle, modelView:true});
  }
  if (!uploaded && s.selected === -1) Object.assign(s,{page:"home",selected:0});
  if (data.error && s.errorId !== data.error.id) {
    s.errorId=data.error.id;
    s.error=data.error.message;
  }
  s.busy=false;
  const nav = [["home","Keşfet"],["guide","Galaksi rehberi"],["saved","Kaydedilenler"]];
  const mark = `<span class="mark" aria-hidden="true">${logo}</span>Seyir`;
  function header() {
    return `<header><div class="wrap bar">
      ${btn("nav:home",mark,"brand","Seyir ana sayfa")}
      <nav aria-label="Ana menü">${nav.map(([key,name])=>btn("nav:"+key,
        (key==="saved"?icon("bookmark",16):"")+name+(key==="saved"&&s.saved.size?`<small>${s.saved.size}</small>`:""),
        key===(s.page==="result"?s.back:s.page)?"active":"")).join("")}</nav>
      <div class="extra">${btn("help",icon("help",18)+"Nasıl çalışır?","help")}
      ${s.page!=="home"?btn("upload",icon("upload",16)+"Fotoğraf yükle","primary compact"):""}</div>
    </div></header><input type="file" hidden accept="image/jpeg,image/png,image/webp">`;
  }
  const footer = () => `<footer class="wrap"><span>${mark}</span>
    <div>${btn("about","Seyir hakkında") }${btn("sources","Kaynaklar") }${btn("privacy","Gizlilik")}</div></footer>`;
  // Use the same star positions on every render, including gallery interactions.
  function sky() {
    let seed=86;
    const rand=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296);
    const dots=Array.from({length:245},()=>{
      const x=Math.floor(rand()*820), y=Math.floor(rand()*600);
      return `<circle cx="${x}" cy="${y}" r="${(.4+rand()*.72).toFixed(2)}" opacity="${(.14+rand()*.76).toFixed(2)}"/>`;
    });
    const img=`<svg xmlns="http://www.w3.org/2000/svg" width="820" height="600" fill="#deeaff">${dots.join("")}</svg>`;
    return "url(data:image/svg+xml,"+encodeURIComponent(img)+")";
  }
  root.style.setProperty("--stars",sky());
  const featured = [0,1,3];
  const pad = n=>String(n).padStart(2,"0");
  function hero() {
    const idx=featured[s.hero], im=gallery[idx];
    return `<section class="hero">
      <div class="stars"></div>
      <div class="wrap stage">
        <div class="cosmos slide${s.hero}">
          <img src="${im.src}" alt="${title(im)}">
          <button class="pointer" data-cmd="open:${idx}" aria-label="${title(im)} analizini aç">
            <span class="target"></span>
            <span class="leader"></span>
            <span class="tag"><small>${im.cat}</small>${title(im)} ${icon("upRight",14)}</span>
          </button>
        </div>
        <div class="intro">
          <h1>Galaksinin türünü<br>keşfet<span>.</span></h1>
          <p>Bir fotoğraf yükle, galaksinin şeklini 10 farklı türle karşılaştır ve en yakın eşleşmeleri gör.</p>
          <div class="buttons">${btn("upload",icon("upload",19)+"Fotoğraf yükle","primary")}
          ${uploaded?.scores ? btn("open:-1",icon("scan",19)+"Son analizim","outline") : btn("open:"+idx,icon("scan",19)+"Örnekle dene","outline")}</div>
          <div class="formats">JPG, PNG veya WebP <i></i> En fazla 8 MB</div>
        </div>
        <div class="carousel">
          <span>${pad(s.hero+1)}</span><span class="meter"><i style="left:${100*s.hero/featured.length}%"></i></span>${pad(featured.length)}
          ${btn("prev",icon("left",18),"round","Önceki galaksi") + btn("next",icon("right",18),"round","Sonraki galaksi")}
        </div>
      </div></section>`;
  }
  function bookmark(im) {
    if(im.token) return "";
    const saved=s.saved.has(keyOf(im));
    return btn("save:"+gallery.indexOf(im),icon(saved?"saved":"bookmark",18),"round save"+(saved?" on":""),
      title(im)+(saved?" kaydedilenlerden çıkar":" kaydet"));
  }
  function cards(list) {
    return list.map(im=>`<article class="card">
      <button data-cmd="open:${gallery.indexOf(im)}" class="photo">
        <img loading="lazy" alt="" src="${im.src}">
        <span class="legend"><span>${im.id&&im.name!==im.cat?im.cat:source(im)}</span><b>${title(im)}</b></span>
        <span class="go">${icon("upRight",20)}</span>
      </button>${bookmark(im)}</article>`).join("");
  }
  function resultsList() {
    const list=s.page==="saved"?Array.from(s.saved).reverse().map(id=>gallery.find(im=>keyOf(im)===id)):[hubble,decals][s.tab];
    const norm=str=>str.toLocaleLowerCase("tr-TR").replace(/[\s#]/g,"");
    const found=list.filter(im=>(s.filter===-1||im.truth===s.filter)&&
      norm([title(im),im.cat,im.truth!==undefined?names[im.truth]:""].join(" ")).includes(norm(s.query)));
    return cards(found)||`<div class="empty">${icon("search",28)}<h2>Sonuç bulunamadı</h2>${btn("reset","Filtreleri temizle","link")}</div>`;
  }
  function archive() {
    const saved=s.page==="saved";
    if (saved&&!s.saved.size) return `<section class="wrap empty">${icon("bookmark",36)}<h1>Kaydedilenler</h1>
      <p>Koleksiyondaki bir fotoğrafın yer imi simgesine dokun. Seçtiklerini bu tarayıcıda tekrar bulabilirsin.</p>
      ${btn("nav:home","Koleksiyonu keşfet "+icon("arrow"),"primary")}</section>`;
    return `<section class="wrap collection${saved?" library":""}">
      <div class="collectionbar">
        <h2>${saved?"Kaydedilenler":"Galaksi koleksiyonu"}</h2>
        ${saved?"":`<div class="tabs">${["Hubble","DECaLS"].map((x,i)=>btn("tab:"+i,x,s.tab===i?"active":"")).join("")}</div>`}
        <div class="filters">${!saved&&s.tab===1?`<select aria-label="Katalog türü"><option value="-1">Tüm türler</option>${names.map((n,i)=>`<option value="${i}" ${i===s.filter?"selected":""}>${n}</option>`).join("")}</select>`:""}
        <label class="search">${icon("search",17)}<input type="search" aria-label="Galaksi ara" placeholder="${!saved&&s.tab?"İndeks ara":"Galaksi ara"}"></label></div>
      </div>
      ${saved?'<p>Bu tarayıcıda kaydettiğin koleksiyon fotoğrafları.</p>':""}
      <div class="grid">${resultsList()}</div>
    </section>`;
  }
  function guide() {
    return `<section class="wrap library"><h1>Galaksi rehberi</h1><p>Galaksileri dış hatlarına, merkezlerine ve spiral kollarına göre ayırt et. Her örnek, Galaxy10 DECaLS kataloğundan seçildi.</p>
      <div class="species">${names.map((n,k)=>{
        const im=decals.find(o=>o.truth===k);
        return `<article><img src="${im.src}" alt="${n}"><div><h2>${n}</h2><p>${descriptions[k]}</p>
        ${btn("open:"+gallery.indexOf(im),"Örneği incele "+icon("arrow",15),"link")}</div></article>`;
      }).join("")}</div></section>`;
  }
  function analysis() {
    const im=current();
    if (!im.scores) return `<section class="wrap analysis">
      <div class="row toolbar">${btn("back",icon("back",17)+"Geri","muted")}</div>
      <div class="split">
        <div><div class="viewer"><img src="${im.src}" alt="Yüklenen fotoğraf"></div>
        ${btn("clear","Fotoğrafı kaldır","muted remove")}</div>
        <div class="summary" role="status">
          <h1>Galaksi doğrulanamadı</h1>
          <p>Bu fotoğrafta sınıflandırmaya yetecek kadar belirgin bir galaksi bulamadık. Galaksi netse, onu daha yakından gösteren bir fotoğraf deneyebilirsin.</p>
          ${btn("upload",icon("upload",16)+"Başka fotoğraf yükle","primary")}
        </div>
      </div></section>`;
    const scores=rank(im,s.angle), best=scores[0], close=best.p-scores[1].p<.12;
    const catalogItem = original(im) ?? im;
    const outside = catalogItem.idx === undefined;
    const anglesAgree = im.scores.slice(0, 4).every((_, i) => rank(im,i)[0].k === best.k);
    const advice = [
      close ? "İlk iki puan birbirine yakın." : "",
      anglesAgree ? "" : "Fotoğraf döndürüldüğünde ilk sıradaki tür değişiyor.",
      outside ? "Bu fotoğraf için doğrulanmış bir katalog etiketi yok. Yüksek puanlı tahminler de hatalı olabilir." : "",
    ].filter(Boolean).join(" ");
    return `<section class="wrap analysis">
      <div class="row toolbar">${btn("back",icon("back",17)+"Geri","muted")}
      ${btn("export",icon("down",16)+"Sonucu indir","outline compact")}</div>
      <div class="split">
        <div><div class="viewer ${s.angle%2?"turned":""}">
          <img src="${displayedImage(im)}" alt="${s.modelView?"Modelin gördüğü alan":title(im)}" style="transform:rotate(-${90*(s.angle%4)}deg)">
          <div class="tools">${bookmark(im)}${btn("expand",icon("expand"),"round","Tam boy görüntüle")}</div>
          <div class="caption row"><div><span>${source(im)} ${im.id?" · "+im.cat:""}</span>
          <h2>${title(im)} ${btn("info",icon("info"),"","Fotoğraf bilgisi")}</h2></div>
          ${btn("crop",icon("crop",16)+"Kadraj","outline compact")}</div>
        </div>
        <div class="view-controls row">
          <div class="tabs" role="group" aria-label="Görüntü önizlemesi">
            <button type="button" data-cmd="view:0" class="${s.modelView?"":"active"}" aria-pressed="${!s.modelView}">Fotoğraf</button>
            <button type="button" data-cmd="view:1" class="${s.modelView?"active":""}" aria-pressed="${s.modelView}">Modelin gördüğü</button>
          </div><span>${framingLabel(im)}</span>
        </div>
        <div class="orientation row"><span>${icon("rotate",16)} Yön</span><div class="tabs">
        ${labels.map((x,i)=>btn("angle:"+i,i===4?"Ortalama":x,s.angle===i?"active":"",i===4?"Dört yönün ortalaması":x+" döndür")).join("")}</div></div>
        ${im.token?btn("clear","Fotoğrafı kaldır","muted remove"):""}</div>
        <div class="summary" aria-live="polite">
          <div class="kicker">${icon("scan",16)} Tür tahmini</div>
          <h1>${names[best.k]}</h1><p><b>Türün tipik görünümü.</b> ${descriptions[best.k]}</p>
          <div class="row breakdown"><h3>Model puanları</h3>${btn("all",s.all?"Daha az göster":"10 türü gör "+icon("right",14),"link")}</div>
          ${scores.slice(0,s.all?10:3).map(({k,p},i)=>`<div class="score ${i?"":"top"}">
            <div class="row"><span>${names[k]}</span><b>${pct(p*100,1)}</b></div>
            <div class="track"><i style="width:${100*p}%"></i></div></div>`).join("")}
          ${advice?`<p class="note">${advice}</p>`:""}
          ${catalogItem.idx!==undefined?`<p class="truth">Katalog etiketi <b>${names[catalogItem.truth]}</b></p>`:""}
          <div class="explain">${icon("info",16)}<div>Puanlar modelin sınıflar arasındaki tercihini gösterir. ${s.angle===4?"Dört yönün puanları ortalandı ve fotoğraf ilk yönünde gösteriliyor.":""}
          ${btn("help","Nasıl çalışır?","link")}</div></div>
        </div>
      </div></section>`;
  }

  function citation(im) {
    const parent=original(im);
    if(parent) return framingLabel(im)+" · "+citation(parent);
    return im.id?`${im.credit} · ${link(im.url,"ESA/Hubble")} · ${link("https://creativecommons.org/licenses/by/4.0/","CC BY 4.0")}`:
      im.idx!==undefined?`Leung ve Bovy (2024) · ${link("https://zenodo.org/records/10845026","Galaxy10 DECaLS")} · ${link("https://creativecommons.org/licenses/by/4.0/","CC BY 4.0")}`:"Kullanıcı fotoğrafı";
  }
  function modal() {
    const im=current(), close=btn("close",icon("close",20),"round dismiss","Kapat");
    let content="";
    if(s.modal==="help") content=`<h2>Seyir nasıl çalışır?</h2>
      <h3>Fotoğrafı seç</h3><p>Tek bir galaksinin net göründüğü bir kare kullan. Modelin gördüğü alanı önizleyebilir, Kadraj aracıyla düzenleyebilir veya tüm fotoğrafı analiz edebilirsin.</p>
      <h3>Türleri karşılaştır</h3><p>Seyir önce yüklenen fotoğrafın galaksiye benzeyip benzemediğini kontrol eder. Kontrolü geçen fotoğraflarda modelin en yüksek puan verdiği tür ilk sırada görünür.</p>
      <h3>Yönü değiştir</h3><p>Fotoğrafı çevirerek puanların nasıl değiştiğine bak. Ortalama seçeneği dört yönün puanlarını birleştirir.</p>
      ${btn("about","Model ve test sonuçları "+icon("arrow",15),"link")}`;
    if(s.modal==="about") content=`<h2>Seyir hakkında</h2><p>Seyir, galaksilerin görünür biçimlerini incelemek için geliştirilen bir fotoğraf analiz aracıdır.</p>
      <h3>DenseNet121 · D4</h3><p>Galaxy10 DECaLS verisiyle eğitilen model, ayrılmış ${fmt(metrics.n,0)} test görüntüsünde ${pct(metrics.accuracy*100)} doğruluk ve ${pct(metrics.macro_f1*100)} Macro-F1 elde etti. Testte görüntüler ilk yönünde değerlendirildi.</p>
      <p>Bu değerler test kümesine aittir. Hubble görüntülerinin ve kendi fotoğraflarının renkleri, ölçekleri ve kadrajları farklı olabilir.</p>
      <h3>Çalışma ekibi</h3><p>Marmara Üniversitesi · Bilgisayar Mühendisliği<br>Talha Yıldız, Emir Peker, Kerem Kaynar, İbrahim Erdem Topcu ve Muhammet Emir Algül</p>
      ${btn("sources","Görsel kaynakları "+icon("arrow",15),"link")}`;
    if(s.modal==="privacy") content=`<h2>Gizlilik</h2><p>Yüklediğin fotoğraf analiz için uygulama sunucusuna gönderilir. Seyir fotoğrafı kalıcı olarak diske yazmaz. Kendi bilgisayarında çalıştırıyorsan analiz burada gerçekleşir.</p>
      <p>Son fotoğraf ve seçili kadraj oturum boyunca kullanılabilir. Fotoğrafı kaldırdığında veya yeni bir fotoğraf seçtiğinde önceki görsel bu oturumdan çıkarılır.</p><p>Kaydettiğin koleksiyon fotoğraflarının yalnızca kimlikleri bu tarayıcıda saklanır.</p>
      ${uploaded?btn("clear","Son yüklemeyi kaldır","outline compact"):""}`;
    if(s.modal==="sources") content=`<h2>Görsel kaynakları</h2>
      <p>Önizlemeler ekran için boyutlandırıldı. Görüntüler analiz sırasında kırpılır ve döndürülür.</p><h3>Galaxy10 DECaLS</h3><p>${citation(decals[0])}</p>
      ${hubble.map(x=>`<h3>${title(x)}</h3><p>${citation(x)}</p>`).join("")}`;
    if(s.modal==="export") content=`<h2>Sonucu indir</h2><p>${title(im)} · ${s.angle===4?"Dört yönün ortalaması":labels[s.angle]}</p>
      ${btn("report",icon("file",22)+"<span><b>Analiz özeti</b><small>Fotoğraf ve 10 türün puanları · HTML</small></span>"+icon("down"),"choice")}
      ${btn("csv",icon("down",22)+"<span><b>Ham puanlar</b><small>Dört yön ve ortalama · CSV</small></span>"+icon("down"),"choice")}`;
    if(s.modal==="expand") content=`<img class="full" src="${displayedImage(im)}" alt="${s.modelView?"Modelin gördüğü alan":title(im)}" style="transform:rotate(-${90*(s.angle%4)}deg)">`;
    if(s.modal==="info") {
      const item = original(im) ?? im;
      content = `<h2>${title(im)}</h2><p>${citation(im)}</p><p>${item.idx!==undefined?"Katalog etiketi · "+names[item.truth]:item.id?"Bu görsel Galaxy10 DECaLS test kümesinin dışında.":"Fotoğraf bu oturumda işleniyor."}</p>`;
    }
    if (s.modal === "upload")
      content = `<h2>Galaksi fotoğrafı yükle</h2>
       <p>Tek bir galaksinin merkezde olduğu net bir kare seç.</p>
       ${btn("browse", icon("upload", 28) + "<b>Fotoğrafı buraya bırak veya dosya seç</b><span>JPG, PNG, WebP · En fazla 8 MB ve 16 MP</span>", "drop")}
       <p class="fine">Fotoğraf bu oturumda sunucuda analiz edilir. Seyir fotoğrafı diske kaydetmez.</p>`;
    if (s.modal === "crop")
      content = `<h2>Kadrajı düzenle</h2>
       <p>Kareyi galaksinin üzerine sürükle. Dış kollar kadraja sığmıyorsa tüm fotoğrafı dene.</p>
       <label class="full-frame"><input type="checkbox" ${im.framing?.mode==="full"?"checked":""}>Tüm fotoğrafı analiz et</label>
       <div class="cropbox"><img draggable="false" src="${im.src}" alt="Kadraj önizlemesi"><div class="region" tabindex="0" aria-label="Ok tuşlarıyla taşı"></div></div>
       <div class="line slider">${icon("minus")}<input type="range" min="1" max="4" step="0.05" value="1" aria-label="Yakınlaştırma">${icon("plus")}</div>
       <div class="line">${btn(im.framing ? "center" : "close", im.framing ? "Merkez kadraja dön" : "Vazgeç", "link") + btn("apply", "Alanı analiz et", "primary")}</div>`;
    if (s.busy) content = '<p role="status">Görüntü analiz ediliyor…</p>';
    return `<div class="veil"><section class="dialog ${s.modal === "expand" ? "big" : ""}" role="dialog" tabindex="-1" aria-modal="true" aria-label="Görsel seçenekleri">${s.busy ? "" : close}${content}</section></div>`;
  }
  function prepareCrop() {
    const box = root.querySelector(".cropbox");
    const photo = box.querySelector("img"),
      region = box.querySelector(".region");
    const slider = root.querySelector(".slider input");
    const full = root.querySelector(".full-frame input");
    const previous = current().framing;
    if (previous?.mode === "crop") slider.value = previous.zoom;
    let bounds;
    const update = (cx, cy) => {
      const { naturalWidth: w, naturalHeight: h } = photo;
      if (!w || !h) return;
      const size = Math.floor(Math.min(w, h) / Number(slider.value));
      const x = Math.max(0, Math.min(w - size, Math.round(cx - size / 2)));
      const y = Math.max(0, Math.min(h - size, Math.round(cy - size / 2)));
      bounds = { x, y, size, cx: x + size / 2, cy: y + size / 2 };
      const margin = (size * 33) / 256,
        inner = (size * 190) / 256;
      Object.assign(region.style, {
        left: (100 * (x + margin)) / w + "%",
        top: (100 * (y + margin)) / h + "%",
        width: (100 * inner) / w + "%",
        height: (100 * inner) / h + "%",
      });
    };
    photo.onload = () => update(photo.naturalWidth * (previous?.x ?? .5),
      photo.naturalHeight * (previous?.y ?? .5));
    if (photo.complete) photo.onload();
    full.onchange = () => {
      region.hidden = slider.disabled = full.checked;
    };
    full.onchange();
    slider.oninput = () => {
      if (bounds) update(bounds.cx, bounds.cy);
    };
    const move = (e) => {
      if (full.checked) return;
      const r = box.getBoundingClientRect();
      update(
        ((e.clientX - r.left) * photo.naturalWidth) / r.width,
        ((e.clientY - r.top) * photo.naturalHeight) / r.height,
      );
    };
    box.onpointerdown = (e) => {
      box.setPointerCapture(e.pointerId);
      move(e);
    };
    box.onpointermove = (e) => {
      if (box.hasPointerCapture(e.pointerId)) move(e);
    };
    region.onkeydown = (e) => {
      if (!bounds || !e.key.startsWith("Arrow")) return;
      e.preventDefault();
      const step = bounds.size / 30;
      update(
        bounds.cx + step * ((e.key === "ArrowRight") - (e.key === "ArrowLeft")),
        bounds.cy + step * ((e.key === "ArrowDown") - (e.key === "ArrowUp")),
      );
    };
    box.apply = () => {
      if (!full.checked && !bounds) return;
      const framing = full.checked ? {mode:"full"} : {
        mode:"crop",
        x:bounds.cx / photo.naturalWidth,
        y:bounds.cy / photo.naturalHeight,
        zoom:Number(slider.value),
      };
      submit({action:"frame", gallery_index:s.selected, framing});
    };
  }
  function download(file,content,type) {
    const a=document.createElement("a");
    a.href=URL.createObjectURL(new Blob([content],{type}));
    a.download=file;
    a.click();
    setTimeout(()=>URL.revokeObjectURL(a.href),5000);
  }
  function exportResult(kind) {
    const im=current(), parent=original(im);
    const id=(parent??im).cat??(parent??im).idx??"upload";
    const file="Seyir_"+String(id).replace(/[^a-z0-9]+/gi,"_");
    if(kind==="csv"){
      const rows=[["source","model","direction",...names,"framing"],
        ...im.scores.map((x,i)=>[id,"DenseNet121 D4",labels[i],...x,framingLabel(im)])];
      return download(file+".csv","\uFEFF"+rows.map(row=>row.join(",")).join("\r\n"),"text/csv;charset=utf-8");
    }
    const ranked=rank(im,s.angle);
    const html=`<!doctype html><html lang="tr"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
      <title>Seyir · ${title(im)}</title><style>
      body{max-width:700px;margin:4% auto;padding:0 20px;font:15px/1.5 system-ui;color:#192333}header{display:flex;gap:10px;align-items:center;font-size:25px;font-weight:bold;background:#080c12;padding:12px 20px;color:white}
      header svg{width:40px}img{width:min(36vw,245px);aspect-ratio:1;object-fit:contain;background:black;float:right;margin:0 0 18px 20px;transform:rotate(-${s.angle%4*90}deg)}
      h1{font-size:28px;line-height:1.2}section{clear:both;display:flex;justify-content:space-between;border-bottom:1px solid #dde2e8;padding:6px 0}footer{font-size:12px;margin:20px 0;color:#455061}a{color:inherit}@media print{header{color:black;background:white;padding:0}}</style>
      <header>${logo} Seyir</header><p>${title(im)} · ${framingLabel(im)} · ${s.angle===4?"Dört yönün ortalaması":labels[s.angle]} · ${new Date().toLocaleDateString("tr-TR")}</p>
      <img src="${im.model_src}" alt="Modelin gördüğü alan"><h1>${names[ranked[0].k]}</h1><p>${descriptions[ranked[0].k]}</p>
      ${ranked.map(({p,k})=>`<section>${names[k]} <b>${pct(p*100)}</b></section>`).join("")}
      <footer>DenseNet121 D4 · Yüksek puanlı tahminler de hatalı olabilir. Görsel, modelin incelediği alanı gösterir.<br>${citation(im)}</footer></html>`;
    download(file+".html",html,"text/html;charset=utf-8");
  }
  function render() {
    const dialog=s.modal||s.busy;
    const body=s.page==="home"?hero()+archive():s.page==="result"?analysis():s.page==="guide"?guide():archive();
    root.innerHTML=`<div class="shell" ${dialog?"inert":""}>${header()}<main>${body}</main>${footer()}</div>
      ${dialog?modal():""}${s.error?`<div class="notice" role="alert"><span></span>${btn("dismiss",icon("close",16),"","Uyarıyı kapat")}</div>`:""}`;
    if(s.error) root.querySelector(".notice span").textContent=s.error;
    const search=root.querySelector("input[type=search]");
    if(search) search.value=s.query;
    if(s.modal==="crop") prepareCrop();
    if(dialog) (root.querySelector(".dismiss") || root.querySelector(".dialog"))?.focus({preventScroll:true});
  }
  const toTop=()=>root.scrollIntoView({block:"start"});
  function submit(payload) {
    if(s.busy) return;
    Object.assign(s,{busy:true,modal:"",error:""});
    render();
    setTriggerValue("image",payload);
    toTop();
  }
  function action(command, origin) {
    const [op,arg]=command.split(":"), n=Number(arg);
    if(s.busy) return;
    s.error="";
    let focus=command;
    if(["help","upload","info","expand","about","sources","privacy","crop","export"].includes(op)){
      if(!s.modal) s.returnTo=command;
      s.modal=op;
    }
    if(op==="close"){s.modal="";focus=s.returnTo;}
    if(op==="nav") Object.assign(s,{page:arg,modal:"",query:"",filter:-1});
    if(op==="prev"||op==="next") s.hero=(s.hero+(op==="prev"?-1:1)+featured.length)%featured.length;
    if(op==="open") {
      const fromCard = s.page==="home" && origin?.closest(".card");
      openResult(n);
      s.fromCard = !!fromCard;
    }
    if(op==="back") s.page=s.back;
    if(op==="angle") s.angle=n;
    if(op==="view") s.modelView=n===1;
    if(op==="all") s.all=!s.all;
    if(op==="tab"||op==="reset") Object.assign(s,{tab:op==="tab"?n:s.tab,filter:-1,query:""});
    if(op==="save"){
      const id=keyOf(gallery[n]);
      if(s.saved.has(id)) s.saved.delete(id);
      else s.saved.add(id);
      try {localStorage.setItem(storage,JSON.stringify([...s.saved]));}
      catch {s.error="Tarayıcı depolaması kapalı. Seçimler yalnızca bu oturumda tutulacak.";}
    }
    if(op==="apply") return root.querySelector(".cropbox").apply();
    if(op==="center") return submit({action:"frame", gallery_index:s.selected, framing:null});
    if(op==="clear"){
      Object.assign(s,{page:"home",selected:0,token:null});
      return submit({action:"clear"});
    }
    if(op==="browse") return root.querySelector("input[type=file]").click();
    if(op==="report"||op==="csv") return exportResult(op);
    if(op==="back"&&s.back==="home"&&s.fromCard) s.restore=true;
    render();
    if(["nav","open","back"].includes(op)) {
      if(op==="back"&&s.restore) {
        s.restore=false;
        root.querySelector(`.card [data-cmd="open:${s.selected}"]`)?.scrollIntoView({block:"center"});
      } else toTop();
    } else if(!s.modal&&focus) root.querySelector(`[data-cmd="${focus}"]`)?.focus({preventScroll:true});
  }
  function file(f) {
    if(!f||s.busy) return;
    s.modal="";
    if(!f.size||f.size>8388608||(f.type&&!["image/jpeg","image/png","image/webp"].includes(f.type))){
      s.error="8 MB veya daha küçük bir JPG, PNG ya da WebP dosyası seç.";
      return render();
    }
    const reader=new FileReader();
    reader.onload=()=>submit({action:"upload",encoded:reader.result.split(",")[1]});
    reader.onerror=()=>{s.error="Fotoğraf okunamadı.";render();};
    reader.readAsDataURL(f);
  }
  root.onclick=e=>{
    if(e.target.classList.contains("veil")) return action("close");
    const item=e.target.closest("[data-cmd]");
    if(item) action(item.dataset.cmd,item);
  };
  root.oninput=e=>{
    if(e.target.type==="search"){
      s.query=e.target.value;
      root.querySelector(".grid").innerHTML=resultsList();
    }
  };
  root.onchange=e=>{
    if(e.target.type==="file") file(e.target.files?.[0]);
    if(e.target.tagName==="SELECT"){
      s.filter=Number(e.target.value);
      root.querySelector(".grid").innerHTML=resultsList();
    }
  };
  root.ondragover=e=>{e.preventDefault();root.classList.add("drag");};
  root.ondragleave=e=>{if(!root.contains(e.relatedTarget))root.classList.remove("drag");};
  root.ondrop=e=>{e.preventDefault();root.classList.remove("drag");file(e.dataTransfer.files[0]);};
  function key(e) {
    if(!s.modal||s.busy) return;
    if(e.key==="Escape") action("close");
    if(e.key==="Tab"){
      const list=[...root.querySelectorAll(".dialog button,.dialog a,.dialog input,.dialog [tabindex='0']")];
      const active=root.getRootNode().activeElement;
      if(e.shiftKey&&active===list[0]){e.preventDefault();list.at(-1).focus();}
      else if(!e.shiftKey&&active===list.at(-1)){e.preventDefault();list[0].focus();}
    }
  }
  document.addEventListener("keydown",key);
  render();
  return ()=>document.removeEventListener("keydown",key);
}
