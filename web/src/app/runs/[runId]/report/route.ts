import { cookies } from "next/headers";

import { apiUrl, getRun } from "@/lib/api";
import { reportFilename } from "@/lib/format";
import { themeCookie, toTheme } from "@/lib/theme";

export async function GET(request: Request, context: RouteContext<"/runs/[runId]/report">) {
  const { runId } = await context.params;
  const id = Number(runId);

  if (!Number.isInteger(id) || id <= 0) {
    return new Response("Not found", { status: 404 });
  }

  const download = new URL(request.url).searchParams.get("download") === "1";
  const theme = toTheme((await cookies()).get(themeCookie)?.value);
  const response = await fetch(`${apiUrl}/runs/${id}/report?theme=${theme}`, {
    cache: "no-store",
  });
  if (!response.ok) {
    return new Response(`The API answered ${response.status}`, { status: response.status });
  }

  const { started_at: startedAt } = await getRun(id);

  return new Response(response.body, {
    headers: {
      "content-type": response.headers.get("content-type") ?? "text/html; charset=utf-8",
      "content-disposition": `${download ? "attachment" : "inline"}; filename="${reportFilename(startedAt)}"`,
    },
  });
}
