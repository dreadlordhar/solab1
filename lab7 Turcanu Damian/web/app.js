const statusNode = document.querySelector("#service-state");
const services = [
  { id: "web", label: "Web", path: "/api/health", source: "web-container" },
  { id: "images", label: "Imagini", path: "/assets/images/avatar.svg", source: "images-container" },
  { id: "styles", label: "CSS", path: "/assets/styles/style.css", source: "styles-container" }
];

async function inspectService({ id, path, source }) {
  const web = id === "web";
  const response = await fetch(path, {
    method: web ? "GET" : "HEAD",
    cache: "no-store",
    signal: AbortSignal.timeout(2500)
  });
  if (!response.ok) return false;
  if (!web) return response.headers.get("X-Asset-Source") === source;

  const result = await response.json();
  return result.status === "ok" && result.service === source;
}

async function showServiceStatus() {
  const results = await Promise.allSettled(services.map(inspectService));
  const unavailable = [];

  services.forEach(({ id, label }, index) => {
    const ready = results[index].status === "fulfilled" && results[index].value;
    const labelNode = document.querySelector("#status-" + id);
    labelNode.textContent = label + (ready ? " · activ" : " · indisponibil");
    labelNode.classList.toggle("service-unavailable", !ready);
    if (!ready) unavailable.push(label);
  });

  const message = unavailable.length
    ? "Indisponibil: " + unavailable.join(", ")
    : "Toate cele 3 servicii răspund";
  if (statusNode.textContent !== message) statusNode.textContent = message;
  statusNode.classList.toggle("service-unavailable", unavailable.length > 0);
  window.setTimeout(showServiceStatus, 4000);
}

showServiceStatus();
