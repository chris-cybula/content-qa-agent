"use client";

import { type MouseEvent, useActionState, useEffect, useId, useRef, useState } from "react";
import { useFormStatus } from "react-dom";

import { addSite, editSite, type SiteFormState } from "@/app/actions";
import { IconPencil, IconPlus } from "@/components/icons";

type SavedSite = {
  id: number;
  name: string;
  siteUrl: string;
};

function SaveButton({ adding }: { adding: boolean }) {
  const { pending } = useFormStatus();
  const idle = adding ? "Add website" : "Save";
  const busy = adding ? "Reading the sitemap…" : "Saving…";

  return (
    <button className="button button--primary" type="submit" disabled={pending}>
      {pending ? busy : idle}
    </button>
  );
}

export function SiteDialog({ site }: { site?: SavedSite }) {
  const adding = site === undefined;
  const startUrl = site?.siteUrl ?? "";
  const startName = site?.name ?? "";
  const dialog = useRef<HTMLDialogElement>(null);
  const [state, formAction] = useActionState<SiteFormState, FormData>(adding ? addSite : editSite, {
    error: null,
    url: startUrl,
    name: startName,
    saved: 0,
  });
  const [url, setUrl] = useState(startUrl);
  const [name, setName] = useState(startName);
  const [errorShown, setErrorShown] = useState(true);
  const error = errorShown ? state.error : null;
  const titleId = useId();
  const urlId = useId();
  const nameId = useId();

  useEffect(() => {
    if (state.saved > 0) {
      dialog.current?.close();
    }
  }, [state.saved]);

  const open = () => {
    setUrl(startUrl);
    setName(startName);
    setErrorShown(false);
    dialog.current?.showModal();
  };

  const closeOnBackdrop = (event: MouseEvent<HTMLDialogElement>) => {
    if (event.target === event.currentTarget) {
      event.currentTarget.close();
    }
  };

  return (
    <>
      {adding ? (
        <button
          className="button button--primary button--small site-manager__add"
          type="button"
          aria-haspopup="dialog"
          onClick={open}
        >
          <IconPlus className="button__icon" />
          Add website
        </button>
      ) : (
        <button
          className="button button--secondary button--small site-manager__edit"
          type="button"
          aria-haspopup="dialog"
          aria-label={`Edit ${site.name}`}
          onClick={open}
        >
          <IconPencil className="button__icon" />
          <span className="site-manager__edit-label">Edit</span>
        </button>
      )}
      <dialog
        className="confirm-dialog"
        ref={dialog}
        aria-labelledby={titleId}
        onClick={closeOnBackdrop}
      >
        <form
          className="confirm-dialog__form"
          action={formAction}
          onSubmit={() => setErrorShown(true)}
        >
          <h2 className="confirm-dialog__title" id={titleId}>
            {adding ? "Add a website" : `Edit ${site.name}`}
          </h2>
          <div className="field">
            <label className="field__label" htmlFor={urlId}>
              Website address
            </label>
            <input
              className="field__input"
              id={urlId}
              name="url"
              type="text"
              inputMode="url"
              autoComplete="url"
              placeholder="https://example.com/"
              required
              value={url}
              onChange={(event) => setUrl(event.target.value)}
              aria-invalid={error !== null}
            />
          </div>
          <div className="field">
            <label className="field__label" htmlFor={nameId}>
              Name <span className="field__optional">optional</span>
            </label>
            <input
              className="field__input"
              id={nameId}
              name="name"
              type="text"
              maxLength={80}
              placeholder="Shown in the menu"
              value={name}
              onChange={(event) => setName(event.target.value)}
            />
          </div>
          {error && (
            <p className="confirm-dialog__error" role="alert">
              {error}
            </p>
          )}
          {site && <input type="hidden" name="siteId" value={site.id} />}
          <div className="confirm-dialog__actions">
            <button
              className="button button--secondary"
              type="button"
              onClick={() => dialog.current?.close()}
            >
              Cancel
            </button>
            <SaveButton adding={adding} />
          </div>
        </form>
      </dialog>
    </>
  );
}
