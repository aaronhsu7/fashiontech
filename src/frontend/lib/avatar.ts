import type { BufferGeometry, Mesh } from "three";

export type Control = {
  key: string;
  label: string;
  hint: string;
  group: "body" | "local";
  min: number;
  max: number;
  default: number;
  step: number;
};
export type Shape = Record<string, number>;
export type Dimensions = {
  height: number;
  width: number;
  depth: number;
  unit: "cm";
  sections: { percent: number; loops: number[] | null }[];
};
export type Avatar = {
  geometry: BufferGeometry;
  dimensions: Dimensions;
  key: string;
};

export function defaults(controls: Control[]): Shape {
  return Object.fromEntries(controls.map((c) => [c.key, c.default]));
}

export async function loadControls(signal: AbortSignal): Promise<Control[]> {
  const response = await fetch("/api/avatar/parameters", {
    signal,
    cache: "no-store",
  });
  if (!response.ok) throw Error();
  const { parameters } = await response.json();
  if (!Array.isArray(parameters) || !parameters.length) throw Error();
  return parameters;
}

export async function loadAvatar(
  key: string,
  signal: AbortSignal,
): Promise<Avatar> {
  const [response, { GLTFLoader }] = await Promise.all([
    fetch("/api/avatar/generate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: key,
      signal,
      cache: "no-store",
    }),
    import("three/addons/loaders/GLTFLoader.js"),
  ]);
  const metadata = response.headers.get("X-Avatar-Measurements");
  if (
    !response.ok ||
    !metadata ||
    !response.headers.get("content-type")?.startsWith("model/gltf-binary")
  )
    throw Error();
  const dimensions: Dimensions = JSON.parse(metadata);
  if (
    dimensions.unit !== "cm" ||
    !Array.isArray(dimensions.sections) ||
    ![dimensions.width, dimensions.height, dimensions.depth].every(
      (v) => Number.isFinite(v) && v > 0,
    )
  )
    throw Error();

  const { scene } = await new GLTFLoader().parseAsync(
    await response.arrayBuffer(),
    "",
  );
  const mesh = scene.getObjectByProperty("isMesh", true) as Mesh | undefined;
  if (!mesh) throw Error();
  // The API produces one untextured mesh. Release the loader's material immediately.
  for (const material of [mesh.material].flat()) material.dispose();
  mesh.updateWorldMatrix(true, false);
  const geometry = mesh.geometry;
  geometry.applyMatrix4(mesh.matrixWorld);
  geometry.computeBoundingBox();
  const bounds = geometry.boundingBox!;
  const size = bounds.getSize(bounds.min.clone());
  if (
    signal.aborted ||
    Math.abs(size.y * 100 - dimensions.height) > 0.01 ||
    Math.abs(size.x * 100 - dimensions.width) > 0.01 ||
    Math.abs(size.z * 100 - dimensions.depth) > 0.01
  ) {
    geometry.dispose();
    throw Error();
  }
  geometry.computeVertexNormals();
  return { geometry, dimensions, key };
}
