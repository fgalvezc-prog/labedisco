import { useEffect, useRef } from "react";

type Props = { value: number; change: (n: number) => void; disabled: boolean };
const clamp = (n: number) => Math.min(25, Math.max(1, n));
export default function RotaryKnob({ value, change, disabled }: Props) {
  const knob = useRef<HTMLButtonElement>(null);
  const drag = useRef<{ x: number; y: number; start: number } | null>(null);
  useEffect(() => {
    const el = knob.current;
    if (!el) return;
    function wheel(e: WheelEvent) {
      if (disabled || document.activeElement !== el || !e.deltaY) return;
      e.preventDefault();
      change(clamp(value - Math.sign(e.deltaY)));
    }
    el.addEventListener("wheel", wheel, { passive: false });
    return () => el.removeEventListener("wheel", wheel);
  }, [value, change, disabled]);
  return (
    <div className="ld-knob">
      {Array.from({ length: 25 }, (_, i) => (
        <i
          key={i}
          style={{ transform: "rotate(" + (i - 12) * 11 + "deg)" }}
          data-lit={i < value}
        />
      ))}
      <button
        ref={knob}
        type="button"
        role="slider"
        aria-label="Máximo de resultados"
        aria-valuemin={1}
        aria-valuemax={25}
        aria-valuenow={value}
        disabled={disabled}
        title="Arrastra hacia arriba o abajo, usa las flechas o la rueda"
        onPointerDown={(e) => {
          if (e.button !== 0) return;
          e.currentTarget.focus();
          e.currentTarget.setPointerCapture(e.pointerId);
          drag.current = { x: e.clientX, y: e.clientY, start: value };
        }}
        onPointerMove={(e) => {
          const d = drag.current;
          if (d && e.currentTarget.hasPointerCapture(e.pointerId))
            change(
              clamp(
                d.start + Math.round((e.clientX - d.x + d.y - e.clientY) / 6),
              ),
            );
        }}
        onLostPointerCapture={() => {
          drag.current = null;
        }}
        onKeyDown={(e) => {
          const keys: Record<string, number> = {
            ArrowUp: value + 1,
            ArrowRight: value + 1,
            ArrowDown: value - 1,
            ArrowLeft: value - 1,
            Home: 1,
            End: 25,
            PageUp: value + 5,
            PageDown: value - 5,
          };
          if (Object.prototype.hasOwnProperty.call(keys, e.key)) {
            e.preventDefault();
            change(clamp(keys[e.key]));
          }
        }}
      >
        <span style={{ transform: "rotate(" + (value - 13) * 11 + "deg)" }} />
      </button>
    </div>
  );
}
