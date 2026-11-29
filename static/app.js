const STATUSES = ["Wishlist", "Applied", "Interview", "Offer", "Rejected"];
const rows = document.getElementById("rows");
const filter = document.getElementById("filter");
const form = document.getElementById("add-form");

function fillOptions(select, withAll) {
  STATUSES.forEach((s) => {
    const opt = document.createElement("option");
    opt.value = s;
    opt.textContent = s;
    select.appendChild(opt);
  });
}

async function api(path, options = {}) {
  const res = await fetch(path, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!res.ok) throw new Error((await res.json()).error || "Request failed");
  return res.status === 204 ? null : res.json();
}

function cell(text) {
  const td = document.createElement("td");
  td.textContent = text; // textContent avoids HTML injection
  return td;
}

async function load() {
  const query = filter.value ? `?status=${encodeURIComponent(filter.value)}` : "";
  const [apps, stats] = await Promise.all([api("/api/applications" + query), api("/api/stats")]);

  document.getElementById("stats").textContent =
    `${stats.total} total · ` + STATUSES.map((s) => `${s}: ${stats.by_status[s]}`).join(" · ");
  document.getElementById("empty").hidden = apps.length > 0;

  rows.innerHTML = "";
  apps.forEach((a) => {
    const tr = document.createElement("tr");
    tr.append(cell(a.company), cell(a.role));

    const statusTd = document.createElement("td");
    const select = document.createElement("select");
    fillOptions(select);
    select.value = a.status;
    select.addEventListener("change", async () => {
      await api(`/api/applications/${a.id}`, { method: "PUT", body: JSON.stringify({ status: select.value }) });
      load();
    });
    statusTd.appendChild(select);
    tr.appendChild(statusTd);

    tr.append(cell(a.applied_on), cell(a.notes));

    const actionTd = document.createElement("td");
    const del = document.createElement("button");
    del.textContent = "Delete";
    del.className = "danger";
    del.addEventListener("click", async () => {
      await api(`/api/applications/${a.id}`, { method: "DELETE" });
      load();
    });
    actionTd.appendChild(del);
    tr.appendChild(actionTd);
    rows.appendChild(tr);
  });
}

form.addEventListener("submit", async (e) => {
  e.preventDefault();
  const data = Object.fromEntries(new FormData(form));
  if (!data.applied_on) delete data.applied_on;
  await api("/api/applications", { method: "POST", body: JSON.stringify(data) });
  form.reset();
  form.status.value = "Applied";
  load();
});

fillOptions(form.status);
form.status.value = "Applied";
STATUSES.forEach((s) => {
  const opt = document.createElement("option");
  opt.value = s;
  opt.textContent = s;
  filter.appendChild(opt);
});
filter.addEventListener("change", load);
load();
