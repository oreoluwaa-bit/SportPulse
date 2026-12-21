"use strict";
const $ = id => document.getElementById(id);
let page = 1, requestNumber = 0, historyNumber = 0;
let activeFilters = new URLSearchParams();
const limit = 25;
function score(f) {
  return f.home_score == null || f.away_score == null ? "—" : f.home_score + " – " + f.away_score;
}
function cell(row, value, cls) {
  const td = row.insertCell(); td.textContent = value; if (cls) td.className = cls; return td;
}
async function getJSON(url) {
  const response = await fetch(url, {cache:"no-store"});
  if (!response.ok) throw new Error("Request failed (" + response.status + ")");
  return response.json();
}
function setLinks() {
  for (const fmt of ["csv", "json"]) { $(fmt).href = "/api/export/" + fmt + "?" + activeFilters.toString(); $(fmt).removeAttribute("aria-disabled"); }
}
async function load() {
  const seq = ++requestNumber;
  $("status").textContent = "Loading records…";
  for (const fmt of ["csv", "json"]) { $(fmt).removeAttribute("href"); $(fmt).setAttribute("aria-disabled", "true"); }
  $("prev").disabled = $("next").disabled = true;
  try {
    const params = new URLSearchParams(activeFilters);
    params.set("page", page); params.set("limit", limit);
    const data = await getJSON("/api/fixtures?" + params);
    if (seq !== requestNumber) return;
    const last = Math.max(1, Math.ceil(data.total / limit));
    if (page > last) { page = last; return load(); }
    for (const key of ["total","scored","unscored"]) $(key).textContent = data[key].toLocaleString();
    const selected = $("source").value;
    $("source").replaceChildren(new Option("All providers", ""));
    for (const provider of data.providers) $("source").add(new Option(provider, provider));
    if (selected && !data.providers.includes(selected)) $("source").add(new Option(selected, selected));
    $("source").value = selected;
    $("rows").replaceChildren();
    for (const f of data.items) {
      const row = $("rows").insertRow();
      cell(row, f.home); cell(row, score(f), "score"); cell(row, f.away); cell(row, f.source);
      const button = document.createElement("button"); button.type = "button"; button.textContent = "View history";
      button.addEventListener("click", () => showHistory(f));
      row.insertCell().append(button);
    }
    $("status").textContent = data.total ? "Showing " + ((page-1)*limit+1) + "–" + ((page-1)*limit+data.items.length) + " of " + data.total + " records" : "No matching records. Import fixtures with the Python worker, or change your filters.";
    $("page").textContent = "Page " + page + " of " + last;
    $("prev").disabled = page <= 1; $("next").disabled = page >= last;
    setLinks();
  } catch (err) {
    if (seq === requestNumber) {
      $("status").textContent = "Unable to load records. " + err.message;
      $("rows").replaceChildren();
      for (const key of ["total","scored","unscored"]) $(key).textContent = "—";
      $("page").textContent = "Page —";
    }
  }
}
async function showHistory(f) {
  const seq = ++historyNumber;
  $("history").hidden = false;
  $("history-title").textContent = f.home + " vs " + f.away;
  $("history-status").textContent = "Loading history…";
  $("history-rows").replaceChildren();
  $("history").scrollIntoView({behavior:"smooth",block:"start"});
  try {
    const params = new URLSearchParams({source:f.source, external_id:f.external_id});
    const data = await getJSON("/api/history?" + params);
    if (seq !== historyNumber) return;
    for (const item of data.items) {
      const row = $("history-rows").insertRow();
      cell(row, item.observed_at); cell(row,item.home); cell(row,score(item),"score"); cell(row,item.away);
    }
    $("history-status").textContent = data.items.length + " recorded change(s)";
  } catch (err) {
    if (seq === historyNumber) $("history-status").textContent = "Unable to load history. " + err.message;
  }
}
$("filters").addEventListener("submit", event => {
  event.preventDefault();
  activeFilters = new URLSearchParams({q:$("q").value,source:$("source").value,score:$("score").value});
  page = 1; load();
});
$("refresh").addEventListener("click",load);
$("prev").addEventListener("click",()=>{if(page>1){page--;load();}});
$("next").addEventListener("click",()=>{page++;load();});
$("close-history").addEventListener("click",()=>{historyNumber++;$("history").hidden=true;});
load();
