"use client";

import { type MouseEvent, useActionState, useId, useRef } from "react";
import { useFormStatus } from "react-dom";

import { removeSite } from "@/app/actions";
import { IconTrash } from "@/components/icons";

function ConfirmButton() {
  const { pending } = useFormStatus();

  return (
    <button className="button button--danger" type="submit" disabled={pending}>
      {pending ? "Deleting…" : "Delete website"}
    </button>
  );
}

export function DeleteSite({ siteId, name }: { siteId: number; name: string }) {
  const dialog = useRef<HTMLDialogElement>(null);
  const [state, formAction] = useActionState(removeSite, { error: null });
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
        className="button button--secondary button--small site-manager__delete"
        type="button"
        aria-haspopup="dialog"
        aria-label={`Delete ${name}`}
        onClick={() => dialog.current?.showModal()}
      >
        <IconTrash className="button__icon" />
        <span className="site-manager__delete-label">Delete</span>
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
            Delete {name}?
          </h2>
          <p className="confirm-dialog__text" id={textId}>
            The website and all its data will be deleted: every run, with its pages, findings and
            reports. This can&apos;t be undone.
          </p>
          {state.error && (
            <p className="confirm-dialog__error" role="alert">
              {state.error}
            </p>
          )}
          <input type="hidden" name="siteId" value={siteId} />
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
