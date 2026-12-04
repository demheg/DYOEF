import * as THREE from 'three';
import { vi } from 'vitest';
import {
  arcPoints,
  boardShape,
  circleShape,
  EagleBoardLayers,
  polygonShape,
  rectangleShape,
  roundedRectangleShape,
} from './board3d-layers';
import { Board, EagleRect } from './models';

function rect(rotation = 0): EagleRect {
  return {
    kind: 'rect',
    layer: '1',
    source: 'board',
    x: 10,
    y: 20,
    x1: -2,
    y1: -1,
    x2: 2,
    y2: 1,
    rot: rotation,
  };
}

describe('EAGLE board geometry', () => {
  it('preserves the endpoints and direction of curved wires', () => {
    const points = arcPoints(0, 0, 10, 0, 90);
    expect(points[0]).toEqual([0, 0]);
    expect(points.at(-1)![0]).toBeCloseTo(10);
    expect(points.at(-1)![1]).toBeCloseTo(0);
    expect(points[Math.floor(points.length / 2)][1]).toBeLessThan(0);
  });

  it('retains polygon holes and circular pad cut-outs', () => {
    const polygon = polygonShape({
      kind: 'polygon',
      layer: '1',
      source: 'board',
      vertices: [
        [0, 0],
        [10, 0],
        [10, 10],
        [0, 10],
      ],
      holes: [
        [
          [2, 2],
          [2, 4],
          [4, 4],
          [4, 2],
        ],
      ],
    });
    expect(polygon.holes).toHaveLength(1);
    expect(circleShape(5, 5, 2, 1).holes).toHaveLength(1);
  });

  it('rotates rectangles about their EAGLE centre', () => {
    const box = new THREE.Box2().setFromPoints(rectangleShape(rect(90)).getPoints());
    expect(box.min.x).toBeCloseTo(9);
    expect(box.max.x).toBeCloseTo(11);
    expect(box.min.y).toBeCloseTo(18);
    expect(box.max.y).toBeCloseTo(22);
  });

  it('honours fully rounded SMD pads', () => {
    const points = roundedRectangleShape(0, 0, 8, 8, 0, 100).getPoints(24);
    const box = new THREE.Box2().setFromPoints(points);
    expect(box.min.x).toBeCloseTo(-4);
    expect(box.max.x).toBeCloseTo(4);
    expect(Math.hypot(points[0].x, points[0].y)).toBeCloseTo(4);
  });

  it('deduplicates coincident drills in the board solid', () => {
    const board = {
      order_code: 'test',
      name: '',
      description: '',
      voltage_rating: '',
      mounting: '',
      size_mm: [20, 20],
      layout: [],
      slots: [],
      holes: [{ x: 5, y: 5, drill: 1 }],
      traces: [
        {
          kind: 'via',
          layer: '1-16',
          source: 'board',
          x: 5,
          y: 5,
          drill: 1,
          diameter: 2,
          shape: 'round',
        },
      ],
      pads: [
        {
          kind: 'tht',
          layer: '1-16',
          source: 'test',
          name: '1',
          x: 5,
          y: 5,
          drill: 1,
          diameter: 2,
          shape: 'round',
          rot: 0,
        },
      ],
    } satisfies Board;
    expect(boardShape(board).holes).toHaveLength(1);
  });

  it('builds separate masked copper, exposed copper, stop and silk meshes', () => {
    const board = {
      order_code: 'test',
      name: '',
      description: '',
      voltage_rating: '',
      mounting: '',
      size_mm: [20, 20],
      layout: [],
      slots: [],
      traces: [
        {
          kind: 'polygon',
          layer: '1',
          source: 'board',
          side: 'top' as const,
          vertices: [
            [0, 0],
            [10, 0],
            [10, 10],
            [0, 10],
          ],
        },
        { ...rect(), x: 10, y: 10, source: 'LOGO_TEST', side: 'top' as const },
      ],
      solder_mask: [
        {
          kind: 'polygon',
          layer: '29',
          source: 'board',
          side: 'top' as const,
          vertices: [
            [1, 1],
            [3, 1],
            [3, 3],
            [1, 3],
          ],
        },
      ],
      silkscreen: [
        {
          kind: 'wire',
          layer: '21',
          source: 'board',
          side: 'top' as const,
          x1: 1,
          y1: 1,
          x2: 19,
          y2: 19,
          width: 0.2,
          curve: 0,
          cap: 'round' as const,
        },
      ],
    } satisfies Board;
    const group = new EagleBoardLayers(board).build();
    const colors = group.children.map((child) =>
      ((child as THREE.Mesh).material as THREE.MeshBasicMaterial).color.getHex(),
    );
    expect(colors).toContain(0x286140);
    expect(colors).toContain(0xf0b323);
    expect(colors).toContain(0xdb8a06);
    expect(colors).toContain(0xc1c6c8);
  });

  it('does not add graphics crossing the substrate boundary', () => {
    const inside = {
      kind: 'polygon' as const,
      layer: '1',
      source: 'board',
      side: 'top' as const,
      vertices: [
        [1, 1],
        [5, 1],
        [5, 5],
        [1, 5],
      ],
    };
    const board = {
      order_code: 'test',
      name: '',
      description: '',
      voltage_rating: '',
      mounting: '',
      size_mm: [20, 20],
      layout: [],
      slots: [],
      traces: [
        inside,
        {
          ...inside,
          vertices: [
            [30, 30],
            [35, 30],
            [35, 35],
            [30, 35],
          ],
        },
        {
          ...inside,
          vertices: [
            [15, 15],
            [25, 15],
            [25, 25],
            [15, 25],
          ],
        },
      ],
    } satisfies Board;
    const group = new EagleBoardLayers(board).build();
    expect(group.children).toHaveLength(1);
    const geometry = (group.children[0] as THREE.Mesh).geometry;
    geometry.computeBoundingBox();
    expect(geometry.boundingBox!.min.x).toBeGreaterThanOrEqual(1);
    expect(geometry.boundingBox!.max.x).toBeLessThanOrEqual(5);
  });

  it('does not render off-board EAGLE documentation text', () => {
    const context = {
      font: '',
      fillStyle: '',
      textBaseline: '',
      measureText: () => ({ width: 96 }),
      fillText: () => undefined,
    } as unknown as CanvasRenderingContext2D;
    const spy = vi.spyOn(HTMLCanvasElement.prototype, 'getContext').mockReturnValue(context);
    const text = {
      kind: 'text' as const,
      layer: '30',
      source: 'board',
      side: 'bottom' as const,
      text: 'off-board documentation',
      x: 10,
      y: -20,
      size: 1,
      rot: 0,
      align: 'bottom-left',
      ratio: 8,
      mirrored: false,
    };
    const board = {
      order_code: 'test',
      name: '',
      description: '',
      voltage_rating: '',
      mounting: '',
      size_mm: [20, 20],
      layout: [],
      slots: [],
      solder_mask: [text],
    } satisfies Board;
    expect(new EagleBoardLayers(board).build().children).toHaveLength(0);
    spy.mockRestore();
  });
});
