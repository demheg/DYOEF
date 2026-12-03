import * as THREE from 'three';
import { Board, BoardLayout, ModelTransform } from './models';

export function resolveModelTransform(
  board: Board,
  slot: string,
  partId: string,
  layout: BoardLayout,
): ModelTransform {
  const registered =
    board.model_transforms?.[slot]?.[partId] ?? board.model_transforms?.[slot]?.['__default'];
  if (registered) return registered;
  const match = /^(M?)R([-+]?\d+(?:\.\d+)?)$/.exec(layout.rot ?? 'R0');
  if (!match) throw new Error(`Unsupported EAGLE footprint rotation: ${layout.rot}`);
  return {
    rot: Number(match[2]),
    tx: layout.x,
    ty: layout.y,
    mirror: match[1] ? 'x' : '',
  };
}

export function transformModelGeometry(
  geometry: THREE.BufferGeometry,
  transform: ModelTransform,
): void {
  if (transform.mirror === 'x') geometry.scale(-1, 1, 1);
  if (transform.mirror === 'y') geometry.scale(1, -1, 1);
  geometry.rotateZ(THREE.MathUtils.degToRad(transform.rot));
  geometry.rotateX(-Math.PI / 2);
  geometry.computeVertexNormals();
}
