"use client";

import { type MouseEvent, useActionState, useId, useRef } from "react";
import { useFormStatus } from "react-dom";

import { removeRun } from "@/app/actions";
import { IconTrash } from "@/components/icons";

function ConfirmButton() {
  const { pending } = useFormStatus();

  return (
    <button className="button button--danger" type="submit" disabled={pending}>
      {pending ? "Deleting…" : "Delete run"}
    </button>
  );
}

export function DeleteRun({
  runId,
  siteId,
  startedAt,
}: {
  runId: number;
  siteId: string | null;
  startedAt: string;
}) {
  const dialog = useRef<HTMLDialogElement>(null);
  const [state, formAction] = useActionState(removeRun, { error: null });
  const titleId = useId();
  const textId = useId();

  const closeOnBackdrop = (event: MouseEvent<HTMLDialogElement>) => {
    if (event.target === event.currentTarget) {
      event.currentTarget.close();
    }
  };

  return (
    <>
      <button
        className="button button--secondary run-header__action run-header__action--delete"
        type="button"
        aria-haspopup="dialog"
        aria-label="Delete this run"
        onClick={() => dialog.current?.showModal()}
      >
        <IconTrash className="button__icon" />
        <span className="run-header__label">Delete run</span>
        <span className="run-header__short">Delete</span>
      </button>
      <dialog
        className="confirm-dialog"
        ref={dialog}
        aria-labelledby={titleId}
        aria-describedby={textId}
        onClick={closeOnBackdrop}
      >
        <form className="confirm-dialog__form" action={formAction}>
          <h2 className="confirm-dialog__title" id={titleId}>
            Delete this run?
          </h2>
          <p className="confirm-dialog__text" id={textId}>
            The run from {startedAt} and its findings will be deleted. This can&apos;t be undone.
          </p>
          {state.error && (
            <p className="confirm-dialog__error" role="alert">
              {state.error}
            </p>
          )}
          <input type="hidden" name="runId" value={runId} />
          {siteId && <input type="hidden" name="siteId" value={siteId} />}
          <div className="confirm-dialog__actions">
            <button
              className="button button--secondary"
              type="button"
              autoFocus
              onClick={() => dialog.current?.close()}
            >
              Cancel
            </button>
            <ConfirmButton />
          </div>
        </form>
      </dialog>
    </>
  );
}
