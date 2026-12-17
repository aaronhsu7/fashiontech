import { ChevronDown, RotateCcw, SlidersHorizontal } from "lucide-react";
import type { CSSProperties } from "react";
import type { Control, Dimensions, Shape } from "../lib/avatar";

type Props = {
  controls: Control[];
  draft: Shape;
  change: (shape: Shape) => void;
  reset: () => void;
  dimensions?: Dimensions;
  previous: boolean;
  inches: boolean;
  setInches: (value: boolean) => void;
};

export function length(cm: number, inches: boolean) {
  return (inches ? cm / 2.54 : cm).toFixed(1);
}

export function Controls({
  controls,
  draft,
  change,
  reset,
  dimensions,
  previous,
  inches,
  setInches,
}: Props) {
  function slider(p: Control) {
    return (
      <label key={p.key} className="slider" title={p.hint}>
        <span className="flex justify-between items-center">
          <span>{p.label}</span>
          <span className="value" aria-hidden>
            {draft[p.key].toFixed(2)}
          </span>
        </span>
        <input
          type="range"
          min={p.min}
          max={p.max}
          step={p.step}
          value={draft[p.key]}
          aria-label={p.label}
          style={
            {
              "--fill": (100 * (draft[p.key] - p.min)) / (p.max - p.min) + "%",
            } as CSSProperties
          }
          onChange={(e) =>
            change({ ...draft, [p.key]: e.target.valueAsNumber })
          }
        />
      </label>
    );
  }
  const unit = inches ? "in" : "cm";
  return (
    <aside className="panel customization" aria-label="Body customization">
      <div className="panel-title">
        <h1>Body shape</h1>
        <button
          className="reset flex items-center gap-1.5"
          onClick={reset}
          disabled={!controls.length}
        >
          <RotateCcw size={14} />
          Reset
        </button>
      </div>
      <p className="caption">Adjust proportions on a relative scale.</p>
      <div className="sliders">
        {controls.length ? (
          controls.filter((c) => c.group === "body").map(slider)
        ) : (
          <div className="skeleton" aria-hidden />
        )}
      </div>
      <details className="adjustments">
        <summary>
          <SlidersHorizontal size={16} /> Local adjustments{" "}
          <ChevronDown size={16} />
        </summary>
        <div className="sliders">
          {controls.filter((c) => c.group === "local").map(slider)}
        </div>
      </details>
      <section className="dimensions" aria-label="Calculated dimensions">
        <div className="panel-title">
          <h2>Dimensions</h2>
          <div className="units" role="group" aria-label="Measurement units">
            {["cm", "in"].map((u) => (
              <button
                key={u}
                aria-pressed={unit === u}
                onClick={() => setInches(u === "in")}
              >
                {u}
              </button>
            ))}
          </div>
        </div>
        <p className="caption">
          {previous
            ? "Last generated dimensions"
            : "Overall bounds, including arms"}
        </p>
        <dl>
          {(["height", "width", "depth"] as const).map((k) => (
            <div key={k}>
              <dt className="capitalize">{k}</dt>
              <dd data-testid={k}>
                {dimensions ? length(dimensions[k], inches) + " " + unit : "—"}
              </dd>
            </div>
          ))}
        </dl>
        {dimensions && (
          <details className="sections">
            <summary>
              Cross-sections <ChevronDown size={16} />
            </summary>
            <p className="caption">
              Separate loops at each height, in {unit}. These can include arms
              and hands.
            </p>
            <dl>
              {dimensions.sections.map(({ percent, loops }) => (
                <div key={percent}>
                  <dt>{percent}%</dt>
                  <dd>
                    {loops?.map((loop) => length(loop, inches)).join(" / ") ??
                      "Unavailable"}
                  </dd>
                </div>
              ))}
            </dl>
          </details>
        )}
      </section>
    </aside>
  );
}
