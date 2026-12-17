import { LockKeyhole } from "lucide-react";

function Hanger() {
  return (
    <svg
      viewBox="0 0 240 160"
      className="hanger"
      fill="none"
      aria-hidden="true"
    >
      <defs>
        <linearGradient
          id="metal"
          x1="106"
          y1="32"
          x2="135"
          y2="40"
          gradientUnits="userSpaceOnUse"
        >
          <stop stopColor="#807c72" />
          <stop offset=".33" stopColor="#c4c0b6" />
          <stop offset=".69" stopColor="#838075" />
          <stop offset="1" stopColor="#b1afa7" />
        </linearGradient>
        <linearGradient
          id="rail"
          x1="0"
          y1="0"
          x2="0"
          y2="1"
          gradientUnits="objectBoundingBox"
        >
          <stop stopColor="#e0dcd2" />
          <stop offset="1" stopColor="#b7b1a7" />
        </linearGradient>
        <linearGradient id="wood" x1="0" y1="0" x2=".04" y2="1">
          <stop stopColor="#d6d1c6" />
          <stop offset=".45" stopColor="#e5e1d9" />
          <stop offset="1" stopColor="#c9c5bc" />
        </linearGradient>
        <filter id="shade" height="200%" width="140%" x="-20%" y="-30%">
          <feGaussianBlur stdDeviation="4" />
        </filter>
        <path
          id="shape"
          d="M119 56c-6 0-10 2-15 5L31 98c-5 3-10 8-10 14v4q0 4 5 2l58-28c13-6 24-11 36-11s23 5 36 11l58 28q5 2 5-2v-4c0-6-5-11-10-14l-73-37c-5-3-9-5-15-5z"
        />
      </defs>
      <g
        opacity=".2"
        filter="url(#shade)"
        transform="translate(0 6)"
        fill="#756b5d"
      >
        <use href="#shape" />
        <rect x="27" y="111" width="186" height="6" />
      </g>
      <path
        stroke="url(#metal)"
        strokeWidth="3.4"
        strokeLinecap="round"
        d="M107 33a13 13 0 1 1 20 10q-7 4-7 10v10"
      />
      <rect
        x="27"
        y="110"
        width="186"
        height="7"
        rx="2"
        fill="url(#rail)"
        stroke="#aba69e"
        strokeWidth=".7"
      />
      <use href="#shape" fill="#a29e94" transform="translate(0 2)" />
      <use href="#shape" fill="url(#wood)" stroke="#b6b0a6" strokeWidth=".75" />
      <path
        d="M28 103L108 62Q120 55 132 62L212 103"
        stroke="#fff"
        strokeOpacity=".6"
      />
      <path d="M120 57V78" stroke="#a19c92" opacity=".36" />
    </svg>
  );
}

export default function Garment() {
  return (
    <aside className="panel garment" aria-label="Garment and fit">
      <div className="panel-title">
        <h2>Garment</h2>
        <span className="coming">Coming soon</span>
      </div>
      <div className="garment-empty">
        <Hanger />
        <h3>No garment selected</h3>
        <p>You’ll be able to choose a garment here in a future release.</p>
      </div>
      <section className="fit">
        <div className="panel-title">
          <h2>Fit analysis</h2>
          <LockKeyhole size={17} aria-label="Unavailable" />
        </div>
        <p>
          This space is reserved for comparing garment measurements with the
          body.
        </p>
      </section>
    </aside>
  );
}
