"use client";

import { Canvas, useFrame, useThree } from "@react-three/fiber";
import { OrbitControls } from "@react-three/drei";
import {
  useLayoutEffect,
  useMemo,
  useRef,
  type ComponentRef,
  type RefObject,
} from "react";
import { MathUtils, Vector3, type BufferGeometry } from "three";
import type { Avatar } from "../lib/avatar";

export const angles = { Front: 0, Side: Math.PI / 2, Back: Math.PI };
export type View = keyof typeof angles;
export type Command = View | "reset" | "closer" | "farther";
type Props = {
  avatar: Avatar;
  controller: RefObject<((command: Command) => void) | null>;
  guide: RefObject<HTMLDivElement | null>;
  onView: (view: View | null) => void;
};

const polar = Math.PI / 2 - 0.072;
const shortest = (angle: number) =>
  Math.atan2(Math.sin(angle), Math.cos(angle));

function CameraRig({ avatar, controller, guide, onView }: Props) {
  const { camera, size, invalidate } = useThree();
  const orbit = useRef<ComponentRef<typeof OrbitControls>>(null);
  const lastView = useRef<View | null>(null);
  const transition = useRef<{
    from: number;
    turn: number;
    zoom: number;
    targetZoom: number;
    start: number;
  } | null>(null);
  const { height, width, depth } = avatar.dimensions;
  const h = height / 100;
  const compact = size.height < 560 || size.width < 400;
  const room = size.height - (compact ? 136 : 198);
  const fit = Math.max(
    1,
    Math.min(
      room / Math.max(1.84, h),
      (size.width * 0.77) / (Math.hypot(width, depth) / 100),
    ),
  );
  const previousFit = useRef(fit);
  const minZoom = fit * 0.68,
    maxZoom = fit * 2.7;

  function updateGuide() {
    const el = guide.current;
    if (!el) return;
    camera.updateMatrixWorld();
    const top = new Vector3(0, h, 0).project(camera).y;
    const bottom = new Vector3(0, 0, 0).project(camera).y;
    el.style.top = (1 - top) * 50 + "%";
    el.style.height = (top - bottom) * 50 + "%";
    el.style.opacity = top > 1 || bottom < -1 ? "0" : "1";
  }

  useLayoutEffect(() => {
    const controls = orbit.current!;
    transition.current = null;
    const ratio = camera.zoom === 1 ? 1 : camera.zoom / previousFit.current;
    camera.zoom = MathUtils.clamp(fit * ratio, minZoom, maxZoom);
    camera.updateProjectionMatrix();
    previousFit.current = fit;
    // Reserve the lower margin for the camera toolbar without scaling the body.
    const center = h / 2 - (compact ? 12 : 22) / fit;
    camera.position.y += center - controls.target.y;
    controls.target.y = center;
    controls.update();
    invalidate();
    controller.current = (command) => {
      const from = controls.getAzimuthalAngle();
      const to =
        command === "reset"
          ? 0
          : command === "closer" || command === "farther"
            ? from
            : angles[command];
      const zoom = camera.zoom;
      const targetZoom =
        command === "reset"
          ? fit
          : MathUtils.clamp(
              zoom *
                (command === "closer"
                  ? 1.2
                  : command === "farther"
                    ? 1 / 1.2
                    : 1),
              minZoom,
              maxZoom,
            );
      transition.current = {
        from,
        turn: shortest(to - from),
        zoom,
        targetZoom,
        start: performance.now(),
      };
      invalidate();
    };
    return () => {
      controller.current = null;
    };
  }, [
    camera,
    compact,
    controller,
    fit,
    h,
    invalidate,
    minZoom,
    maxZoom,
    size.height,
  ]);

  useFrame(() => {
    const controls = orbit.current!;
    const move = transition.current;
    if (move) {
      const progress = window.matchMedia("(prefers-reduced-motion: reduce)")
        .matches
        ? 1
        : Math.min(
            1,
            (performance.now() - move.start) / (move.turn ? 430 : 200),
          );
      const amount = progress * progress * (3 - 2 * progress);
      camera.zoom = MathUtils.lerp(move.zoom, move.targetZoom, amount);
      camera.updateProjectionMatrix();
      controls.setAzimuthalAngle(move.from + move.turn * amount);
      controls.update();
      if (progress === 1) transition.current = null;
      else invalidate();
    }
    updateGuide();
    const angle = controls.getAzimuthalAngle();
    const active = (Object.keys(angles) as View[]).find(
      (key) => Math.abs(shortest(angles[key] - angle)) < 0.01,
    );
    if (lastView.current !== (active ?? null)) {
      lastView.current = active ?? null;
      onView(lastView.current);
    }
  });

  return (
    <OrbitControls
      ref={orbit}
      enablePan={false}
      enableDamping={false}
      minPolarAngle={polar}
      maxPolarAngle={polar}
      minZoom={minZoom}
      maxZoom={maxZoom}
      zoomSpeed={0.65}
      rotateSpeed={0.68}
      onStart={() => {
        transition.current = null;
      }}
    />
  );
}

// Transparent falloff on the ground, centered on the low vertices of each foot.
function FootShadows({ geometry }: { geometry: BufferGeometry }) {
  const feet = useMemo(() => {
    const points = geometry.getAttribute("position");
    const sums = [new Vector3(), new Vector3()];
    const counts = [0, 0];
    for (let i = 0; i < points.count; i++) {
      if (points.getY(i) > 0.065) continue;
      const side = points.getX(i) > 0 ? 1 : 0;
      sums[side].add(new Vector3().fromBufferAttribute(points, i));
      counts[side]++;
    }
    return sums.map((v, i) => v.divideScalar(counts[i] || 1));
  }, [geometry]);
  return (
    <>
      {[...feet, new Vector3(0, 0, 0)].map((v, i) => (
        <mesh
          key={i}
          rotation-x={-Math.PI / 2}
          position={[v.x, -0.001, v.z]}
          scale={i === 2 ? [1.7, 1.9, 1] : [0.36, 0.7, 1]}
        >
          <planeGeometry />
          <shaderMaterial
            transparent
            depthWrite={false}
            uniforms={{ strength: { value: i === 2 ? 0.2 : 0.56 } }}
            vertexShader={`varying vec2 coord;
            void main(){coord=uv-.5;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`}
            fragmentShader={`varying vec2 coord; uniform float strength;
            void main(){gl_FragColor=vec4(.16,.14,.11, strength*exp(-23.*dot(coord,coord)));}`}
          />
        </mesh>
      ))}
    </>
  );
}

export default function Studio(props: Props) {
  const { geometry } = props.avatar;
  return (
    <Canvas
      orthographic
      camera={{ position: [0, 0.35, 5], near: 0.01, far: 30 }}
      frameloop="demand"
      dpr={[1, 2]}
      gl={{ alpha: true, antialias: true }}
      fallback={<p>Enable WebGL to view the mannequin.</p>}
    >
      <hemisphereLight color="#fffaf4" groundColor="#d4cdc4" intensity={1.04} />
      <directionalLight
        position={[-3, 5, 4]}
        intensity={2.05}
        color="#fffaf3"
      />
      <directionalLight position={[4, 3, -3]} intensity={2.1} color="#fffefc" />
      <directionalLight position={[3, 1, 4]} intensity={0.38} color="#eef3ff" />
      <mesh>
        <primitive object={geometry} attach="geometry" />
        <meshStandardMaterial color="#c2bcb3" roughness={0.89} metalness={0} />
      </mesh>
      <FootShadows geometry={geometry} />
      <CameraRig {...props} />
    </Canvas>
  );
}
