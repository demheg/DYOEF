import * as THREE from 'three';
import { kindForSlot, resolveModelTransform, transformModelGeometry } from './board3d-transform';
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

  it('uses the board slot kind for capacitor model colors', () => {
    const capacitorBoard: Board = {
      ...board,
      slots: [{ slot_id: 'CX', kind: 'x_cap', label: 'X capacitor', optional: true }],
    };
    expect(kindForSlot(capacitorBoard, 'CX', 'capacitor')).toBe('x_cap');
    expect(kindForSlot(capacitorBoard, 'CX', 'capacitor')).not.toBe('capacitor');
  });

  it('keeps the EAGLE placement rotation for legacy registrations', () => {
    expect(resolveModelTransform(board, 'registered', 'part', layout)).toEqual({
      rot: 270,
      tx: 8,
      ty: 9,
      mirror: '',
    });
  });

  it('uses an order-code-specific pin registration when available', () => {
    const specificBoard: Board = {
      ...board,
      model_transforms: {
        registered: {
          __default: { rot: 0, tx: 8, ty: 9 },
          part: { rot: 0, tx: 12, ty: 13 },
        },
      },
    };
    expect(resolveModelTransform(specificBoard, 'registered', 'part', layout)).toEqual({
      rot: 270,
      tx: 12,
      ty: 13,
      mirror: '',
    });
  });

  it('uses the STEP-specific orientation and body center from the matched alternative', () => {
    const specificBoard: Board = {
      ...board,
      model_transforms: {
        registered: {
          part: {
            rot: 0,
            tx: 12,
            ty: 13,
            placement_rot: 90,
            model_rot: 180,
            model_mirror: 'y',
            body_tx: 12.5,
            body_ty: 13.5,
          },
        },
      },
    };
    expect(resolveModelTransform(specificBoard, 'registered', 'part', layout)).toEqual({
      rot: 180,
      tx: 12,
      ty: 13,
      mirror: 'y',
      body_tx: 12.5,
      body_ty: 13.5,
    });
  });

  it('preserves an explicit no-mirror value from direct STEP registration', () => {
    const directBoard: Board = {
      ...board,
      model_transforms: {
        registered: {
          part: { rot: 0, tx: 12, ty: 13, model_mirror: '', placement_mirror: 'x' },
        },
      },
    };
    expect(resolveModelTransform(directBoard, 'registered', 'part', layout).mirror).toBe('');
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

  it('smooths shallow curved faces instead of using flat STL normals', () => {
    const geometry = new THREE.BufferGeometry();
    geometry.setAttribute(
      'position',
      new THREE.Float32BufferAttribute(
        [0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 0, 0, 1, 0, -1, 1, 0.2],
        3,
      ),
    );
    const flat = geometry.clone();
    flat.computeVertexNormals();
    transformModelGeometry(geometry, { rot: 0, tx: 0, ty: 0 });
    const smooth = geometry.getAttribute('normal');
    const original = flat.getAttribute('normal');
    const difference = Math.hypot(
      smooth.getX(0) - original.getX(0),
      smooth.getY(0) - original.getY(0),
      smooth.getZ(0) - original.getZ(0),
    );
    expect(difference).toBeGreaterThan(0.01);
    expect(Math.hypot(smooth.getX(0), smooth.getY(0), smooth.getZ(0))).toBeCloseTo(1);
  });
});
