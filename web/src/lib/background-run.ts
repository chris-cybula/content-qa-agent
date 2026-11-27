import { request as httpRequest } from "node:http";
import { request as httpsRequest } from "node:https";

import { apiUrl } from "@/lib/api";

function post(path: string, onDone: (ok: boolean) => void): void {
  const url = new URL(`${apiUrl}${path}`);
  const send = url.protocol === "https:" ? httpsRequest : httpRequest;
  const request = send(url, { method: "POST", headers: { "content-length": "0" } }, (response) => {
    const ok = response.statusCode === 200;
    if (!ok) {
      console.error(`POST ${path} answered ${response.statusCode}`);
    }
    response.on("end", () => onDone(ok));
    response.resume();
  });
  request.on("error", (error) => {
    console.error(`POST ${path} failed: ${error.message}`);
    onDone(false);
  });
  request.end();
}

export function runInBackground(runId: number, aiChecks: boolean): void {
  post(`/runs/${runId}/crawl`, (crawled) => {
    if (crawled && aiChecks) {
      post(`/runs/${runId}/ai-checks`, () => {});
    }
  });
}
