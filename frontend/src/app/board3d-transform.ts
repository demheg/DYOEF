import * as THREE from 'three';
import { toCreasedNormals } from 'three/addons/utils/BufferGeometryUtils.js';
import { Board, BoardLayout, ModelTransform } from './models';

export function kindForSlot(board: Board, slot: string, fallback: string): string {
  return board.slots.find((candidate) => candidate.slot_id === slot)?.kind ?? fallback;
}

export function resolveModelTransform(
  board: Board,
  slot: string,
  partId: string,
  layout: BoardLayout,
): ModelTransform {
  const match = /^(M?)R([-+]?\d+(?:\.\d+)?)$/.exec(layout.rot ?? 'R0');
  if (!match) throw new Error(`Unsupported EAGLE footprint rotation: ${layout.rot}`);
  const registered =
    board.model_transforms?.[slot]?.[partId] ?? board.model_transforms?.[slot]?.['__default'];
  const resolved: ModelTransform = {
    rot: registered?.model_rot ?? registered?.placement_rot ?? Number(match[2]),
    tx: registered?.tx ?? layout.x,
    ty: registered?.ty ?? layout.y,
    mirror: registered?.model_mirror ?? registered?.placement_mirror ?? (match[1] ? 'x' : ''),
  };
  if (registered?.body_tx !== undefined) resolved.body_tx = registered.body_tx;
  if (registered?.body_ty !== undefined) resolved.body_ty = registered.body_ty;
  return resolved;
}

export function transformModelGeometry(
  geometry: THREE.BufferGeometry,
  transform: ModelTransform,
): void {
  if (transform.mirror === 'x') geometry.scale(-1, 1, 1);
  if (transform.mirror === 'y') geometry.scale(1, -1, 1);
  geometry.rotateZ(THREE.MathUtils.degToRad(transform.rot));
  geometry.rotateX(-Math.PI / 2);
  const creased = toCreasedNormals(geometry, THREE.MathUtils.degToRad(40));
  geometry.setAttribute('normal', creased.getAttribute('normal'));
  creased.dispose();
}
