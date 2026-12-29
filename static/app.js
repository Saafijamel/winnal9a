const T = {
  fr: {titre: "Win nal9a ?", slogan: "Les produits près de chez vous", chercher: "Chercher autour de moi", ajouter: "+ Ajouter une épicerie ici", partager: "Partager sur WhatsApp", installer: "Installer l’application", comment: "Comment ça marche ?", etapes: "Choisissez un produit, cherchez autour de vous, puis signalez sur place.", note: "Informations de citoyens, non vérifiées.", choisir: "Choisissez un produit, puis lancez la recherche.", attente: "Recherche...", vide: "aucun commerce trouvé", dispo: "Disponible", fini: "Fini", sans: "Pas d’info récente", min: "min", route: "Itinéraire", envoyer: "Envoyer à un proche", merci: "Merci, votre signalement aide vos voisins.", nom: "Nom de l’épicerie où vous êtes :", position: "Autorisez la localisation.", erreur: "Erreur, réessayez.", e403: "Vous devez être près du commerce.", e429: "Attendez 30 secondes.", compte: "Signalements récents", premier: "Soyez le premier à signaler.", installIOS: "Appuyez sur Partager (⬆️) en bas de Safari, puis sur « Sur l’écran d’accueil ».", installAndroid: "Appuyez sur le menu (⋮) de votre navigateur, puis sur « Installer l’application » ou « Ajouter à l’écran d’accueil ».", installApp: "Ouvrez ce lien dans Chrome ou Safari (pas dans cette appli) pour pouvoir l’installer.", p: ["Sucre", "Café", "Huile subventionnée", "Lait", "Eau en bouteille", "Farine", "Riz"]},
  ar: {titre: "وين نلقى؟", slogan: "المواد إلي تلوج عليها قريب منك", chercher: "لوّج حذايا", ajouter: "+ زيد حانوت هنا", partager: "ابعث على واتساب", installer: "ركّب التطبيق", comment: "كيفاش يخدم؟", etapes: "اختار المادة، لوّج حذاك، وكي توصل للحانوت قول موجودة ولا وفات.", note: "المعلومات من المواطنين وموش مؤكدة.", choisir: "اختار المادة وبعد لوّج.", attente: "قاعدين نلوجو...", vide: "ما لقينا حتى حانوت", dispo: "موجودة", fini: "وفات", sans: "ما فماش خبر جديد", min: "دقيقة", route: "الثنية", envoyer: "ابعثها لصاحبك", merci: "يعيشك، عاونت جيرانك.", nom: "اسم الحانوت إلي إنت فيه:", position: "اسمح بتحديد الموقع.", erreur: "صار مشكل، عاود جرب.", e403: "لازمك تكون قريب من الحانوت.", e429: "استنى 30 ثانية.", compte: "الإعلامات الأخيرة", premier: "كون أول واحد يعلم.", installIOS: "دوس على زر المشاركة (⬆️) تحت في Safari، وبعد اختار «إضافة إلى الشاشة الرئيسية».", installAndroid: "دوس على قائمة المتصفح (⋮) وبعد اختار «تثبيت التطبيق» ولا «إضافة إلى الشاشة الرئيسية».", installApp: "حل هاذا الرابط في Chrome ولا Safari (موش في هاذي الأبليكاسيون) باش تنجم تثبت التطبيق.", p: ["سكر", "قهوة", "زيت مدعم", "حليب", "ماء معدني", "فارينة", "روز"]},
  en: {titre: "Win nal9a?", slogan: "Find products near you", chercher: "Search around me", ajouter: "+ Add a shop here", partager: "Share on WhatsApp", installer: "Install the app", comment: "How does it work?", etapes: "Pick a product, search around you, then report when you are at the shop.", note: "Citizen reports, not verified.", choisir: "Pick a product, then search.", attente: "Searching...", vide: "no shop found", dispo: "Available", fini: "Sold out", sans: "No recent report", min: "min", route: "Directions", envoyer: "Send to a friend", merci: "Thanks, you helped your neighbours.", nom: "Name of the shop you are in:", position: "Please allow location access.", erreur: "Something went wrong, try again.", e403: "You must be near the shop.", e429: "Wait 30 seconds.", compte: "Recent reports", premier: "Be the first to report.", installIOS: "Tap Share (⬆️) at the bottom of Safari, then “Add to Home Screen”.", installAndroid: "Tap your browser’s menu (⋮), then “Install app” or “Add to Home screen”.", installApp: "Open this link in Chrome or Safari (not inside this app) to install it.", p: ["Sugar", "Coffee", "Subsidised oil", "Milk", "Bottled water", "Flour", "Rice"]}
};
const $ = id => document.getElementById(id);
const boutons = [...document.querySelectorAll("#produits button")];
let langue = "ar", produit = boutons[0].dataset.p, pos, carte, marques;
try { langue = localStorage.getItem("langue2") || "ar"; } catch (e) {}
if (!T[langue]) langue = "fr";
const t = cle => T[langue][cle];
const nomProduit = () => t("p")[boutons.findIndex(b => b.dataset.p === produit)];
function el(tag, texte, parent) { const e = document.createElement(tag); e.textContent = texte; if (parent) parent.append(e); return e; }

if (window.L) {
  carte = L.map("carte").setView([36.8, 10.18], 8);
  L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {maxZoom: 19, attribution: "© OpenStreetMap"}).addTo(carte);
  marques = L.layerGroup().addTo(carte);
} else $("carte").hidden = true;

function traduire() {
  document.documentElement.lang = langue;
  document.documentElement.dir = langue === "ar" ? "rtl" : "ltr";
  document.querySelectorAll("[data-t]").forEach(e => e.textContent = t(e.dataset.t));
  boutons.forEach((b, i) => { b.querySelector("span").textContent = t("p")[i]; b.setAttribute("aria-pressed", b.dataset.p === produit); });
  document.querySelectorAll("#langues button").forEach(b => b.setAttribute("aria-pressed", b.dataset.l === langue));
  if (pos) charger(); else $("info").textContent = t("choisir");
  compter();
}
async function envoyer(url, corps) {
  const r = await fetch(url, {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(corps)});
  if (!r.ok) alert(r.status === 403 ? t("e403") : r.status === 429 ? t("e429") : t("erreur"));
  return r.ok;
}
function whatsapp(texte) { window.open("https://wa.me/?text=" + encodeURIComponent(texte + " " + location.origin), "_blank", "noopener"); }

async function charger() {
  $("info").textContent = t("attente");
  try {
    const r = await fetch("/api/commerces?" + new URLSearchParams({...pos, produit}));
    if (!r.ok) throw new Error();
    const d = await r.json();
    $("liste").replaceChildren();
    $("ajouter").hidden = false;
    $("info").textContent = d.quartier + " : " + (d.commerces.length ? nomProduit() : t("vide"));
    if (carte) {
      marques.clearLayers();
      L.circleMarker([pos.lat, pos.lon], {radius: 9, color: "#fff", fillColor: "#0b4f9c", fillOpacity: 1}).addTo(marques);
      carte.setView([pos.lat, pos.lon], 15);
    }
    for (const c of d.commerces) {
      const etat = c.etat ? t(c.etat) + " · " + c.min + " " + t("min") : t("sans");
      const li = el("li", "", $("liste"));
      li.className = c.etat || "";
      el("strong", c.nom, li);
      el("div", c.m + " m · " + etat, li);
      const zone = el("div", "", li);
      zone.className = "boutons";
      for (const e of ["dispo", "fini"]) {
        const b = el("button", t(e), zone);
        if (e === "dispo") b.className = "ok";
        b.onclick = async () => {
          if (await envoyer("/api/signaler", {...pos, commerce: c.id, produit, etat: e})) { await charger(); compter(); $("info").textContent = t("merci"); }
        };
      }
      const a = el("a", t("route"), zone);
      a.href = "https://www.google.com/maps/dir/?api=1&destination=" + c.lat + "," + c.lon;
      a.target = "_blank"; a.rel = "noopener";
      if (c.etat === "dispo") el("button", t("envoyer"), zone).onclick = () => whatsapp(nomProduit() + " · " + c.nom + " · " + etat);
      if (carte) L.circleMarker([c.lat, c.lon], {radius: 11, color: "#fff", weight: 3, fillOpacity: 1,
        fillColor: c.etat === "dispo" ? "#14794a" : c.etat === "fini" ? "#c22f35" : "#5b7699"})
        .bindPopup(el("b", c.nom + " · " + etat)).addTo(marques);
    }
  } catch (e) { $("info").textContent = t("erreur"); }
}
async function compter() {
  try {
    const d = await (await fetch("/api/compteur")).json();
    $("compteur").textContent = d.n ? t("compte") + " : " + d.n : t("premier");
  } catch (e) {}
}
boutons.forEach(b => b.onclick = () => { produit = b.dataset.p; traduire(); });
document.querySelectorAll("#langues button").forEach(b => b.onclick = () => {
  langue = b.dataset.l;
  try { localStorage.setItem("langue2", langue); } catch (e) {}
  traduire();
});
$("go").onclick = () => {
  $("info").textContent = t("attente");
  navigator.geolocation.getCurrentPosition(
    p => { pos = {lat: p.coords.latitude, lon: p.coords.longitude}; charger(); },
    () => { $("info").textContent = t("position"); },
    {enableHighAccuracy: true, timeout: 15000});
};
$("ajouter").onclick = async () => {
  const nom = prompt(t("nom"));
  if (nom && await envoyer("/api/commerce", {...pos, nom})) charger();
};
$("partager").onclick = () => whatsapp(t("titre") + " " + t("slogan"));
let invite;
const enAppli = /FBAN|FBAV|Instagram|Line\/|Messenger/i.test(navigator.userAgent);
const surIOS = /iphone|ipad|ipod/i.test(navigator.userAgent) && !window.MSStream;
const dejaInstalle = window.matchMedia("(display-mode: standalone)").matches || navigator.standalone === true;
// Chrome/Edge/Samsung Internet sur Android proposent cet événement ; Safari iOS et les
// navigateurs intégrés (WhatsApp, Instagram...) ne le déclenchent jamais, d'où le repli
// sur des instructions manuelles ci-dessous pour que le bouton serve sur tous les téléphones.
addEventListener("beforeinstallprompt", e => { e.preventDefault(); invite = e; });
addEventListener("appinstalled", () => { $("installer").hidden = true; });
if (!dejaInstalle) $("installer").hidden = false;
$("installer").onclick = () => {
  if (invite) { invite.prompt(); invite = null; return; }
  alert(enAppli ? t("installApp") : surIOS ? t("installIOS") : t("installAndroid"));
};
if ("serviceWorker" in navigator) navigator.serviceWorker.register("/sw.js");
traduire();
