const SUPERS_COMP = ["Ahorramas","Alcampo","Aldi","Carrefour","Dia","El Corte Inglés","Lidl","Mercadona"];
const IGNORAR_ING = new Set(["agua","sal","pimienta","pimienta negra","hielo"]);
const SECCIONES_PROHIBIDAS = /(mascota|perro|gato|bazar|hogar|menaje|utensilio|ferreter|papeler|juguete|perfumer|droguer|limpieza|bebida|alcohol|cerveza|vino)/i;
const PALABRAS_TRAMPA = /\b(perro|perros|mascota|nudos|chocolate|kinder|sorpresa|papa noel|navidad|tocino de cielo|postre|flan|natillas|patatas fritas|fritas|paja|chips|snack|aperitivo|prensa|cortador|rallador|pelador|sin hueso|deshuesad|sabor|aroma|zumo|nectar|refresco|bebida|batido|brik|lata|botella|isotonic|energ|fregasuelos|ambientador|suavizante|detergente|gel|champu|colonia)\b/;

const MAPA_CULINARIO = [
  [/\bmiga\s+de\s+pan\b/g, "pan barra"],
  [/\bdientes?\s+de\s+ajo\b/g, "ajo"],
  [/\bhuesos?\s+de\s+(ternera|vacuno|jamon|caña|espinazo)\b/g, "hueso cocido"],
  [/\bchorizo\s+fresco\b/g, "chorizo"],
  [/\bgarbanzos?\s+cocidos?\s+en\s+conserva\b/g, "garbanzo cocido"],
  [/\baceite\s+de\s+oliva\s+virgen\s+extra\b/g, "aceite oliva virgen extra"],
  [/\bharina\s+de\s+trigo\b/g, "harina trigo"]
];

const STOP_COMP = new Set([
  "de","del","la","el","los","las","en","con","sin","y","a","al","para","por","un","una","unos","unas",
  "g","gr","kg","ml","l","cl","cc","ud","uds","unidad","unidades","cucharada","cucharadas","cucharadita","cucharaditas",
  "sopero","sopera","soperas","taza","tazas","vaso","vasos","pizca","pizcas","chorrito","diente","dientes",
  "ramita","ramitas","hoja","hojas","rodaja","rodajas","loncha","lonchas","trozo","trozos","filete","filetes",
  "fresco","fresca","frescos","frescas","rallado","rallada","picado","picada","troceado","troceada","cocido","cocida",
  "grande","grandes","mediano","mediana","pequeno","pequena","gusto","opcional","aprox","racion","pieza","cocido","albondigas",
  "hacendado","bosque","verde","deliplus","carrefour","dia","auchan","alcampo","milbona","alipende","aliada","corte","ingles","milsani","gutbio"
]);

const SIN_COMP = {
  "entrecot":["entrecote","entrecotte"], "entrecote":["entrecot"],
  "espagueti":["spaghetti","spaguetti"], "spaghetti":["espagueti"],
  "mahonesa":["mayonesa"], "mayonesa":["mahonesa"],
  "patata":["papa"], "papa":["patata"],
  "judia":["alubia","habichuela","fabes","fabas"], "alubia":["judia","habichuela","fabes","fabas"], "fabes":["fabas","alubia","judia"],
  "carne":["carne","carnes","solomillo","solomillos","lomo","lomos","lomo alto","lomo bajo","lomo embuchado","cinta de lomo","tapa","babilla","cadera","tapilla","redondo","contra","aguja","morcillo","jarrete","carrillera","carrilleras","carrillada","carrilladas","entrana","falda","rabo","secreto","presa","pluma","lagarto","costillar","costilla","costillas","panceta","codillo","jamon","paleta","cordero","cabrito","pollo","pavo","gallina","codorniz","codornices","perdiz","perdices","liebre","venado","potro","caballo","ternera","vacuno","buey","cerdo","iberico","chuleton","entrecot","churrasco","pechuga","pechugas","muslo","muslos","contramuslo","contramuslos","alitas","magro","conejo"], "carnes":["carne","carnes","solomillo","solomillos","lomo","lomos","lomo alto","lomo bajo","lomo embuchado","cinta de lomo","tapa","babilla","cadera","tapilla","redondo","contra","aguja","morcillo","jarrete","carrillera","carrilleras","carrillada","carrilladas","entrana","falda","rabo","secreto","presa","pluma","lagarto","costillar","costilla","costillas","panceta","codillo","jamon","paleta","cordero","cabrito","pollo","pavo","gallina","codorniz","codornices","perdiz","perdices","liebre","venado","potro","caballo","ternera","vacuno","buey","cerdo","iberico","chuleton","entrecot","churrasco","pechuga","pechugas","muslo","muslos","contramuslo","contramuslos","alitas","magro","conejo"], "pescado":["pescado","pescados","sardina","sardinas","boqueron","boquerones","anchoa","anchoas","jurel","jureles","chicharro","chicharros","atun","bonito","salmon","salmones","arenque","arenques","pez espada","emperador","anguila","anguilas","merluza","merluzas","pescadilla","pescadillas","bacalao","bacalaos","lenguado","lenguados","gallo","gallos","rape","rapes","rodaballo","rodaballos","besugo","besugos","abadejo","abadejos","dorada","doradas","lubina","lubinas","gallineta","gallinetas","trucha","truchas","caballa","caballas","melva","corvina","rosada","mero","halibut","panga","fletan"], "pescados":["pescado","pescados","sardina","sardinas","boqueron","boquerones","anchoa","anchoas","jurel","jureles","chicharro","chicharros","atun","bonito","salmon","salmones","arenque","arenques","pez espada","emperador","anguila","anguilas","merluza","merluzas","pescadilla","pescadillas","bacalao","bacalaos","lenguado","lenguados","gallo","gallos","rape","rapes","rodaballo","rodaballos","besugo","besugos","abadejo","abadejos","dorada","doradas","lubina","lubinas","gallineta","gallinetas","trucha","truchas","caballa","caballas","melva","corvina","rosada","mero","halibut","panga","fletan"], "marisco":["marisco","mariscos","gamba","gambas","gambita","gambitas","gambon","gambones","langostino","langostinos","langosta","langostas","camaron","camarones","carabinero","carabineros","bogavante","bogavantes","centollo","centollos","necora","necoras","buey de mar","cangrejo","cangrejos","percebe","percebes","almeja","almejas","mejillon","mejillones","berberecho","berberechos","navaja","navajas","vieira","vieiras","zamburina","zamburinas","ostra","ostras","coquina","coquinas","chirla","chirlas","cigala","cigalas"], "mariscos":["marisco","mariscos","gamba","gambas","gambita","gambitas","gambon","gambones","langostino","langostinos","langosta","langostas","camaron","camarones","carabinero","carabineros","bogavante","bogavantes","centollo","centollos","necora","necoras","buey de mar","cangrejo","cangrejos","percebe","percebes","almeja","almejas","mejillon","mejillones","berberecho","berberechos","navaja","navajas","vieira","vieiras","zamburina","zamburinas","ostra","ostras","coquina","coquinas","chirla","chirlas","cigala","cigalas"], "fruta":["fruta", "frutas", "naranja", "naranjas", "mandarina", "mandarinas", "limon", "limones", "lima", "limas", "pomelo", "pomelos", "manzana", "manzanas", "pera", "peras", "melocoton", "melocotones", "nectarina", "nectarinas", "albaricoque", "albaricoques", "cereza", "cerezas", "ciruela", "ciruelas", "fresa", "fresas", "frambuesa", "frambuesas", "arandano", "arandanos", "mora", "moras", "uva", "uvas", "sandia", "sandias", "melon", "melones", "higo", "higos", "granada", "granadas", "caqui", "caquis", "platano", "platanos", "piña", "piñas", "mango", "mangos", "kiwi", "kiwis", "papaya", "papayas", "maracuya", "maracuyas", "chirimoya", "chirimoyas", "coco", "cocos"], "frutas":["fruta", "frutas", "naranja", "naranjas", "mandarina", "mandarinas", "limon", "limones", "lima", "limas", "pomelo", "pomelos", "manzana", "manzanas", "pera", "peras", "melocoton", "melocotones", "nectarina", "nectarinas", "albaricoque", "albaricoques", "cereza", "cerezas", "ciruela", "ciruelas", "fresa", "fresas", "frambuesa", "frambuesas", "arandano", "arandanos", "mora", "moras", "uva", "uvas", "sandia", "sandias", "melon", "melones", "higo", "higos", "granada", "granadas", "caqui", "caquis", "platano", "platanos", "piña", "piñas", "mango", "mangos", "kiwi", "kiwis", "papaya", "papayas", "maracuya", "maracuyas", "chirimoya", "chirimoyas", "coco", "cocos"], "verdura":["verdura", "verduras", "lechuga", "lechugas", "espinaca", "espinacas", "acelga", "acelgas", "rucula", "ruculas", "escarola", "escarolas", "endibia", "endibias", "col", "coles", "repollo", "repollos", "lombarda", "lombardas", "col rizada", "coles rizadas", "tomate", "tomates", "pepino", "pepinos", "pimiento rojo", "pimientos rojos", "pimiento verde", "pimientos verdes", "pimiento amarillo", "pimientos amarillos", "calabacin", "calabacines", "calabaza", "calabazas", "berenjena", "berenjenas", "brocoli", "brocolis", "coliflor", "coliflores", "alcachofa", "alcachofas", "coles de bruselas", "zanahoria", "zanahorias", "cebolla", "cebollas", "cebolleta", "cebolletas", "ajo", "ajos", "puerro", "puerros", "patata", "patatas", "boniato", "boniatos", "batata", "batatas", "remolacha", "remolachas", "rabano", "rabanos", "rabanito", "rabanitos", "nabo", "nabos", "apio", "apios", "esparrago verde", "esparragos verdes", "esparrago blanco", "esparragos blancos", "judia verde", "judias verdes", "vaina", "vainas", "guisante", "guisantes", "tirabeque", "tirabeques", "haba", "habas", "habita", "habitas", "champiñon", "champiñones", "seta", "setas"], "verduras":["verdura", "verduras", "lechuga", "lechugas", "espinaca", "espinacas", "acelga", "acelgas", "rucula", "ruculas", "escarola", "escarolas", "endibia", "endibias", "col", "coles", "repollo", "repollos", "lombarda", "lombardas", "col rizada", "coles rizadas", "tomate", "tomates", "pepino", "pepinos", "pimiento rojo", "pimientos rojos", "pimiento verde", "pimientos verdes", "pimiento amarillo", "pimientos amarillos", "calabacin", "calabacines", "calabaza", "calabazas", "berenjena", "berenjenas", "brocoli", "brocolis", "coliflor", "coliflores", "alcachofa", "alcachofas", "coles de bruselas", "zanahoria", "zanahorias", "cebolla", "cebollas", "cebolleta", "cebolletas", "ajo", "ajos", "puerro", "puerros", "patata", "patatas", "boniato", "boniatos", "batata", "batatas", "remolacha", "remolachas", "rabano", "rabanos", "rabanito", "rabanitos", "nabo", "nabos", "apio", "apios", "esparrago verde", "esparragos verdes", "esparrago blanco", "esparragos blancos", "judia verde", "judias verdes", "vaina", "vainas", "guisante", "guisantes", "tirabeque", "tirabeques", "haba", "habas", "habita", "habitas", "champiñon", "champiñones", "seta", "setas"], "gamba":["gambon","langostino"], "cebolla":["cebolleta"], "champinon":["champinones","champiñon","champiñones"], "champiñon":["champiñones","champinon","champinones"], "champinones":["champinon","champiñon","champiñones"], "champiñones":["champiñon","champinon","champinones"], "champinon":["champinones"], "champinones":["champinon"],
  "garbanzo":["garbanzos"], "fideo":["fideos"], "huevo":["huevos"]
};

function normC(s) { return String(s || "").toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "").trim(); }
function singC(w) {
  if (w.endsWith("ces") && w.length > 4) return w.slice(0, -3) + "z";
  if (w.endsWith("es") && w.length > 4 && !/[aeiou]es$/.test(w)) return w.slice(0, -2);
  if (w.endsWith("s") && w.length > 3 && !w.endsWith("ss")) return w.slice(0, -1);
  return w;
}
function extraerClavesIngrediente(texto) {
  let limpio = normC(texto)
    .replace(/\([^)]*\)/g, " ")
    .replace(/\b(para|del|de la|de los|de las)\s+(el\s+|la\s+|los\s+|las\s+)?(cocido|albondigas|sofrito|guiso|salsa|caldo|relleno|decorar|servir|acompanar).*$/g, " ")
    .replace(/\b\d+(?:[.,]\d+)?\s*(?:\/\s*\d+)?\s*(?:kg|g|gr|ml|l|cl|cc|ud|uds|unidades?)?\b/g, " ")
    .replace(/[^a-z0-9\s]/g, " ");
  MAPA_CULINARIO.forEach(([rx, rep]) => { limpio = limpio.replace(rx, rep); });
  return limpio.split(/\s+/).filter(w => w.length >= 2 && !/^\d+$/.test(w) && !STOP_COMP.has(w));
}
function palabraCoincide(textoNorm, palabra) {
  const base = singC(palabra);
  const variantes = new Set([palabra, base, ...(SIN_COMP[palabra] || []), ...(SIN_COMP[base] || [])]);
  for (const v of variantes) {
    const esc = v.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
    if (new RegExp(`(?:^|[^a-z0-9])${esc}(?:s|es)?(?:$|[^a-z0-9])`).test(textoNorm)) return true;
  }
  return false;
}
let __csIdx = null;
let __csIdxLen = -1;
let __csCache = {};

function asegurarIndiceCompSuper() {
  const lista = (typeof productos !== "undefined" ? productos : []);
  if (__csIdx && __csIdxLen === lista.length) return __csIdx;

  const idx = {};
  SUPERS_COMP.forEach(s => { idx[s] = Object.create(null); });

  for (let i = 0; i < lista.length; i++) {
    const p = lista[i];
    if (!p || !p.precio || p.precio <= 0 || !idx[p.supermercado]) continue;
    const sec = normC(p.seccion || "");
    const pn = normC(p.producto);
    if (typeof estadoComp !== 'undefined' && estadoComp.modo === 'receta' && (SECCIONES_PROHIBIDAS.test(sec) || (PALABRAS_TRAMPA.test(pn) && !/\bpimenton\b/.test(pn)))) continue;

    const toks = extraerClavesIngrediente(pn);
    if (!toks.length) continue;

    const tokSet = new Set();
    toks.forEach(w => {
      const b = singC(w);
      tokSet.add(w);
      tokSet.add(b);
      (SIN_COMP[w] || []).forEach(v => tokSet.add(v));
      (SIN_COMP[b] || []).forEach(v => tokSet.add(v));
    });

    const entry = { p, pn, toks, tokSet };
    const dic = idx[p.supermercado];
    tokSet.forEach(tok => {
      let arr = dic[tok];
      if (!arr) { arr = []; dic[tok] = arr; }
      if (arr[arr.length - 1] !== entry) arr.push(entry);
    });
  }

  __csIdx = idx;
  __csIdxLen = lista.length;
  __csCache = {};
  return idx;
}

function puntuarEntryParaIngrediente(entry, claves) {
  const nucleo = claves[0];
  const baseNuc = singC(nucleo);
  const posNucleo = entry.toks.findIndex(w => {
    const bw = singC(w);
    return w === nucleo || bw === baseNuc || (SIN_COMP[nucleo] && SIN_COMP[nucleo].includes(w)) || (SIN_COMP[baseNuc] && SIN_COMP[baseNuc].includes(bw));
  });
  if (posNucleo === -1 || posNucleo > 2) return -1;

  let puntos = (posNucleo === 0) ? 100 : 75;
  for (let i = 1; i < claves.length; i++) {
    const ex = claves[i];
    if (entry.tokSet.has(ex) || entry.tokSet.has(singC(ex))) puntos += 30;
  }
  const secNorm = normC(entry.p.seccion || entry.p.categoria || "");
  if (/(fruta|verdura|fresc|carnic|pescad|hortaliza)/.test(secNorm)) puntos += 85;
  if (/(bebida|zumo|refresco|lacteo|yogur|dulce|limpieza|droguer|perfumer)/.test(secNorm) && !["leche","yogur","queso","nata","mantequilla","vino","cerveza","caldo","zumo"].includes(baseNuc)) puntos -= 120;
  if (/(zumo|nectar|refresco|bebida|batido|brik|lata|botella|yogur|helado|mermelada|infusion|caramelo|sabor|aroma)/.test(entry.pn) && !["zumo","refresco","bebida","batido","yogur","helado","mermelada","infusion","pimenton"].includes(baseNuc)) puntos -= 110;
  if (nucleo === "ajo" && entry.tokSet.has("polvo")) puntos -= 40;
  if (claves.length === 1 && /(salsa|pizza|crema|caldo|sopa|potito|galleta|precocinad)/.test(entry.pn) && !["salsa","caldo","crema"].includes(nucleo)) puntos -= 60;
  return puntos;
}

function puntuarProductoParaIngrediente(prod, claves) {
  const pn = normC(prod.producto);
  const toks = extraerClavesIngrediente(pn);
  const tokSet = new Set(toks.flatMap(w => [w, singC(w)]));
  return puntuarEntryParaIngrediente({ p: prod, pn, toks, tokSet }, claves);
}

function buscarMejorProductoEnSuper(claves, sup, modo, fijado) {
  if (fijado) return fijado;
  if (!claves.length) return null;
  const idx = asegurarIndiceCompSuper();
  const cacheKey = sup + "|" + modo + "|" + claves.join("_");
  if (Object.prototype.hasOwnProperty.call(__csCache, cacheKey)) return __csCache[cacheKey];

  const dic = idx[sup];
  if (!dic) return null;
  const nuc = claves[0];
  const base = singC(nuc);
  const vars = [nuc, base, ...(SIN_COMP[nuc] || []), ...(SIN_COMP[base] || [])];
  const poolSet = new Set();
  vars.forEach(v => { (dic[v] || []).forEach(e => poolSet.add(e)); });

  let mejorScore = 0, candidatos = [];
  poolSet.forEach(entry => {
    const sc = puntuarEntryParaIngrediente(entry, claves);
    if (sc <= 0) return;
    if (sc > mejorScore) { mejorScore = sc; candidatos = [entry.p]; }
    else if (sc === mejorScore) candidatos.push(entry.p);
  });

  if (!candidatos.length) { __csCache[cacheKey] = null; return null; }
  const val = p => (modo === "unidad" && p.precio_unidad > 0) ? p.precio_unidad : p.precio;
  candidatos.sort((a, b) => val(a) - val(b));
  __csCache[cacheKey] = candidatos[0];
  return candidatos[0];
}

let estadoComp = { modo: "", recetaId: "", recetaTitulo: "", cestaProd: [], items: [], fijados: {}, excluidos: {} };

function abrirModalElegirMiRecetaComp() {
  const recs = [...(typeof misRecetas !== "undefined" ? misRecetas : [])].sort((a, b) => (a.titulo || "").localeCompare(b.titulo || "", "es"));
  const b = document.getElementById("modalRecetaBody");
  if (!b) return;
  b.replaceChildren();

  const head = document.createElement("div");
  head.style.cssText = "display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;";
  const tit = document.createElement("h3"); tit.style.cssText = "font-size:16px;margin:0;"; tit.textContent = "🍲 Elige una receta de Mis recetas";
  const bx = document.createElement("button"); bx.type = "button"; bx.textContent = "✕"; bx.style.cssText = "border:none;background:none;font-size:20px;cursor:pointer;";
  bx.onclick = () => cerrarModalReceta();
  head.append(tit, bx); b.appendChild(head);

  const cont = document.createElement("div");
  cont.style.cssText = "display:flex;flex-direction:column;gap:6px;max-height:65vh;overflow-y:auto;";
  if (!recs.length) {
    const p = document.createElement("p"); p.style.cssText = "color:#64748b;font-size:13px;";
    p.textContent = "Aún no tienes recetas guardadas en Mis recetas.";
    cont.appendChild(p);
  }
  recs.forEach(r => {
    const wrap = document.createElement("div");
    wrap.style.cssText = "position:relative;display:flex;align-items:center;border:1px solid #bfdbfe;border-radius:7px;background:#eff6ff;flex-shrink:0;overflow:hidden;";
    const row = document.createElement("div");
    row.style.cssText = "flex:1;min-width:0;padding:7px 26px 7px 10px;cursor:pointer;font-size:13px;font-weight:700;color:#1e3a8a;white-space:nowrap;overflow-x:auto;scrollbar-width:none;";
    row.textContent = r.titulo + " (" + (r.ingredientes || []).length + " ing.)";
    const flecha = document.createElement("span");
    flecha.textContent = "›";
    flecha.style.cssText = "position:absolute;right:0;top:0;bottom:0;display:flex;align-items:center;padding:0 8px 0 12px;background:linear-gradient(90deg,rgba(239,246,255,0),#eff6ff 35%);color:#1d4ed8;font-size:18px;font-weight:900;pointer-events:none;";
    row.addEventListener("scroll", () => {
      const alFinal = row.scrollLeft + row.clientWidth >= row.scrollWidth - 4;
      flecha.style.display = alFinal ? "none" : "flex";
    }, { passive: true });
    let movido = false;
    row.addEventListener("touchstart", () => { movido = false; }, { passive: true });
    row.addEventListener("touchmove", () => { movido = true; }, { passive: true });
    row.onclick = () => {
      if (movido) return;
      cerrarModalReceta();
      seleccionarRecetaParaComparar(r);
    };
    wrap.append(row, flecha);
    cont.appendChild(wrap);
    requestAnimationFrame(() => {
      if (row.scrollWidth <= row.clientWidth + 2) flecha.style.display = "none";
    });
  });
  b.appendChild(cont);
  document.getElementById("modalReceta").classList.add("open");
}

function seleccionarRecetaParaComparar(r) {
  if (typeof window.__mcIdxComp !== "undefined") window.__mcIdxComp = null;
  estadoComp = { modo: "receta", recetaId: r.id, recetaTitulo: r.titulo, cestaProd: [], items: [], fijados: {}, excluidos: {} };
  document.getElementById("bloqueCompOpcionesReceta").style.display = "block";
  document.getElementById("bloqueBuscadorCompProductos").style.display = "none";
  recalcularItemsDesdeRecetaComp();
}

function recalcularItemsDesdeRecetaComp() {
  if (estadoComp.modo !== "receta") return;
  const r = (typeof misRecetas !== "undefined" ? misRecetas : []).find(m => String(m.id) === String(estadoComp.recetaId));
  if (!r) return;
  const omitirDesp = document.getElementById("chkOmitirDespensaComp")?.checked;
  const mapaUnicos = new Map(), omitidos = [];

  (r.ingredientes || []).forEach((ing, idx) => {
    const orig = ing.original || ing.producto_busqueda || "";
    const claves = extraerClavesIngrediente(ing.producto_busqueda || orig);
    const nombreBase = (ing.producto_busqueda || "").trim() || claves.join(" ") || orig;
    if (!nombreBase) return;
    if (omitirDesp) {
      if (IGNORAR_ING.has(normC(nombreBase))) { if (!omitidos.includes(nombreBase + " (básico)")) omitidos.push(nombreBase + " (básico)"); return; }
      if (typeof buscarEnDespensa === "function" && buscarEnDespensa(nombreBase)) { if (!omitidos.includes(nombreBase + " (en despensa)")) omitidos.push(nombreBase + " (en despensa)"); return; }
    }
    const claveGrupo = claves[0] || normC(nombreBase);
    if (!mapaUnicos.has(claveGrupo)) mapaUnicos.set(claveGrupo, { idx, orig, nombreBase, claves });
  });

  estadoComp.items = [...mapaUnicos.values()];
  const info = document.getElementById("infoIngredientesComparar");
  info.replaceChildren();
  const tRec = document.createElement("div"); tRec.style.cssText = "font-weight:800;color:#1d4ed8;margin-bottom:3px;";
  tRec.textContent = "🍲 Receta: " + estadoComp.recetaTitulo;
  const p1 = document.createElement("div"); p1.style.cssText = "font-weight:700;color:#0f172a;";
  p1.textContent = "🛒 Ingredientes (" + estadoComp.items.length + "): " + (estadoComp.items.map(a => a.nombreBase).join(", ") || "Ninguno");
  info.append(tRec, p1);
  if (omitidos.length) {
    const p2 = document.createElement("div"); p2.style.cssText = "font-size:11.5px;color:#15803d;margin-top:3px;";
    p2.textContent = "✅ Descontados: " + omitidos.join(", "); info.appendChild(p2);
  }
  document.getElementById("cajaRankingComparar").style.display = estadoComp.items.length ? "block" : "none";
  renderizarRankingComp();
}
function activarModoCompProductos() {
  if (typeof window.__mcIdxComp !== "undefined") window.__mcIdxComp = null;
  if (estadoComp.modo !== "productos") {
    estadoComp = { modo: "productos", recetaId: "", recetaTitulo: "", cestaProd: [], items: [], fijados: {}, excluidos: {} };
  }
  document.getElementById("bloqueCompOpcionesReceta").style.display = "none";
  document.getElementById("bloqueBuscadorCompProductos").style.display = "block";
  document.getElementById("cajaRankingComparar").style.display = "none";
  actualizarContadorCestaComp();
  const inp = document.getElementById("inpBusqCompProd");
  if (inp) { inp.value = ""; inp.focus(); }
  document.getElementById("listaResultadosBusqComp").replaceChildren();
}

function actualizarContadorCestaComp() {
  const num = document.getElementById("numItemsCestaComp");
  if (num) num.textContent = estadoComp.cestaProd.length;
  const info = document.getElementById("infoIngredientesComparar");
  if (info && estadoComp.modo === "productos") {
    info.textContent = estadoComp.cestaProd.length
      ? "🧺 Productos en cesta (" + estadoComp.cestaProd.length + "): " + estadoComp.cestaProd.map(p => p.producto).join(" · ")
      : "Busca productos arriba y pulsa Llevar a cesta hasta completar tu lista.";
  }
}

function buscarProductosParaCestaComp() {
  const inp = document.getElementById("inpBusqCompProd");
  const cont = document.getElementById("listaResultadosBusqComp");
  if (!inp || !cont) return;
  cont.replaceChildren();
  const claves = extraerClavesIngrediente(inp.value);
  if (!claves.length) return;
  const lista = (typeof productos !== "undefined" ? productos : []);
  const hits = [];
  for (let i = 0; i < lista.length; i++) {
    const p = lista[i];
    if (!p || !p.precio || p.precio <= 0) continue;
    const pn = normC(p.producto);
    if (claves.every(c => palabraCoincide(pn, c))) {
      const sc = puntuarProductoParaIngrediente(p, claves);
      hits.push({ p, sc: sc > 0 ? sc : 10 });
    }
  }
  hits.sort((a, b) => b.sc - a.sc || a.p.precio - b.p.precio);
  const top = hits.slice(0, 35);
  if (!top.length) {
    const empty = document.createElement("div"); empty.style.cssText = "padding:8px;font-size:12.5px;color:#64748b;";
    empty.textContent = "Sin productos encontrados."; cont.appendChild(empty); return;
  }
  top.forEach(h => {
    const row = document.createElement("div");
    row.style.cssText = "display:flex;justify-content:space-between;align-items:center;gap:8px;padding:7px 8px;border-bottom:1px solid #e2e8f0;background:#fff;font-size:12.5px;";
    const izq = document.createElement("div"); izq.style.cssText = "flex:1;min-width:0;";
    const nom = document.createElement("div"); nom.style.cssText = "font-weight:700;color:#0f172a;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;"; nom.textContent = h.p.producto;
    const sub = document.createElement("div"); sub.style.cssText = "font-size:11.5px;font-weight:600;color:#1e3a8a;"; sub.textContent = h.p.supermercado + " · " + h.p.precio.toFixed(2).replace(".", ",") + " €";
    izq.append(nom, sub);
    const btn = document.createElement("button"); btn.type = "button";
    btn.style.cssText = "background:#0056b3;color:#fff;border:none;border-radius:6px;padding:5px 8px;font-size:11.5px;font-weight:700;white-space:nowrap;cursor:pointer;";
    btn.textContent = "+ Llevar a cesta";
    btn.onclick = () => { estadoComp.cestaProd.push(h.p); btn.textContent = "✅ Añadido"; btn.style.background = "#16a34a"; actualizarContadorCestaComp(); };
    row.append(izq, btn); cont.appendChild(row);
  });
}

function finalizarBusquedasCompProductos() {
  if (!estadoComp.cestaProd.length) { alert("Añade al menos un producto a la cesta antes de finalizar."); return; }
  document.getElementById("bloqueBuscadorCompProductos").style.display = "none";
  estadoComp.fijados = {};
  estadoComp.items = estadoComp.cestaProd.map((p, idx) => {
    const claves = extraerClavesIngrediente(p.producto);
    estadoComp.fijados[p.supermercado + "_" + idx] = p;
    return { idx, orig: p.producto, nombreBase: claves.join(" ") || p.producto, claves };
  });
  document.getElementById("cajaRankingComparar").style.display = "block";
  renderizarRankingComp();
}
function abrirCambioProductoComp(itemIdx, sup) {
  const item = estadoComp.items.find(x => x.idx === itemIdx); if (!item) return;
  const claveFij = sup + "_" + itemIdx;
  const todosSup = (typeof productos !== "undefined" ? productos : [])
    .filter(p => p && p.supermercado === sup && p.precio > 0 && (typeof estadoComp === 'undefined' || estadoComp.modo !== 'receta' || !SECCIONES_PROHIBIDAS.test(normC(p.seccion || ""))))
    .sort((a, b) => a.precio - b.precio);

  const b = document.getElementById("modalRecetaBody"); if (!b) return;
  b.replaceChildren();

  const head = document.createElement("div");
  head.style.cssText = "display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;";
  const tit = document.createElement("h3");
  tit.style.cssText = "font-size:15.5px;margin:0;";
  tit.textContent = "🔄 Elegir en " + sup;
  const bx = document.createElement("button");
  bx.type = "button"; bx.textContent = "✕";
  bx.style.cssText = "border:none;background:none;font-size:20px;cursor:pointer;";
  bx.onclick = () => cerrarModalReceta();
  head.append(tit, bx);
  b.appendChild(head);

  const subInfo = document.createElement("div");
  subInfo.style.cssText = "font-size:11.5px;color:#475569;margin-bottom:6px;";
  subInfo.textContent = "Original: " + item.orig;
  b.appendChild(subInfo);

  const barra = document.createElement("div");
  barra.style.cssText = "display:flex;gap:6px;margin-bottom:8px;";
  const inp = document.createElement("input");
  inp.type = "search";
  inp.placeholder = "Buscar otro producto en " + sup + "...";
  inp.value = item.nombreBase || item.orig || "";
  inp.style.cssText = "flex:1;padding:7px 9px;border:1px solid #cbd5e1;border-radius:8px;font-size:13px;";
  const btnAll = document.createElement("button");
  btnAll.type = "button";
  btnAll.textContent = "✕";
  btnAll.title = "Limpiar búsqueda";
  btnAll.style.cssText = "padding:0 10px;border:1px solid #cbd5e1;background:#f8fafc;border-radius:8px;cursor:pointer;font-weight:700;";
  barra.append(inp, btnAll);
  b.appendChild(barra);

  if (estadoComp.fijados[claveFij]) {
    const btnRest = document.createElement("button");
    btnRest.type = "button";
    btnRest.textContent = "↩️ Restaurar selección automática en " + sup;
    btnRest.style.cssText = "width:100%;margin-bottom:8px;padding:6px 8px;border:1px solid #93c5fd;background:#eff6ff;color:#1d4ed8;border-radius:8px;font-size:12px;font-weight:700;cursor:pointer;";
    btnRest.onclick = () => {
      delete estadoComp.fijados[claveFij];
      cerrarModalReceta();
      renderizarRankingComp(sup);
    };
    b.appendChild(btnRest);
  }

  const cont = document.createElement("div");
  cont.style.cssText = "display:flex;flex-direction:column;gap:6px;max-height:55vh;overflow-y:auto;";
  b.appendChild(cont);

  function pintarOpciones(textoFiltro) {
    cont.replaceChildren();
    const palabras = normC(textoFiltro).split(/\s+/).filter(w => w.length >= 2);
    let filtrados = todosSup;
    if (palabras.length) {
      filtrados = todosSup.filter(p => {
        const np = normC(p.producto);
        return palabras.every(w => np.includes(w));
      });
      if (!filtrados.length && palabras.length > 1) {
        filtrados = todosSup.filter(p => palabras.some(w => palabraCoincide(normC(p.producto), w)));
      }
    }
    const lista = filtrados.slice(0, 80);
    if (!lista.length) {
      const vac = document.createElement("div");
      vac.style.cssText = "padding:14px;text-align:center;color:#64748b;font-size:12.5px;";
      vac.textContent = "No hay coincidencias en " + sup + ". Prueba con otra palabra.";
      cont.appendChild(vac);
      return;
    }
    lista.forEach(p => {
      const row = document.createElement("div");
      row.style.cssText = "display:flex;justify-content:space-between;align-items:center;gap:8px;padding:8px;border:1px solid #e2e8f0;border-radius:8px;cursor:pointer;background:#f8fafc;";
      row.onclick = () => {
        estadoComp.fijados[claveFij] = p;
        cerrarModalReceta();
        renderizarRankingComp(sup);
      };
      const s1 = document.createElement("span");
      s1.style.cssText = "font-size:12.5px;font-weight:600;";
      s1.textContent = p.producto;
      const s2 = document.createElement("strong");
      s2.style.cssText = "color:#0056b3;white-space:nowrap;";
      s2.textContent = p.precio.toFixed(2).replace(".", ",") + " €";
      row.append(s1, s2);
      cont.appendChild(row);
    });
  }

  inp.addEventListener("input", () => pintarOpciones(inp.value));
  btnAll.addEventListener("click", () => { inp.value = ""; pintarOpciones(""); inp.focus(); });
  pintarOpciones(inp.value);
  document.getElementById("modalReceta").classList.add("open");
}
function renderizarRankingComp(supAbierto) {
  const cont = document.getElementById("resultadoRankingComparar"); if (!cont) return;
  cont.replaceChildren();
  const items = estadoComp.items; if (!items.length) return;
  const modo = document.getElementById("modoPrecioComparar")?.value || "envase";
  const resultados = SUPERS_COMP.map(sup => {
    let total = 0; const enc = [], fal = [];
    if (!estadoComp.excluidos) estadoComp.excluidos = {};
    const exclSup = items.filter(it => estadoComp.excluidos[sup + "_" + it.idx]);
    items.forEach(it => {
      if (estadoComp.excluidos[sup + "_" + it.idx]) return;
      const fij = estadoComp.fijados[sup + "_" + it.idx];
      const m = buscarMejorProductoEnSuper(it.claves, sup, modo, fij);
      if (m) { total += m.precio; enc.push({ it, prod: m }); } else fal.push(it);
    });
    return { sup, total, enc, fal, exclSup, completo: (fal.length === 0 && exclSup.length === 0) };
  }).filter(r => r.enc.length > 0).sort((a, b) => (b.enc.length - a.enc.length) || (a.total - b.total));

  const colores = (typeof coloresSuper !== "undefined") ? coloresSuper : {};
  resultados.forEach((r, pos) => {
    const det = document.createElement("details"); det.className = "sim-card" + (pos === 0 && r.completo ? " mejor" : ""); if (supAbierto && r.sup === supAbierto) det.open = true; det.style.marginBottom = "8px";
    const sum = document.createElement("summary"); sum.className = "sim-cabecera"; sum.style.cssText = "cursor:pointer;list-style:none;";
    const izq = document.createElement("span");
    const st = document.createElement("strong"); st.style.color = colores[r.sup] || "#0f172a"; st.textContent = (pos + 1) + ". " + r.sup + " ";
    const cnt = document.createElement("span"); cnt.style.cssText = "font-size:11px;color:#64748b;";
    cnt.textContent = "(" + r.enc.length + "/" + items.length + ")" + (pos === 0 && r.completo ? " 🏆 Más barato" : "");
    izq.append(st, cnt);
    const der = document.createElement("span"); der.style.cssText = "font-size:15px;font-weight:800;"; der.textContent = r.total.toFixed(2).replace(".", ",") + " € ▾";
    sum.append(izq, der); det.appendChild(sum);
    if (r.fal.length) {
      const av = document.createElement("div"); av.className = "aviso-faltan"; av.textContent = "⚠️ Faltan: ";
      r.fal.forEach(f => { const b = document.createElement("button"); b.type = "button"; b.textContent = f.nombreBase + " (Buscar)"; b.style.cssText = "margin:2px;font-size:10.5px;padding:1px 6px;border:1px solid #dc2626;background:#fff;color:#b91c1c;border-radius:4px;cursor:pointer;"; b.onclick = () => abrirCambioProductoComp(f.idx, r.sup); av.appendChild(b); });
      det.appendChild(av);
    }
    const desg = document.createElement("div"); desg.className = "desglose-super";
    if (r.exclSup && r.exclSup.length) {
      const rec = document.createElement("button");
      rec.type = "button";
      rec.textContent = "↩️ Recuperar " + r.exclSup.length + " quitado(s) en " + r.sup;
      rec.style.cssText = "width:100%;margin-bottom:6px;padding:4px 8px;border:1px dashed #94a3b8;background:#f8fafc;color:#334155;border-radius:6px;font-size:11px;cursor:pointer;";
      rec.onclick = () => { r.exclSup.forEach(it => delete estadoComp.excluidos[r.sup + "_" + it.idx]); renderizarRankingComp(r.sup); };
      desg.appendChild(rec);
    }
    r.enc.forEach(e => {
      const ln = document.createElement("div"); ln.className = "desglose-linea"; ln.style.cssText = "align-items:flex-start;padding:5px 0;border-bottom:1px dashed #e2e8f0;gap:6px;";
      const d1 = document.createElement("div"); d1.style.cssText = "flex:1;min-width:0;";
      const t1 = document.createElement("div"); t1.style.fontWeight = "700"; t1.textContent = e.prod.producto;
      const t2 = document.createElement("div"); t2.style.cssText = "font-size:11.5px;font-weight:600;color:#1e3a8a;"; t2.textContent = "Buscado: " + e.it.orig;
      d1.append(t1, t2);
      const d2 = document.createElement("div"); d2.style.textAlign = "right";
      const pr = document.createElement("div"); pr.style.fontWeight = "800"; pr.textContent = e.prod.precio.toFixed(2).replace(".", ",") + " €";
      const bc = document.createElement("button"); bc.type = "button"; bc.textContent = "🔄 Cambiar"; bc.style.cssText = "margin-top:2px;font-size:10.5px;padding:2px 6px;border:1px solid #cbd5e1;background:#fff;color:#1d4ed8;border-radius:4px;cursor:pointer;"; bc.onclick = () => abrirCambioProductoComp(e.it.idx, r.sup);
      const filaBtns = document.createElement("div");
      filaBtns.style.cssText = "display:flex;gap:4px;justify-content:flex-end;margin-top:2px;";
      bc.style.marginTop = "0";
      const bd = document.createElement("button");
      bd.type = "button";
      bd.textContent = "🗑️";
      bd.title = "Quitar de " + r.sup;
      bd.style.cssText = "font-size:10.5px;padding:2px 6px;border:1px solid #fecaca;background:#fff;color:#dc2626;border-radius:4px;cursor:pointer;";
      bd.onclick = () => { if (!estadoComp.excluidos) estadoComp.excluidos = {}; estadoComp.excluidos[r.sup + "_" + e.it.idx] = true; renderizarRankingComp(r.sup); };
      filaBtns.append(bc, bd);
      d2.append(pr, filaBtns); ln.append(d1, d2); desg.appendChild(ln);
    });
    det.appendChild(desg); cont.appendChild(det);
  });
}

document.getElementById("btnModoCompReceta")?.addEventListener("click", abrirModalElegirMiRecetaComp);
document.getElementById("btnModoCompProductos")?.addEventListener("click", activarModoCompProductos);
document.getElementById("chkOmitirDespensaComp")?.addEventListener("change", recalcularItemsDesdeRecetaComp);
document.getElementById("modoPrecioComparar")?.addEventListener("change", renderizarRankingComp);

document.getElementById("btnLimpiarBusqCompProd")?.addEventListener("click", () => {
  const i = document.getElementById("inpBusqCompProd"); if (i) { i.value = ""; i.focus(); }
  document.getElementById("listaResultadosBusqComp").replaceChildren();
});
document.getElementById("btnVaciarCestaComp")?.addEventListener("click", () => { estadoComp.cestaProd = []; actualizarContadorCestaComp(); });
document.getElementById("btnFinalizarBusqComp")?.addEventListener("click", finalizarBusquedasCompProductos);
const KEY_CESTAS_COMP = "marketchef_cestas_comparar_v1";

function leerCestasGuardadasComp() {
  try { return JSON.parse(localStorage.getItem(KEY_CESTAS_COMP) || "[]"); }
  catch (_) { return []; }
}

function refrescarSelectorCestasComp(idSel = "") {
  const sel = document.getElementById("selCestaGuardadaComp");
  if (!sel) return;
  const lista = leerCestasGuardadasComp().sort((a, b) => (a.nombre || "").localeCompare(b.nombre || "", "es"));
  sel.replaceChildren();
  const o0 = document.createElement("option");
  o0.value = "";
  o0.textContent = "📂 Cestas guardadas (" + lista.length + ")";
  sel.appendChild(o0);
  lista.forEach(c => {
    const o = document.createElement("option");
    o.value = c.id;
    o.textContent = c.nombre + " (" + (c.productos || []).length + " prod.)";
    if (String(c.id) === String(idSel)) o.selected = true;
    sel.appendChild(o);
  });
}

function abrirModalGuardarCestaComp() {
  if (!estadoComp.cestaProd || !estadoComp.cestaProd.length) {
    alert("Guardar cesta solo está disponible para listas creadas en Por productos (tus recetas ya se conservan en Mis recetas).\n\nPulsa Por productos, añade artículos a la cesta y podrás guardarla con nombre.");
    return;
  }
  const b = document.getElementById("modalRecetaBody");
  if (!b) return;
  b.replaceChildren();

  const head = document.createElement("div");
  head.style.cssText = "display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;";
  const tit = document.createElement("h3"); tit.style.cssText = "font-size:16px;margin:0;"; tit.textContent = "💾 Guardar cesta de comparación";
  const bx = document.createElement("button"); bx.type = "button"; bx.textContent = "✕"; bx.style.cssText = "border:none;background:none;font-size:20px;cursor:pointer;";
  bx.onclick = () => cerrarModalReceta();
  head.append(tit, bx); b.appendChild(head);

  const inp = document.createElement("input");
  inp.type = "text";
  inp.placeholder = "Nombre de la cesta (ej. Compra semanal, Desayunos...)";
  inp.style.cssText = "width:100%;padding:9px 10px;border:1px solid #cbd5e1;border-radius:8px;font-size:13.5px;margin-bottom:10px;";

  const btnSave = document.createElement("button");
  btnSave.type = "button";
  btnSave.className = "btn-azul";
  btnSave.style.background = "#16a34a";
  btnSave.textContent = "💾 Guardar (" + estadoComp.cestaProd.length + " productos)";
  btnSave.onclick = () => {
    const nombre = (inp.value || "").trim();
    if (!nombre) { alert("Escribe un nombre para la cesta."); inp.focus(); return; }
    const lista = leerCestasGuardadasComp();
    const existente = lista.find(x => normC(x.nombre) === normC(nombre));
    const idNuevo = existente ? existente.id : String(Date.now());
    const copiaProds = JSON.parse(JSON.stringify(estadoComp.cestaProd));
    if (existente) { existente.nombre = nombre; existente.productos = copiaProds; }
    else lista.push({ id: idNuevo, nombre, productos: copiaProds });
    localStorage.setItem(KEY_CESTAS_COMP, JSON.stringify(lista));
    cerrarModalReceta();
    refrescarSelectorCestasComp(idNuevo);
    alert("✅ Cesta \"" + nombre + "\" guardada.");
  };

  b.append(inp, btnSave);
  document.getElementById("modalReceta").classList.add("open");
  setTimeout(() => inp.focus(), 50);
}

document.getElementById("btnGuardarCestaComp")?.addEventListener("click", abrirModalGuardarCestaComp);

document.getElementById("selCestaGuardadaComp")?.addEventListener("change", e => {
  const id = e.target.value;
  if (!id) return;
  const c = leerCestasGuardadasComp().find(x => String(x.id) === String(id));
  if (!c) return;
  estadoComp = { modo: "productos", recetaId: "", recetaTitulo: "", cestaProd: JSON.parse(JSON.stringify(c.productos || [])), items: [], fijados: {}, excluidos: {} };
  document.getElementById("bloqueCompOpcionesReceta").style.display = "none";
  actualizarContadorCestaComp();
  finalizarBusquedasCompProductos();
});

document.getElementById("btnBorrarCestaComp")?.addEventListener("click", () => {
  const sel = document.getElementById("selCestaGuardadaComp");
  const id = sel ? sel.value : "";
  if (!id) { alert("Selecciona primero una cesta guardada en el desplegable para borrarla."); return; }
  const lista = leerCestasGuardadasComp().filter(x => String(x.id) !== String(id));
  localStorage.setItem(KEY_CESTAS_COMP, JSON.stringify(lista));
  refrescarSelectorCestasComp("");
});

setTimeout(() => refrescarSelectorCestasComp(""), 200);
function obtenerPalabrasExcluidasComp() {
  const inp = document.getElementById("inpExcluirPalabrasComp");
  if (!inp) return [];
  return normC(inp.value)
    .split(",")
    .map(w => w.trim())
    .filter(w => w.length >= 2);
}

function actualizarBadgeExcluirComp(lista) {
  const cnt = document.getElementById("cntExcluirComp");
  if (cnt) cnt.textContent = lista.length ? "(" + lista.length + ")" : "";
}

const origBuscarComp = buscarProductosParaCestaComp;
buscarProductosParaCestaComp = function() {
  origBuscarComp();
  const excluidas = obtenerPalabrasExcluidasComp();
  actualizarBadgeExcluirComp(excluidas);
  if (!excluidas.length) return;
  const cont = document.getElementById("listaResultadosBusqComp");
  if (!cont) return;
  [...cont.children].forEach(row => {
    const txt = normC(row.textContent || "");
    if (excluidas.some(w => palabraCoincide(txt, w))) row.remove();
  });
};

document.getElementById("btnToggleExcluirComp")?.addEventListener("click", () => {
  const p = document.getElementById("panelExcluirComp");
  const inp = document.getElementById("inpExcluirPalabrasComp");
  if (!p) return;
  const abierto = p.style.display !== "none";
  p.style.display = abierto ? "none" : "block";
  if (!abierto && inp) inp.focus();
});

function lanzarBusquedaCompYBlur() {
  const b = document.getElementById("inpBusqCompProd");
  const e = document.getElementById("inpExcluirPalabrasComp");
  if (b) b.blur();
  if (e) e.blur();
  if (document.activeElement && typeof document.activeElement.blur === "function") document.activeElement.blur();
  buscarProductosParaCestaComp();
}
document.getElementById("btnBuscarCompProd")?.addEventListener("click", lanzarBusquedaCompYBlur);
document.getElementById("inpBusqCompProd")?.addEventListener("keydown", e => {
  if (e.key === "Enter") { e.preventDefault(); lanzarBusquedaCompYBlur(); }
});
document.getElementById("inpExcluirPalabrasComp")?.addEventListener("keydown", e => {
  if (e.key === "Enter") { e.preventDefault(); lanzarBusquedaCompYBlur(); }
});

document.getElementById("btnLimpiarExcluirComp")?.addEventListener("click", () => {
  const inp = document.getElementById("inpExcluirPalabrasComp");
  if (inp) { inp.value = ""; inp.blur(); }
  actualizarBadgeExcluirComp([]);
  buscarProductosParaCestaComp();
});

document.addEventListener("click", e => {
  const tabBtn = e.target.closest(".tab-btn");
  if (tabBtn) {
    document.body.classList.toggle("en-comparar-super", tabBtn.dataset.tab === "comparar-super");
  }
});




