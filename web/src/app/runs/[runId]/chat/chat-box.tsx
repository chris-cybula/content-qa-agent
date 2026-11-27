"use client";

import { type KeyboardEvent, useActionState, useEffect, useId, useRef, useState } from "react";

import { sendChatMessage } from "@/app/actions";
import { IconLoader, IconSend, IconSparkle, IconWrench } from "@/components/icons";
import type { Proposal } from "@/lib/api";
import {
  type AssistantTurn,
  type ChatState,
  maxQuestionLength,
  suggestedPrompts,
  toolCounts,
} from "@/lib/chat";
import { plural, siteElement } from "@/lib/format";
import { ruleName } from "@/lib/rules";

function toolSummary(turn: AssistantTurn): string {
  if (turn.toolsUsed.length === 0) {
    return "No tools needed";
  }
  const toolRounds = Math.max(turn.rounds - 1, 1);
  return `${plural(turn.toolsUsed.length, "tool call")} · ${plural(toolRounds, "round")}`;
}

function ChatProposal({ proposal, sitemapUrl }: { proposal: Proposal; sitemapUrl: string }) {
  return (
    <article className="chat-proposal">
      <p className="chat-proposal__kicker">
        <IconSparkle size={12} />
        Fix proposal
      </p>
      <h3 className="chat-proposal__rule">{ruleName(proposal.rule)}</h3>
      <p className="chat-proposal__where">{siteElement(proposal.element, sitemapUrl)}</p>
      <p className="chat-proposal__after">
        <span className="chat-proposal__sign" aria-hidden="true">
          +
        </span>
        <span className="chat-proposal__text">{proposal.new_text}</span>
      </p>
    </article>
  );
}

function AssistantMessage({ turn, sitemapUrl }: { turn: AssistantTurn; sitemapUrl: string }) {
  const tools = toolCounts(turn.toolsUsed);
  return (
    <li className="chat-message">
      <span className="chat-message__avatar" aria-hidden="true">
        <IconSparkle />
      </span>
      <div className="chat-message__answer">
        <p className="chat-message__meta">
          <span className="chat-message__name">AI</span>
          <span className="chat-message__stats">{toolSummary(turn)}</span>
        </p>
        {tools.length > 0 && (
          <p className="chat-message__tools">
            <span className="chat-message__tools-label">Used</span>
            {tools.map((tool) => (
              <span className="tool-chip" key={tool.name}>
                <IconWrench size={12} className="tool-chip__icon" />
                {tool.count > 1 ? `${tool.name} ×${tool.count}` : tool.name}
              </span>
            ))}
          </p>
        )}
        <div className="chat-message__text">
          {turn.text.split(/\n{2,}/).map((paragraph, index) => (
            <p className="chat-message__paragraph" key={index}>
              {paragraph}
            </p>
          ))}
        </div>
        {turn.proposals.length > 0 && (
          <div className="chat-message__proposals">
            {turn.proposals.map((proposal) => (
              <ChatProposal proposal={proposal} sitemapUrl={sitemapUrl} key={proposal.id} />
            ))}
          </div>
        )}
      </div>
    </li>
  );
}

export function ChatBox({
  runId,
  initialState,
  sitemapUrl,
}: {
  runId: number;
  initialState: ChatState;
  sitemapUrl: string;
}) {
  const [state, formAction, pending] = useActionState(sendChatMessage, initialState);
  const [draft, setDraft] = useState("");
  const [asked, setAsked] = useState("");
  const [seenTurns, setSeenTurns] = useState(state.turns.length);
  const inputRef = useRef<HTMLTextAreaElement>(null);
  const logEndRef = useRef<HTMLDivElement>(null);
  const inputId = useId();
  const empty = state.turns.length === 0 && !pending;

  if (state.turns.length !== seenTurns) {
    setSeenTurns(state.turns.length);
    setDraft("");
  }

  useEffect(() => {
    logEndRef.current?.scrollIntoView({ block: "end" });
  }, [state.turns.length, pending, state.notice]);

  function fillPrompt(prompt: string) {
    setDraft(prompt);
    inputRef.current?.focus();
  }

  function sendOnEnter(event: KeyboardEvent<HTMLTextAreaElement>) {
    if (event.key !== "Enter" || event.shiftKey || event.nativeEvent.isComposing) {
      return;
    }
    event.preventDefault();
    if (!pending && draft.trim() !== "") {
      event.currentTarget.form?.requestSubmit();
    }
  }

  return (
    <div className="chat-layout">
      <div className="chat-layout__scroll">
        <div className="chat-layout__column">
          {empty ? (
            <div className="chat-layout__empty">
              <span className="chat-layout__empty-icon" aria-hidden="true">
                <IconSparkle />
              </span>
              <p className="chat-layout__empty-title">Ask about this run</p>
              <p className="chat-layout__empty-text">
                The AI looks things up in the run&apos;s pages and findings, and can propose fixes
                for you to review.
              </p>
              <div className="chat-layout__prompts">
                {suggestedPrompts.map((prompt) => (
                  <button
                    className="prompt-chip"
                    type="button"
                    key={prompt}
                    onClick={() => fillPrompt(prompt)}
                  >
                    <IconSparkle size={12} className="prompt-chip__icon" />
                    {prompt}
                  </button>
                ))}
              </div>
            </div>
          ) : (
            <ol className="chat-log" aria-live="polite">
              {state.turns.map((turn, index) =>
                turn.role === "user" ? (
                  <li className="chat-message chat-message--user" key={index}>
                    <p className="chat-message__bubble">{turn.text}</p>
                  </li>
                ) : (
                  <AssistantMessage turn={turn} sitemapUrl={sitemapUrl} key={index} />
                ),
              )}
              {pending && asked && (
                <li className="chat-message chat-message--user">
                  <p className="chat-message__bubble">{asked}</p>
                </li>
              )}
              {pending && (
                <li className="chat-message">
                  <span className="chat-message__avatar" aria-hidden="true">
                    <IconSparkle />
                  </span>
                  <p className="chat-message__thinking" role="status">
                    <IconLoader size={14} className="chat-message__spinner" />
                    The AI is reading the run…
                  </p>
                </li>
              )}
            </ol>
          )}

          {state.notice && (
            <p className="chat-layout__alert" role="alert">
              {state.notice}
            </p>
          )}
          <div ref={logEndRef} />
        </div>
      </div>

      <form className="composer" action={formAction} onSubmit={() => setAsked(draft.trim())}>
        <input type="hidden" name="runId" value={runId} />
        <div className="composer__box">
          <label className="visually-hidden" htmlFor={inputId}>
            Your message
          </label>
          <textarea
            className="composer__input"
            id={inputId}
            name="question"
            ref={inputRef}
            rows={2}
            maxLength={maxQuestionLength}
            required
            value={draft}
            onChange={(event) => setDraft(event.target.value)}
            onKeyDown={sendOnEnter}
            placeholder="Ask anything about this run…"
          />
          <div className="composer__bar">
            <button
              className="button button--primary composer__send"
              type="submit"
              disabled={pending}
              aria-disabled={pending}
            >
              <IconSend className="button__icon" />
              <span className="composer__send-label">{pending ? "Sending…" : "Send"}</span>
            </button>
          </div>
        </div>
      </form>
    </div>
  );
}
