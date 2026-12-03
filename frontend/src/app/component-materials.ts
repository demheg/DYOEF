import * as THREE from 'three';
import { componentColor } from './component-colors';
import { ComponentEntry } from './models';

const COPPER = 0xb87333;
const SILVER = 0xd0d0d0;
const CMC_CORE = 0x3b2418;
const WE_LF_CORE = 0xf1c40f;

function material(color: number, metalness: number, roughness: number): THREE.MeshStandardMaterial {
  return new THREE.MeshStandardMaterial({
    color,
    metalness,
    roughness,
    side: THREE.DoubleSide,
  });
}

export function componentMaterials(part: ComponentEntry): THREE.MeshStandardMaterial[] {
  if (part.series === 'WE-CMB' || part.series === 'WE-CMBNC' || part.series === 'WE-FI') {
    return [
      material(COPPER, 0.65, 0.3),
      material(SILVER, 0.85, 0.25),
      material(CMC_CORE, 0.05, 0.7),
    ];
  }
  if (part.series === 'WE-LF') {
    return [
      material(COPPER, 0.65, 0.3),
      material(SILVER, 0.85, 0.25),
      material(WE_LF_CORE, 0.05, 0.65),
    ];
  }
  if (part.series === 'WE-UCF' || part.series === 'WE-PBF') {
    return [material(componentColor(part), 0.05, 0.6), material(SILVER, 0.85, 0.25)];
  }
  if (part.kind === 'x_cap') {
    return [material(componentColor(part), 0.05, 0.45), material(SILVER, 0.85, 0.25)];
  }
  if (part.kind === 'y_cap' || part.kind === 'smt_cap') {
    return [material(componentColor(part), 0.05, 0.55), material(SILVER, 0.85, 0.25)];
  }
  return [material(componentColor(part), 0.15, 0.55)];
}

export function materialIndexForTriangle(
  part: ComponentEntry,
  x: number,
  z: number,
  centerX: number,
  halfWidth: number,
): number {
  if (
    part.series === 'WE-CMB' ||
    part.series === 'WE-CMBNC' ||
    part.series === 'WE-LF' ||
    part.series === 'WE-FI'
  ) {
    if (z < 0) return 1;
    if (z < 1.5) return 2;
    return 0;
  }
  if (part.series === 'WE-UCF' || part.series === 'WE-PBF') {
    return Math.abs(x - centerX) > halfWidth * 0.65 ? 1 : 0;
  }
  if (part.kind === 'x_cap') return z < 0 ? 1 : 0;
  if (part.kind === 'y_cap' || part.kind === 'smt_cap') {
    return Math.abs(x - centerX) > halfWidth * 0.65 ? 1 : 0;
  }
  return 0;
}

export function assignMaterialGroups(geometry: THREE.BufferGeometry, part: ComponentEntry): void {
  const positions = geometry.getAttribute('position');
  const materials = componentMaterials(part);
  if (materials.length === 1) return;
  geometry.computeBoundingBox();
  const bounds = geometry.boundingBox!;
  const centerX = (bounds.min.x + bounds.max.x) / 2;
  const halfWidth = (bounds.max.x - bounds.min.x) / 2;
  geometry.clearGroups();
  let groupStart = 0;
  let previous = materialIndexForTriangle(
    part,
    positions.getX(0),
    positions.getZ(0),
    centerX,
    halfWidth,
  );
  for (let index = 1; index < positions.count; index++) {
    const current = materialIndexForTriangle(
      part,
      positions.getX(index),
      positions.getZ(index),
      centerX,
      halfWidth,
    );
    if (current !== previous) {
      geometry.addGroup(groupStart, index - groupStart, previous);
      groupStart = index;
      previous = current;
    }
  }
  geometry.addGroup(groupStart, positions.count - groupStart, previous);
}
