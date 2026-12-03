import * as THREE from 'three';
import { resolveModelTransform, transformModelGeometry } from './board3d-transform';
import { Board, BoardLayout } from './models';

const board: Board = {
  order_code: 'test',
  name: '',
  description: '',
  voltage_rating: '',
  mounting: '',
  size_mm: [20, 20],
  layout: [],
  slots: [],
  model_transforms: {
    registered: { __default: { rot: 0, tx: 8, ty: 9, mirror: '' } },
  },
};
const layout: BoardLayout = { slot: 'CX', x: 4, y: 5, rot: 'R270' };

describe('3D model footprint orientation', () => {
  it('uses the EAGLE rotation when no pad registration is available', () => {
    expect(resolveModelTransform(board, 'CX', 'part', layout)).toEqual({
      rot: 270,
      tx: 4,
      ty: 5,
      mirror: '',
    });
  });

  it('uses registration only for position, not for model orientation', () => {
    expect(resolveModelTransform(board, 'registered', 'part', layout)).toEqual({
      rot: 270,
      tx: 8,
      ty: 9,
      mirror: '',
    });
  });

  it('supports mirrored and non-orthogonal EAGLE footprints', () => {
    expect(resolveModelTransform(board, 'VDR', 'part', { ...layout, rot: 'MR230' })).toEqual({
      rot: 230,
      tx: 4,
      ty: 5,
      mirror: 'x',
    });
  });

  it('rotates the model in the PCB plane before changing to scene coordinates', () => {
    const geometry = new THREE.BufferGeometry();
    geometry.setAttribute('position', new THREE.Float32BufferAttribute([1, 0, 0], 3));
    transformModelGeometry(geometry, { rot: 90, tx: 0, ty: 0 });
    const position = geometry.getAttribute('position');
    expect(position.getX(0)).toBeCloseTo(0);
    expect(position.getY(0)).toBeCloseTo(0);
    expect(position.getZ(0)).toBeCloseTo(-1);
  });

  it('mirrors before applying the footprint rotation', () => {
    const geometry = new THREE.BufferGeometry();
    geometry.setAttribute('position', new THREE.Float32BufferAttribute([1, 0, 0], 3));
    transformModelGeometry(geometry, { rot: 90, tx: 0, ty: 0, mirror: 'x' });
    const position = geometry.getAttribute('position');
    expect(position.getZ(0)).toBeCloseTo(1);
  });
});
