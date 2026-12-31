import type { Profile } from "./index.js";

type Component = {
  id: string;
  kind: string;
  manufacturer: string;
  architecture: { value: string | null };
  ram_gib: { value: number | null };
  vram_gib: { value: number | null };
  unified_memory: boolean;
  gpu_count?: number;
  gpu_id?: string | null;
};

export function updateProfile<K extends keyof Profile>(
  profile: Profile,
  key: K,
  value: Profile[K],
): Profile {
  const next = { ...profile, [key]: value };
  if (
    ["os", "cpuArchitecture", "mode", "backend", "runtime", "gpus"].includes(
      key,
    )
  ) {
    next.backendConfirmed = false;
    next.multiGpuConfirmed = false;
  }
  if (key === "runtime") delete next.allocationVersion;
  if (key === "cpuArchitecture") delete next.cpuId;
  if (key === "gpus") {
    next.gpus = next.gpus.map((gpu, index) => {
      const previous = profile.gpus[index];
      if (
        previous?.manufacturer === gpu.manufacturer &&
        previous?.vramGiB === gpu.vramGiB
      )
        return gpu;
      const { id: _id, ...manual } = gpu;
      return manual;
    });
  }
  return next;
}

export function selectComponent(
  profile: Profile,
  component: Component,
): Profile {
  const next = {
    ...profile,
    backendConfirmed: false,
    multiGpuConfirmed: false,
  };
  if (component.kind === "cloud") {
    const count = component.gpu_count ?? 0;
    const vram = component.vram_gib.value;
    const manufacturer = "NVIDIA";
    return {
      ...next,
      cpuId: component.id,
      os: "linux",
      cpuArchitecture: "x86_64",
      mode: "dedicated",
      backend: "cuda",
      ramGiB: component.ram_gib.value ?? profile.ramGiB,
      // Each accelerator is a separate memory pool; never one summed device.
      gpus:
        vram === null || count < 1
          ? []
          : Array.from({ length: count }, () => ({
              id: component.gpu_id ?? undefined,
              manufacturer,
              vramGiB: vram,
            })),
    };
  }
  if (component.kind === "gpu") {
    return {
      ...next,
      mode: "dedicated",
      backend: component.manufacturer === "NVIDIA" ? "cuda" : "vulkan",
      gpus:
        component.vram_gib.value === null
          ? []
          : [
              {
                id: component.id,
                manufacturer: component.manufacturer,
                vramGiB: component.vram_gib.value,
              },
            ],
    };
  }
  next.cpuId = component.id;
  next.cpuArchitecture =
    component.architecture.value ?? profile.cpuArchitecture;
  if (component.kind === "cpu")
    return next.mode === "unified"
      ? { ...next, mode: "cpu", backend: "cpu", gpus: [] }
      : next;
  const appleUnified =
    component.manufacturer === "Apple" && component.unified_memory;
  return {
    ...next,
    ramGiB: component.ram_gib.value ?? profile.ramGiB,
    mode: appleUnified ? "unified" : "cpu",
    backend: appleUnified ? "metal" : "cpu",
    os: appleUnified ? "macos" : profile.os,
    gpus: [],
  };
}
