import { CanvasError } from "@github/copilot-sdk/extension";

const REVIT_API = "http://127.0.0.1:48884/revit_mcp";
const DOOR_QUERY = {
    category: "OST_Doors",
    max_elements: 2000,
};

async function requestJson(path, options) {
    let response;
    try {
        response = await fetch(`${REVIT_API}${path}`, {
            ...options,
            signal: AbortSignal.timeout(15000),
        });
    } catch (error) {
        const detail = error instanceof Error ? error.message : "Onbekende verbindingsfout";
        throw new CanvasError("REVIT_UNAVAILABLE", `De Revit Routes-server is niet bereikbaar: ${detail}`);
    }

    let payload;
    try {
        payload = await response.json();
    } catch {
        throw new CanvasError("INVALID_REVIT_RESPONSE", "De Revit Routes-server gaf geen geldige JSON terug.");
    }

    if (!response.ok || payload?.status === "error" || payload?.error) {
        const detail = typeof payload?.error === "string" ? payload.error : `HTTP ${response.status}`;
        throw new CanvasError("REVIT_REQUEST_FAILED", `De deuren konden niet worden opgehaald: ${detail}`);
    }
    return payload;
}

export async function fetchDoors() {
    const result = await requestJson("/ai_filter/", {
        method: "POST",
        headers: { "content-type": "application/json" },
        body: JSON.stringify(DOOR_QUERY),
    });

    if (!Array.isArray(result.elements)) {
        throw new CanvasError("INVALID_REVIT_RESPONSE", "De Revit Routes-server gaf geen geldige deurenlijst terug.");
    }

    return {
        doors: result.elements.map((element) => {
            if (!element || (typeof element.id !== "number" && typeof element.id !== "string")) {
                throw new CanvasError("INVALID_REVIT_RESPONSE", "Een deur uit de Revit-respons heeft geen geldig element-ID.");
            }
            return {
                id: element.id,
                type: typeof element.type === "string" ? element.type : "Onbekend type",
                level: typeof element.level === "string" ? element.level : "Onbekend niveau",
                height_mm: typeof element.height_mm === "number" ? element.height_mm : null,
            };
        }),
        count: typeof result.count === "number" ? result.count : result.elements.length,
        totalMatched: typeof result.total_matched === "number" ? result.total_matched : result.elements.length,
        updatedAt: new Date().toISOString(),
    };
}
