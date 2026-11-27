import type { Budget, Proposal } from "@/lib/api";

type UserTurn = {
  role: "user";
  text: string;
};

export type AssistantTurn = {
  role: "assistant";
  text: string;
  toolsUsed: string[];
  rounds: number;
  proposals: Proposal[];
};

type ChatTurn = UserTurn | AssistantTurn;

export type ChatState = {
  callsBefore: number;
  turns: ChatTurn[];
  proposals: Proposal[];
  notice: string | null;
  spentUsd: number;
  calls: number;
  budget: Budget | null;
};

export const maxQuestionLength = 4000;

export const maxChatMessages = 20;

export const suggestedPrompts = [
  "Summarise the high-severity findings",
  "Which pages are clean?",
  "Rewrite the weak meta descriptions",
];

export function startChat(callsBefore: number, budget: Budget | null): ChatState {
  return {
    callsBefore,
    turns: [],
    proposals: [],
    notice: null,
    spentUsd: 0,
    calls: 0,
    budget,
  };
}

export function toolCounts(toolsUsed: string[]): { name: string; count: number }[] {
  const counts = new Map<string, number>();
  for (const name of toolsUsed) {
    counts.set(name, (counts.get(name) ?? 0) + 1);
  }
  return [...counts].map(([name, count]) => ({ name, count }));
}
