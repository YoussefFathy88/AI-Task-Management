"use client";

import type { TextareaHTMLAttributes } from "react";

type TextareaProps = TextareaHTMLAttributes<HTMLTextAreaElement> & {
  label: string;
  error?: string | null;
};

export function Textarea({ label, error, className = "", id, ...props }: TextareaProps) {
  const textareaId = id ?? props.name ?? label.toLowerCase().replace(/\s+/g, "-");

  return (
    <label className="field" htmlFor={textareaId}>
      <span className="field-label">{label}</span>
      <textarea className={`field-textarea ${className}`.trim()} id={textareaId} {...props} />
      {error ? <span className="field-error">{error}</span> : null}
    </label>
  );
}
