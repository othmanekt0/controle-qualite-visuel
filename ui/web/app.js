const el = id => document.getElementById(id);
let lot = null;
let busy = false;

function render(data) {
  lot = data;
  el("result").hidden = false;
  el("state").textContent = lot.etat === "confirme" ? "Confirmé" : "Brouillon";
  el("ref").textContent = lot.id + " · " + lot.version + " · seuil " + lot.seuil;
  el("lot-id").value = lot.id;
  el("metrics").replaceChildren();
  el("chart").replaceChildren();
  for (const [key, label, color] of [["conformes","Conformes","#26856e"], ["defectueuses","Défectueuses","#c76a37"], ["erreurs","Erreurs","#748189"]]) {
    const count = lot.compteurs[key];
    const metric = document.createElement("span");
    metric.textContent = label + " · " + count;
    el("metrics").append(metric);
    const segment = document.createElement("span");
    segment.style.width = (100 * count / lot.compteurs.photos) + "%";
    segment.style.background = color;
    el("chart").append(segment);
  }
  el("rows").replaceChildren();
  for (const row of lot.photos) {
    const tr = el("rows").insertRow();
    for (const value of [row.numero, row.nom, row.verdict ?? "Non classée", row.score_defaut?.toFixed(4) ?? "—", row.erreur ?? "—"]) {
      tr.insertCell().textContent = value;
    }
  }
  el("summary").textContent = lot.resume;
  el("question").textContent = lot.question ?? ("Confirmé le " + new Date(lot.confirme_le).toLocaleString("fr"));
  el("confirm").hidden = lot.etat === "confirme";
}

async function api(path, options = {}) {
  const key = el("key").value.trim();
  if (!key) throw new Error("Saisissez votre clé API.");
  let response;
  try {
    response = await fetch("/v1/lots" + path, {...options, headers: {"X-API-Key":key, ...options.headers}});
  } catch {
    throw new Error("API indisponible. Vérifiez que le serveur fonctionne.");
  }
  if (!response.ok) {
    const detail = (await response.json().catch(() => ({}))).detail;
    const messages = {401:"Clé API invalide.",403:"Une clé contrôleur est nécessaire.",404:"Rapport introuvable.",413:"Lot trop volumineux.",422:"Vérifiez les fichiers envoyés."};
    const errors = (detail?.photos ?? []).map(p => p.nom + " (" + p.erreur + ")").join(", ");
    throw new Error([messages[response.status] ?? ("Erreur HTTP " + response.status), errors].filter(Boolean).join(" "));
  }
  return response;
}

function action(id, event, work) {
  el(id).addEventListener(event, async e => {
    e.preventDefault();
    if (busy) return;
    busy = true;
    document.querySelectorAll("button, input").forEach(x => x.disabled = true);
    el("notice").className = "";
    el("notice").textContent = "Traitement en cours…";
    try {
      await work();
      el("notice").textContent = "";
    } catch (err) {
      el("notice").className = "error";
      el("notice").textContent = err.message;
    } finally {
      busy = false;
      document.querySelectorAll("button, input").forEach(x => x.disabled = false);
    }
  });
}

el("key").addEventListener("input", () => { lot = null; el("result").hidden = true; });
action("upload","submit", async () => {
  lot = null;
  el("result").hidden = true;
  const form = new FormData();
  for (const file of el("photos").files) form.append("photos", file);
  render(await (await api("", {method:"POST", body:form})).json());
});
action("lookup","submit", async () => {
  lot = null;
  el("result").hidden = true;
  render(await (await api("/" + encodeURIComponent(el("lot-id").value.trim()))).json());
});
action("confirm","click", async () => {
  render(await (await api("/" + lot.id + "/confirmation", {
    method:"POST", headers:{"Content-Type":"application/json"}, body:JSON.stringify({confirmer:true})
  })).json());
});
action("export","click", async () => {
  const response = await api("/" + lot.id + "/export.csv");
  const url = URL.createObjectURL(await response.blob());
  const a = document.createElement("a");
  a.href = url;
  a.download = "lot-" + lot.id + ".csv";
  a.click();
  setTimeout(() => URL.revokeObjectURL(url), 10000);
});
