const refreshButton = document.querySelector("#refresh");
const searchInput = document.querySelector("#search");
const summary = document.querySelector("#summary");
const status = document.querySelector("#status");
const tableBody = document.querySelector("#doors");

let currentDoors = [];
let loading = false;

function cell(value) {
  const element = document.createElement("td");
  element.textContent = value === null || value === undefined ? "—" : String(value);
  return element;
}

function renderDoors() {
  const query = searchInput.value.trim().toLocaleLowerCase();
  const filteredDoors = currentDoors.filter((door) =>
    [door.id, door.type, door.level].some((value) =>
      String(value).toLocaleLowerCase().includes(query),
    ),
  );
  const rows = filteredDoors.map((door) => {
    const row = document.createElement("tr");
    row.append(
      cell(door.id),
      cell(door.type),
      cell(door.level),
      cell(door.height_mm),
    );
    return row;
  });
  tableBody.replaceChildren(...rows);
}

async function loadDoors() {
  if (loading) return;
  loading = true;
  refreshButton.disabled = true;
  status.removeAttribute("data-error");
  status.textContent = "Deuren laden…";

  try {
    const response = await fetch("/api/doors", { cache: "no-store" });
    const result = await response.json();
    if (!response.ok || typeof result.error === "string") {
      throw new Error(result.error || `HTTP ${response.status}`);
    }
    if (!Array.isArray(result.doors)) {
      throw new Error("De server gaf geen geldige deurenlijst terug.");
    }
    currentDoors = result.doors;
    const total = Number.isInteger(result.totalMatched) ? result.totalMatched : currentDoors.length;
    const visibleCount = Number.isInteger(result.count) ? result.count : currentDoors.length;
    summary.textContent = total > visibleCount
      ? `${visibleCount} van ${total} deuren geladen.`
      : `${total} ${total === 1 ? "deur" : "deuren"} geladen.`;
    status.textContent = `Bijgewerkt: ${new Date(result.updatedAt).toLocaleString()}`;
    renderDoors();
  } catch (error) {
    currentDoors = [];
    tableBody.replaceChildren();
    summary.textContent = "Geen deuren beschikbaar.";
    status.dataset.error = "true";
    status.textContent = error instanceof Error ? error.message : "Onbekende fout bij het ophalen van deuren.";
  } finally {
    loading = false;
    refreshButton.disabled = false;
  }
}

refreshButton.addEventListener("click", loadDoors);
searchInput.addEventListener("input", renderDoors);
loadDoors();
