import { CanvasError, createCanvas, joinSession } from "@github/copilot-sdk/extension";
import declaration from "./extension.json" with { type: "json" };
import { fetchDoors } from "./revit.mjs";
import { startCanvasServer } from "./server.mjs";

const servers = new Map();
const actionHandlers = {
    refresh_doors: async () => fetchDoors(),
};

for (const action of declaration.canvases.flatMap((canvas) => canvas.actions ?? [])) {
    if (typeof actionHandlers[action.name] !== "function") {
        throw new CanvasError("MISSING_ACTION_HANDLER", `No handler for ${action.name}`);
    }
}

await joinSession({
    canvases: declaration.canvases.map((canvas) =>
        createCanvas({
            ...canvas,
            actions: canvas.actions?.map((action) => ({
                ...action,
                handler: actionHandlers[action.name],
            })),
            open: async ({ instanceId }) => {
                let entry = servers.get(instanceId);
                if (!entry) {
                    entry = await startCanvasServer();
                    servers.set(instanceId, entry);
                }
                return { title: canvas.displayName, url: entry.url };
            },
            onClose: async ({ instanceId }) => {
                const entry = servers.get(instanceId);
                if (entry) {
                    servers.delete(instanceId);
                    await entry.close();
                }
            },
        }),
    ),
});
