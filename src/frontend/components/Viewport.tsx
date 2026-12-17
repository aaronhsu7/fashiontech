import dynamic from "next/dynamic";
import { Component, useState, useRef, type ReactNode } from "react";
import {
  Box,
  Expand,
  Shrink,
  Minus,
  Plus,
  RotateCcw,
  Ruler,
  LoaderCircle,
  Mouse,
} from "lucide-react";
import type { Command, View } from "./Studio";
import type { Avatar } from "../lib/avatar";

const Studio = dynamic(() => import("./Studio"), { ssr: false });

class RenderBoundary extends Component<
  { children: ReactNode },
  { failed: boolean }
> {
  state = { failed: false };
  static getDerivedStateFromError() {
    return { failed: true };
  }
  render() {
    if (this.state.failed)
      return (
        <div className="notice">
          <p>3D preview unavailable. Check WebGL support.</p>
          <button onClick={() => this.setState({ failed: false })}>
            Retry preview
          </button>
        </div>
      );
    return this.props.children;
  }
}

type Props = {
  avatar?: Avatar;
  failed: boolean;
  busy: boolean;
  retry: () => void;
  heightLabel: string;
  expanded: boolean;
  toggleExpand: () => void;
};

export default function Viewport({
  avatar,
  failed,
  busy,
  retry,
  heightLabel,
  expanded,
  toggleExpand,
}: Props) {
  const [view, setView] = useState<View | null>("Front");
  const [ready, setReady] = useState(false);
  const [showGuide, setGuide] = useState(true);
  const controller = useRef<((command: Command) => void) | null>(null);
  const guide = useRef<HTMLDivElement>(null);
  const expandTitle = expanded ? "Exit expanded view" : "Expand view";
  return (
    <section
      className="viewport"
      aria-label="Interactive mannequin"
      aria-busy={busy}
    >
      {avatar && (
        <div className="stage" aria-label="3D model" role="img">
          <RenderBoundary>
            {!ready && (
              <div className="notice" role="status">
                <LoaderCircle className="animate-spin" size={24} />
                Opening studio…
              </div>
            )}
            <Studio
              avatar={avatar}
              controller={controller}
              guide={guide}
              onView={(angle) => {
                setView(angle);
                setReady(true);
              }}
            />
          </RenderBoundary>
        </div>
      )}
      <div className="view-label flex items-center gap-2">
        {busy && avatar ? (
          <LoaderCircle className="animate-spin" size={16} />
        ) : (
          <Box size={17} />
        )}
        {busy && avatar ? "Updating" : "3D preview"}
      </div>
      <button
        className="tool expand"
        title={expandTitle}
        aria-label={expandTitle}
        aria-pressed={expanded}
        onClick={toggleExpand}
      >
        {expanded ? <Shrink /> : <Expand />}
      </button>
      {avatar && (
        <div
          className="height-guide"
          ref={guide}
          hidden={!showGuide || !ready}
          aria-hidden="true"
        >
          <span>{heightLabel}</span>
        </div>
      )}
      {failed ? (
        <div className="notice error" role="alert">
          <p>
            {avatar
              ? "Couldn’t update the mannequin. Showing the last result."
              : "Couldn’t load the mannequin. Check the local API."}
          </p>
          <button onClick={retry}>Try again</button>
        </div>
      ) : (
        !avatar && (
          <div className="notice" role="status">
            <LoaderCircle className="animate-spin" size={24} />
            Preparing your mannequin…
          </div>
        )
      )}
      {avatar && ready && (
        <>
          <div className="camera-tools">
            <button
              className="tool"
              aria-label="Zoom in"
              title="Zoom in"
              onClick={() => controller.current?.("closer")}
            >
              <Plus />
            </button>
            <button
              className="tool"
              aria-label="Zoom out"
              title="Zoom out"
              onClick={() => controller.current?.("farther")}
            >
              <Minus />
            </button>
            <button
              className="tool"
              aria-label="Reset camera"
              title="Reset camera"
              onClick={() => controller.current?.("reset")}
            >
              <RotateCcw />
            </button>
          </div>
          <button
            className="tool ruler-toggle"
            title="Height guide"
            aria-label="Height guide"
            aria-pressed={showGuide}
            onClick={() => setGuide((v) => !v)}
          >
            <Ruler />
          </button>
          <div className="views" role="group" aria-label="Camera view">
            {(["Front", "Side", "Back"] as const).map((v) => (
              <button
                key={v}
                aria-pressed={view === v}
                onClick={() => controller.current?.(v)}
              >
                {v}
              </button>
            ))}
          </div>
          <div className="orbit-note flex items-center gap-1.5">
            <Mouse size={14} /> Drag to rotate <span>·</span> Scroll to zoom
          </div>
        </>
      )}
    </section>
  );
}
