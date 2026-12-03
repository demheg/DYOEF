import * as THREE from 'three';
import {
  assignMaterialGroups,
  componentMaterials,
  materialIndexForTriangle,
} from './component-materials';
import { ComponentEntry } from './models';

function part(kind: string, series: string): ComponentEntry {
  return { part_id: 'test', kind, series, order_code: null };
}

describe('per-region STEP materials', () => {
  it('separates copper windings, metal leads, and CMC cores', () => {
    const cmc = part('cmc', 'WE-CMB');
    expect(componentMaterials(cmc)).toHaveLength(3);
    expect(materialIndexForTriangle(cmc, 0, -1, 0, 5)).toBe(1);
    expect(materialIndexForTriangle(cmc, 0, 1, 0, 5)).toBe(2);
    expect(materialIndexForTriangle(cmc, 0, 5, 0, 5)).toBe(0);
  });

  it('uses silver terminals on black WE-UCF bodies', () => {
    const ucf = part('cmc', 'WE-UCF');
    expect(componentMaterials(ucf)).toHaveLength(2);
    expect(materialIndexForTriangle(ucf, 0, 0, 0, 5)).toBe(0);
    expect(materialIndexForTriangle(ucf, 5, 0, 0, 5)).toBe(1);
  });

  it('uses red bodies and silver THT leads for X capacitors', () => {
    const cap = part('x_cap', 'WCAP-FTX2');
    expect(materialIndexForTriangle(cap, 0, -1, 0, 5)).toBe(1);
    expect(materialIndexForTriangle(cap, 0, 5, 0, 5)).toBe(0);
  });

  it('assigns consecutive triangles to the correct materials', () => {
    const geometry = new THREE.BufferGeometry();
    geometry.setAttribute(
      'position',
      new THREE.Float32BufferAttribute(
        [0, 0, -1, 0, 0, -1, 0, 0, -1, 0, 0, 5, 0, 0, 5, 0, 0, 5],
        3,
      ),
    );
    const cmc = part('cmc', 'WE-CMB');
    assignMaterialGroups(geometry, cmc);
    expect(geometry.groups).toEqual([
      { start: 0, count: 3, materialIndex: 1 },
      { start: 3, count: 3, materialIndex: 0 },
    ]);
  });
});
