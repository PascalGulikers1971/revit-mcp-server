import { createServer } from "node:http";
import { readFile } from "node:fs/promises";
import { CanvasError } from "@github/copilot-sdk/extension";
import { fetchDoors } from "./revit.mjs";

async function readAsset(name) {
    return readFile(new URL(name, import.meta.url));
}

function respond(response, status, contentType, body) {
    response.writeHead(status, {
        "content-type": contentType,
        "cache-control": "no-store",
        "x-content-type-options": "nosniff",
    });
    response.end(body);
}

export async function startCanvasServer() {
    const [html, css, javascript] = await Promise.all([
        readAsset("index.html"),
        readAsset("styles.css"),
        readAsset("app.js"),
    ]);

    const server = createServer(async (request, response) => {
        const pathname = new URL(request.url, "http://127.0.0.1").pathname;
        if (request.method !== "GET") {
            respond(response, 405, "text/plain; charset=utf-8", "Method not allowed");
            return;
        }
        if (pathname === "/") {
            respond(response, 200, "text/html; charset=utf-8", html);
            return;
        }
        if (pathname === "/styles.css") {
            respond(response, 200, "text/css; charset=utf-8", css);
            return;
        }
        if (pathname === "/app.js") {
            respond(response, 200, "text/javascript; charset=utf-8", javascript);
            return;
        }
        if (pathname === "/api/doors") {
            try {
                const result = await fetchDoors();
                respond(response, 200, "application/json; charset=utf-8", JSON.stringify(result));
            } catch (error) {
                const message = error instanceof Error ? error.message : "Onverwachte fout bij het ophalen van deuren.";
                const status = error instanceof CanvasError && error.code === "REVIT_UNAVAILABLE" ? 503 : 502;
                respond(response, status, "application/json; charset=utf-8", JSON.stringify({ error: message }));
            }
            return;
        }
        respond(response, 404, "text/plain; charset=utf-8", "Not found");
    });

    await new Promise((resolve, reject) => {
        const onError = (error) => reject(error);
        server.once("error", onError);
        server.listen(0, "127.0.0.1", () => {
            server.removeListener("error", onError);
            resolve();
        });
    });

    const address = server.address();
    if (!address || typeof address === "string") {
        await new Promise((resolve) => server.close(resolve));
        throw new CanvasError("CANVAS_SERVER_FAILED", "De lokale deuren-canvasserver startte niet correct.");
    }

    return {
        url: `http://127.0.0.1:${address.port}/`,
        close: () => new Promise((resolve, reject) => {
            server.close((error) => error ? reject(error) : resolve());
        }),
    };
}
