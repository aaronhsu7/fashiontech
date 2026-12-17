"use client";

import { useEffect, useRef, useState } from "react";
import { CircleHelp, X } from "lucide-react";
import { useAvatar } from "../lib/use-avatar";
import { Controls, length } from "../components/Controls";
import Garment from "../components/Garment";
import Viewport from "../components/Viewport";

function Header() {
  const help = useRef<HTMLDialogElement>(null);
  return (
    <header className="masthead">
      <a href="/" className="wordmark" aria-label="FashionTech home">
        <svg width="31" height="26" viewBox="0 0 30 24" aria-hidden="true">
          <path
            fill="currentColor"
            d="M0 23 11 2h18l-2.6 5h-12L6 23Zm10 0 6.8-13h9L23 15h-3.8L15 23Z"
          />
        </svg>
        FashionTech
      </a>
      <nav aria-label="Main">
        <a aria-current="page" href="#fitting-room">
          Fitting Room
        </a>
      </nav>
      <div className="header-tools flex justify-end items-center">
        <span className="version">v0.1 Prototype</span>
        <button
          title="Fitting room guide"
          aria-label="Fitting room guide"
          onClick={() => help.current?.showModal()}
        >
          <CircleHelp size={20} />
        </button>
      </div>
      <dialog
        ref={help}
        onClick={(e) => {
          if (e.target === e.currentTarget) help.current?.close();
        }}
        aria-labelledby="guide-heading"
      >
        <article>
          <div className="panel-title">
            <h2 id="guide-heading">Fitting room guide</h2>
            <button
              aria-label="Close guide"
              onClick={() => help.current?.close()}
            >
              <X size={20} />
            </button>
          </div>
          <h3>Shape the mannequin</h3>
          <p>
            The sliders blend Anny’s adult body shapes. Each can change several
            dimensions. Reset restores the starting shape.
          </p>
          <h3>Explore in 3D</h3>
          <p>
            Drag to rotate, pinch or scroll to zoom, or use the view buttons.
            The ruler toggles the height guide. Reset camera restores the front
            view and zoom.
          </p>
          <h3>Read dimensions</h3>
          <p>
            Width and depth include the limbs. Cross-sections list each closed
            loop separately, longest first. These geometric results cannot
            establish your clothing size.
          </p>
          <p>
            This local prototype uses a synthetic mannequin. Garments and fit
            recommendations are unavailable.
          </p>
        </article>
      </dialog>
    </header>
  );
}

export default function FittingRoom() {
  const state = useAvatar();
  const [inches, setInches] = useState(false);
  const [expanded, setExpanded] = useState(false);
  const dimensions = state.avatar?.dimensions;
  useEffect(() => {
    const exit = (e: KeyboardEvent) => {
      if (e.key === "Escape") setExpanded(false);
    };
    window.addEventListener("keydown", exit);
    return () => window.removeEventListener("keydown", exit);
  }, []);
  return (
    <>
      <Header />
      <main id="fitting-room" className={expanded ? "room expanded" : "room"}>
        <Controls
          {...state}
          inches={inches}
          setInches={setInches}
          dimensions={dimensions}
          previous={!!dimensions && (state.busy || state.failed)}
        />
        <Viewport
          {...state}
          heightLabel={
            dimensions
              ? length(dimensions.height, inches) + (inches ? " in" : " cm")
              : ""
          }
          expanded={expanded}
          toggleExpand={() => setExpanded((v) => !v)}
        />
        <Garment />
      </main>
    </>
  );
}
