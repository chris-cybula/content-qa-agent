"use client";

import { useActionState } from "react";

import { type NewCheckState, startCheck } from "@/app/actions";
import { IconPlay } from "@/components/icons";

const noError: NewCheckState = { error: null };

export function RunCheck({ siteId }: { siteId: string }) {
  const [state, formAction, pending] = useActionState(startCheck, noError);

  return (
    <form className="run-check" action={formAction}>
      <input type="hidden" name="site" value={siteId} />
      <button
        className="button button--primary run-header__action"
        type="submit"
        disabled={pending}
        aria-disabled={pending}
        aria-label="Run new check"
      >
        <IconPlay className="button__icon" />
        <span className="run-header__label">Run new check</span>
        <span className="run-header__short">Run</span>
      </button>
      {state.error && (
        <p className="run-check__error" role="alert">
          {state.error}
        </p>
      )}
    </form>
  );
}
