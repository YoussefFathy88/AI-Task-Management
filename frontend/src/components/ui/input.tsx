"use client";

import type { InputHTMLAttributes } from "react";

type InputProps = InputHTMLAttributes<HTMLInputElement> & {
  label: string;
  error?: string | null;
};

export function Input({ label, error, className = "", id, ...props }: InputProps) {
  const inputId = id ?? props.name ?? label.toLowerCase().replace(/\s+/g, "-");

  return (
    <label className="field" htmlFor={inputId}>
      <span className="field-label">{label}</span>
      <input className={`field-input ${className}`.trim()} id={inputId} {...props} />
      {error ? <span className="field-error">{error}</span> : null}
    </label>
  );
}
