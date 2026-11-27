"use server";

import { refresh, revalidatePath } from "next/cache";
import { redirect } from "next/navigation";

import {
  addSavedSite,
  ApiError,
  type Budget,
  createRun,
  deleteRun,
  deleteSavedSite,
  type ChatMessage,
  type ChatReply,
  getBudget,
  getRunCalls,
  isFindingStatus,
  type NewRun,
  sendChat,
  setFindingStatus,
  stopRun,
  updateSavedSite,
} from "@/lib/api";
import { runInBackground } from "@/lib/background-run";
import { type ChatState, maxChatMessages, maxQuestionLength } from "@/lib/chat";
import { getSites, siteById } from "@/lib/sites";

export type NewCheckState = {
  error: string | null;
};

export async function startCheck(
  _state: NewCheckState,
  formData: FormData,
): Promise<NewCheckState> {
  const sitemapUrl = siteById(await getSites(), formData.get("site"))?.sitemapUrl;
  if (sitemapUrl === undefined) {
    return { error: "This site isn't in the list any more. Reload the page." };
  }

  let run: NewRun;
  try {
    run = await createRun(sitemapUrl, true);
  } catch (error) {
    refresh();
    const reason = error instanceof ApiError ? error.message : "the API isn't reachable.";
    return { error: `The check couldn't start: ${reason}` };
  }

  runInBackground(run.run_id, run.ai_checks);
  revalidatePath("/", "layout");
  redirect(`/runs/${run.run_id}`);
}

type StopRunState = {
  error: string | null;
};

export async function requestStop(_state: StopRunState, formData: FormData): Promise<StopRunState> {
  const runId = Number(formData.get("runId"));
  if (!Number.isInteger(runId) || runId <= 0) {
    throw new Error("Invalid run");
  }
  const stoppedHref = String(formData.get("stoppedHref") ?? "/");

  try {
    await stopRun(runId);
  } catch (error) {
    const reason = error instanceof ApiError ? error.message : "the API isn't reachable.";
    return { error: `The run couldn't be stopped: ${reason}` };
  }

  revalidatePath("/", "layout");
  redirect(/^\/(sites\/[a-z0-9-]+)?$/.test(stoppedHref) ? stoppedHref : "/");
}

function webAddress(url: string): string | { error: string } {
  if (url === "") {
    return { error: "Enter the website's address." };
  }
  const address = /^https?:\/\//i.test(url) ? url : `http://${url}`;
  try {
    new URL(address);
  } catch {
    return { error: "That doesn't look like a web address." };
  }
  return address;
}

export type SiteFormState = {
  error: string | null;
  url: string;
  name: string;
  saved: number;
};

export async function addSite(state: SiteFormState, formData: FormData): Promise<SiteFormState> {
  const url = String(formData.get("url") ?? "").trim();
  const name = String(formData.get("name") ?? "").trim();

  const address = webAddress(url);
  if (typeof address !== "string") {
    return { ...state, ...address, url, name };
  }

  let siteId: number;
  try {
    siteId = (await addSavedSite(address, name)).id;
  } catch (error) {
    const reason = error instanceof ApiError ? error.message : "the API isn't reachable.";
    return { ...state, error: `The website couldn't be added. ${reason}`, url, name };
  }

  revalidatePath("/", "layout");
  redirect(`/sites/${siteId}`);
}

export async function editSite(state: SiteFormState, formData: FormData): Promise<SiteFormState> {
  const siteId = Number(formData.get("siteId"));
  if (!Number.isInteger(siteId) || siteId <= 0) {
    throw new Error("Invalid site");
  }
  const url = String(formData.get("url") ?? "").trim();
  const name = String(formData.get("name") ?? "").trim();

  const address = webAddress(url);
  if (typeof address !== "string") {
    return { ...state, ...address, url, name };
  }

  try {
    await updateSavedSite(siteId, address, name);
  } catch (error) {
    const reason = error instanceof ApiError ? error.message : "the API isn't reachable.";
    return { ...state, error: `The website couldn't be saved. ${reason}`, url, name };
  }

  revalidatePath("/", "layout");
  return { error: null, url, name, saved: state.saved + 1 };
}

type DeleteSiteState = {
  error: string | null;
};

export async function removeSite(
  _state: DeleteSiteState,
  formData: FormData,
): Promise<DeleteSiteState> {
  const siteId = Number(formData.get("siteId"));
  if (!Number.isInteger(siteId) || siteId <= 0) {
    throw new Error("Invalid site");
  }

  try {
    await deleteSavedSite(siteId);
  } catch (error) {
    const reason = error instanceof ApiError ? error.message : "the API isn't reachable.";
    return { error: `The website couldn't be deleted: ${reason}` };
  }

  revalidatePath("/", "layout");
  redirect("/sites/manage");
}

type DeleteRunState = {
  error: string | null;
};

export async function removeRun(
  _state: DeleteRunState,
  formData: FormData,
): Promise<DeleteRunState> {
  const runId = Number(formData.get("runId"));
  if (!Number.isInteger(runId) || runId <= 0) {
    throw new Error("Invalid run");
  }
  const site = siteById(await getSites(), formData.get("siteId"));

  try {
    await deleteRun(runId);
  } catch (error) {
    const reason = error instanceof ApiError ? error.message : "the API isn't reachable.";
    return { error: `The run couldn't be deleted: ${reason}` };
  }

  revalidatePath("/", "layout");
  redirect(site ? `/sites/${site.id}` : "/");
}

export async function reviewFinding(formData: FormData): Promise<void> {
  const findingId = Number(formData.get("findingId"));
  const status = formData.get("status");

  if (!Number.isInteger(findingId) || findingId <= 0 || !isFindingStatus(status)) {
    throw new Error("Invalid review");
  }

  await setFindingStatus(findingId, status);
  refresh();
}

async function chatUsage(
  runId: number,
  callsBefore: number,
): Promise<{ spentUsd: number; calls: number } | null> {
  try {
    const { calls } = await getRunCalls(runId);
    const chatCalls = calls.filter((call) => call.id > callsBefore && call.purpose === "agent");
    return {
      spentUsd: chatCalls.reduce((total, call) => total + Number(call.cost_usd), 0),
      calls: chatCalls.length,
    };
  } catch {
    return null;
  }
}

async function latestBudget(fallback: Budget | null): Promise<Budget | null> {
  try {
    return await getBudget();
  } catch {
    return fallback;
  }
}

export async function sendChatMessage(state: ChatState, formData: FormData): Promise<ChatState> {
  const runId = Number(formData.get("runId"));
  const question = String(formData.get("question") ?? "").trim();

  if (!Number.isInteger(runId) || runId <= 0) {
    throw new Error("Invalid run");
  }
  if (question === "") {
    return { ...state, notice: "Type a question first." };
  }
  if (question.length > maxQuestionLength) {
    return { ...state, notice: `Keep your question under ${maxQuestionLength} characters.` };
  }
  if (state.turns.length + 1 > maxChatMessages) {
    return { ...state, notice: "This chat is full. Reload the page to start a new one." };
  }

  const messages: ChatMessage[] = [
    ...state.turns.map(({ role, text }) => ({ role, text })),
    { role: "user", text: question },
  ];

  let reply: ChatReply;
  try {
    reply = await sendChat(runId, messages);
  } catch (error) {
    return { ...state, notice: error instanceof Error ? error.message : "The chat failed." };
  }

  const [usage, budget] = await Promise.all([
    chatUsage(runId, state.callsBefore),
    latestBudget(state.budget),
  ]);
  const updated: ChatState = {
    ...state,
    ...usage,
    budget,
    proposals: [...state.proposals, ...reply.proposals],
  };

  if (reply.stopped !== null) {
    return { ...updated, notice: `Stopped before answering “${question}”: ${reply.stopped}` };
  }
  return {
    ...updated,
    turns: [
      ...state.turns,
      { role: "user", text: question },
      {
        role: "assistant",
        text: reply.answer,
        toolsUsed: reply.tools_used,
        rounds: reply.rounds,
        proposals: reply.proposals,
      },
    ],
    notice: null,
  };
}
