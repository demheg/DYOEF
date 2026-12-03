import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import {
  Board,
  BoardTrace,
  EagleCircle,
  EagleGraphic,
  EaglePolygon,
  EagleRect,
  EagleText,
  EagleWire,
  SmdPad,
  ThtPad,
  Via,
} from './models';

const BOARD_THICKNESS = 1.6;
const COPPER = 0xc9a227;
const MASKED_COPPER = 0x174c3b;
const MASK_OPENING = 0xa68d45;
const SILKSCREEN = 0xf1f1e8;
const HOLE = 0x101512;

export function arcPoints(
  x1: number,
  y1: number,
  x2: number,
  y2: number,
  curve: number,
): [number, number][] {
  if (!curve)
    return [
      [x1, y1],
      [x2, y2],
    ];
  const dx = x2 - x1;
  const dy = y2 - y1;
  const chord = Math.hypot(dx, dy);
  if (!chord) return [[x1, y1]];
  const angle = THREE.MathUtils.degToRad(curve);
  const centerX = (x1 + x2) / 2 - ((dy / chord) * chord) / (2 * Math.tan(angle / 2));
  const centerY = (y1 + y2) / 2 + ((dx / chord) * chord) / (2 * Math.tan(angle / 2));
  const radius = Math.hypot(x1 - centerX, y1 - centerY);
  const start = Math.atan2(y1 - centerY, x1 - centerX);
  const segments = Math.max(2, Math.ceil(Math.abs(curve) / 2));
  return Array.from({ length: segments + 1 }, (_, index) => {
    const theta = start + (angle * index) / segments;
    return [centerX + radius * Math.cos(theta), centerY + radius * Math.sin(theta)];
  });
}

function polygonPath(vertices: number[][], close = true): THREE.Shape {
  const path = new THREE.Shape();
  if (!vertices.length) return path;
  path.moveTo(vertices[0][0], vertices[0][1]);
  const count = close ? vertices.length : vertices.length - 1;
  for (let index = 0; index < count; index++) {
    const from = vertices[index];
    const to = vertices[(index + 1) % vertices.length];
    for (const [x, y] of arcPoints(from[0], from[1], to[0], to[1], from[2] ?? 0).slice(1)) {
      path.lineTo(x, y);
    }
  }
  if (close) path.closePath();
  return path;
}

export function polygonShape(item: EaglePolygon): THREE.Shape {
  const shape = polygonPath(item.vertices);
  for (const hole of item.holes ?? []) {
    const path = polygonPath(hole);
    shape.holes.push(path);
  }
  return shape;
}

export function rectangleShape(item: EagleRect): THREE.Shape {
  const angle = THREE.MathUtils.degToRad(item.rot);
  const points = [
    [item.x1, item.y1],
    [item.x2, item.y1],
    [item.x2, item.y2],
    [item.x1, item.y2],
  ].map(([x, y]) => [
    item.x + x * Math.cos(angle) - y * Math.sin(angle),
    item.y + x * Math.sin(angle) + y * Math.cos(angle),
  ]);
  return polygonPath(points);
}

export function circleShape(x: number, y: number, radius: number, innerRadius = 0): THREE.Shape {
  const shape = new THREE.Shape();
  shape.absarc(x, y, radius, 0, Math.PI * 2, false);
  if (innerRadius > 0) {
    const hole = new THREE.Path();
    hole.absarc(x, y, innerRadius, 0, Math.PI * 2, true);
    shape.holes.push(hole);
  }
  return shape;
}

export function roundedRectangleShape(
  x: number,
  y: number,
  dx: number,
  dy: number,
  rotation: number,
  roundness: number,
): THREE.Shape {
  const radius =
    (Math.min(Math.abs(dx), Math.abs(dy)) * THREE.MathUtils.clamp(roundness, 0, 100)) / 200;
  const left = -Math.abs(dx) / 2;
  const right = Math.abs(dx) / 2;
  const bottom = -Math.abs(dy) / 2;
  const top = Math.abs(dy) / 2;
  const shape = new THREE.Shape();
  if (!radius) {
    shape.moveTo(left, bottom);
    shape.lineTo(right, bottom);
    shape.lineTo(right, top);
    shape.lineTo(left, top);
  } else {
    shape.moveTo(left + radius, bottom);
    shape.lineTo(right - radius, bottom);
    shape.absarc(right - radius, bottom + radius, radius, -Math.PI / 2, 0, false);
    shape.lineTo(right, top - radius);
    shape.absarc(right - radius, top - radius, radius, 0, Math.PI / 2, false);
    shape.lineTo(left + radius, top);
    shape.absarc(left + radius, top - radius, radius, Math.PI / 2, Math.PI, false);
    shape.lineTo(left, bottom + radius);
    shape.absarc(left + radius, bottom + radius, radius, Math.PI, Math.PI * 1.5, false);
  }
  shape.closePath();
  return shapeAt(shape, x, y, rotation);
}

function rectAt(x: number, y: number, dx: number, dy: number, rot: number): EagleRect {
  return {
    kind: 'rect',
    layer: '1',
    source: '',
    x,
    y,
    rot,
    x1: -dx / 2,
    y1: -dy / 2,
    x2: dx / 2,
    y2: dy / 2,
  };
}

function shapeAt(shape: THREE.Shape, x: number, y: number, rotation: number): THREE.Shape {
  const points = shape.getPoints(24);
  const angle = THREE.MathUtils.degToRad(rotation);
  const transformed = points.map((point) => [
    x + point.x * Math.cos(angle) - point.y * Math.sin(angle),
    y + point.x * Math.sin(angle) + point.y * Math.cos(angle),
  ]);
  return polygonPath(transformed);
}

function wireShapes(item: EagleWire): THREE.Shape[] {
  const centerline = arcPoints(item.x1, item.y1, item.x2, item.y2, item.curve);
  if (centerline.length < 2) return [];
  const radius = item.width / 2;
  if (!radius) return [];
  const left: [number, number][] = [];
  const right: [number, number][] = [];
  for (let index = 0; index < centerline.length; index++) {
    const before = centerline[Math.max(0, index - 1)];
    const after = centerline[Math.min(centerline.length - 1, index + 1)];
    const dx = after[0] - before[0];
    const dy = after[1] - before[1];
    const length = Math.hypot(dx, dy);
    if (!length) continue;
    const [x, y] = centerline[index];
    left.push([x - (dy / length) * radius, y + (dx / length) * radius]);
    right.push([x + (dy / length) * radius, y - (dx / length) * radius]);
  }
  const shapes = [polygonPath([...left, ...right.reverse()])];
  if (item.cap !== 'flat') {
    shapes.push(circleShape(item.x1, item.y1, radius));
    shapes.push(circleShape(item.x2, item.y2, radius));
  }
  return shapes;
}

function circleItemShape(item: EagleCircle): THREE.Shape {
  const inner = Math.max(0, item.radius - item.width / 2);
  return circleShape(item.x, item.y, item.radius + item.width / 2, inner);
}

function annularPadShape(pad: ThtPad | Via): THREE.Shape {
  const radius = pad.diameter / 2;
  const drill = pad.drill / 2;
  let shape: THREE.Shape;
  if (pad.shape === 'square') {
    shape = rectangleShape(
      rectAt(pad.x, pad.y, pad.diameter, pad.diameter, 'rot' in pad ? pad.rot : 0),
    );
  } else if (pad.shape === 'octagon') {
    const rotation = THREE.MathUtils.degToRad(('rot' in pad ? pad.rot : 0) + 22.5);
    const points = Array.from({ length: 8 }, (_, index) => [
      pad.x + radius * Math.cos(rotation + (index * Math.PI) / 4),
      pad.y + radius * Math.sin(rotation + (index * Math.PI) / 4),
    ]);
    shape = polygonPath(points);
  } else {
    shape = circleShape(pad.x, pad.y, radius);
  }
  const hole = new THREE.Path();
  hole.absarc(pad.x, pad.y, drill, 0, Math.PI * 2, true);
  shape.holes.push(hole);
  return shape;
}

export function boardShape(board: Board): THREE.Shape {
  const [width, height] = board.size_mm;
  const outline = board.outline?.length
    ? board.outline
    : [
        [0, 0],
        [width, 0],
        [width, height],
        [0, height],
      ];
  const shape = polygonPath(outline);
  const holes = new Map<string, BoardHoleLike>();
  for (const hole of board.holes ?? []) addHole(holes, hole);
  for (const item of board.traces ?? []) {
    if (item.kind === 'via') addHole(holes, item);
  }
  for (const pad of board.pads ?? []) {
    if (pad.kind === 'tht') addHole(holes, pad);
  }
  for (const hole of holes.values()) {
    const path = new THREE.Path();
    path.absarc(hole.x, hole.y, hole.drill / 2, 0, Math.PI * 2, true);
    shape.holes.push(path);
  }
  return shape;
}

interface BoardHoleLike {
  x: number;
  y: number;
  drill: number;
}

function addHole(holes: Map<string, BoardHoleLike>, hole: BoardHoleLike): void {
  const key = `${hole.x.toFixed(4)},${hole.y.toFixed(4)}`;
  const existing = holes.get(key);
  if (!existing || hole.drill > existing.drill) holes.set(key, hole);
}

interface Batch {
  geometries: THREE.BufferGeometry[];
  material: THREE.Material;
}

export class EagleBoardLayers {
  readonly group = new THREE.Group();
  private batches = new Map<string, Batch>();
  private materials = new Map<string, THREE.MeshBasicMaterial>();

  constructor(private board: Board) {}

  build(): THREE.Group {
    for (const item of this.board.traces ?? []) this.addTrace(item);
    for (const item of this.board.solder_mask ?? []) this.addGraphic(item, 'mask');
    for (const pad of this.board.pads ?? []) this.addPad(pad);
    for (const item of this.board.silkscreen ?? []) this.addGraphic(item, 'silk');
    this.addHoleInteriors();
    for (const batch of this.batches.values()) {
      if (!batch.geometries.length) continue;
      const geometry = mergeGeometries(batch.geometries, false);
      for (const part of batch.geometries) part.dispose();
      if (geometry) this.group.add(new THREE.Mesh(geometry, batch.material));
    }
    return this.group;
  }

  private material(key: string): THREE.MeshBasicMaterial {
    if (!this.materials.has(key)) {
      const color = {
        copper: COPPER,
        masked: MASKED_COPPER,
        mask: MASK_OPENING,
        silk: SILKSCREEN,
        hole: HOLE,
      }[key];
      this.materials.set(key, new THREE.MeshBasicMaterial({ color, side: THREE.DoubleSide }));
    }
    return this.materials.get(key)!;
  }

  private addTrace(item: BoardTrace): void {
    if (item.kind === 'via') {
      this.addShape(annularPadShape(item), 0.038, 'copper');
      this.addShape(annularPadShape(item), -BOARD_THICKNESS - 0.038, 'copper');
      return;
    }
    if (item.kind === 'text' || item.kind === 'text_bottom') {
      const mesh = this.textMesh(item, 0.052);
      if (mesh) this.group.add(mesh);
      return;
    }
    const exposed = item.source.toUpperCase().includes('LOGO');
    this.addGraphic(item, exposed ? 'copper' : 'masked', exposed ? 0.032 : 0.012);
  }

  private addGraphic(item: EagleGraphic, material: string, exposedHeight = 0.026): void {
    if (item.kind === 'text' || item.kind === 'text_bottom') {
      const mesh = this.textMesh(item, material === 'silk' ? 0.058 : exposedHeight);
      if (mesh) this.group.add(mesh);
      return;
    }
    const height = this.height(item.layer, material === 'silk' ? 0.058 : exposedHeight);
    for (const shape of this.graphicShapes(item as Exclude<EagleGraphic, EagleText>)) {
      this.addShape(shape, height, material);
    }
  }

  private graphicShapes(item: Exclude<EagleGraphic, EagleText>): THREE.Shape[] {
    if (item.kind === 'wire' || item.kind === 'wire_bottom') return wireShapes(item);
    if (item.kind === 'polygon' || item.kind === 'polygon_bottom') return [polygonShape(item)];
    if (item.kind === 'rect' || item.kind === 'rect_bottom') return [rectangleShape(item)];
    if (item.kind === 'circle' || item.kind === 'circle_bottom') return [circleItemShape(item)];
    return [];
  }

  private addPad(pad: SmdPad | ThtPad): void {
    if (pad.kind === 'smd') {
      const shape = roundedRectangleShape(pad.x, pad.y, pad.dx, pad.dy, pad.rot, pad.roundness);
      this.addShape(shape, this.height(pad.layer, 0.04), 'copper');
      return;
    }
    this.addShape(annularPadShape(pad), 0.04, 'copper');
    this.addShape(annularPadShape(pad), -BOARD_THICKNESS - 0.04, 'copper');
  }

  private addHoleInteriors(): void {
    const holes = new Map<string, BoardHoleLike>();
    for (const hole of this.board.holes ?? []) addHole(holes, hole);
    for (const item of this.board.traces ?? []) if (item.kind === 'via') addHole(holes, item);
    for (const pad of this.board.pads ?? []) if (pad.kind === 'tht') addHole(holes, pad);
    for (const hole of holes.values()) {
      this.addShape(circleShape(hole.x, hole.y, hole.drill / 2), 0.068, 'hole');
      this.addShape(circleShape(hole.x, hole.y, hole.drill / 2), -BOARD_THICKNESS - 0.068, 'hole');
    }
  }

  private height(layer: string, topHeight: number): number {
    const bottom = ['16', '22', '30', '100', '103'].includes(layer);
    return bottom ? -BOARD_THICKNESS - topHeight : topHeight;
  }

  private addShape(shape: THREE.Shape, height: number, material: string): void {
    const [width, boardHeight] = this.board.size_mm;
    const bounds = new THREE.Box2().setFromPoints(shape.getPoints());
    if (
      bounds.min.x < 0 ||
      bounds.max.x > width ||
      bounds.min.y < 0 ||
      bounds.max.y > boardHeight
    ) {
      return;
    }
    const key = `${material}:${height}`;
    if (!this.batches.has(key)) {
      this.batches.set(key, { geometries: [], material: this.material(material) });
    }
    const geometry = new THREE.ShapeGeometry(shape, 24);
    geometry.rotateX(-Math.PI / 2);
    geometry.translate(0, height, 0);
    this.batches.get(key)!.geometries.push(geometry);
  }

  private textMesh(item: EagleText, height: number): THREE.Mesh | null {
    const lines = item.text.split('\n');
    const fontPixels = 96;
    const linePixels = 112;
    const canvas = document.createElement('canvas');
    let context = canvas.getContext('2d')!;
    context.font = `${fontPixels}px monospace`;
    canvas.width = Math.max(
      1,
      Math.ceil(Math.max(...lines.map((line) => context.measureText(line).width))),
    );
    canvas.height = linePixels * lines.length;
    context = canvas.getContext('2d')!;
    context.font = `${fontPixels}px monospace`;
    context.fillStyle = '#ffffff';
    context.textBaseline = 'top';
    lines.forEach((line, index) => context.fillText(line, 0, index * linePixels));
    const texture = new THREE.CanvasTexture(canvas);
    texture.colorSpace = THREE.SRGBColorSpace;
    const scale = item.size / fontPixels;
    const width = canvas.width * scale;
    const textHeight = canvas.height * scale;
    const geometry = new THREE.PlaneGeometry(width, textHeight);
    const align = item.align || 'bottom-left';
    const offsetX = align.includes('center') ? 0 : align.includes('right') ? -width / 2 : width / 2;
    const offsetY = align.includes('top')
      ? -textHeight / 2
      : align.includes('center') && !align.startsWith('bottom') && !align.startsWith('top')
        ? 0
        : textHeight / 2;
    geometry.translate(offsetX, offsetY, 0);
    if (item.mirrored) geometry.scale(-1, 1, 1);
    geometry.rotateZ(THREE.MathUtils.degToRad(item.rot));
    geometry.rotateX(-Math.PI / 2);
    geometry.translate(item.x, this.height(item.layer, height), -item.y);
    geometry.computeBoundingBox();
    const [boardWidth, boardHeight] = this.board.size_mm;
    const bounds = geometry.boundingBox!;
    if (
      bounds.min.x < 0 ||
      bounds.max.x > boardWidth ||
      bounds.min.z < -boardHeight ||
      bounds.max.z > 0
    ) {
      geometry.dispose();
      texture.dispose();
      return null;
    }
    return new THREE.Mesh(
      geometry,
      new THREE.MeshBasicMaterial({
        color: item.layer === '1' || item.layer === '16' ? COPPER : SILKSCREEN,
        map: texture,
        transparent: true,
        alphaTest: 0.05,
        depthWrite: false,
        side: THREE.DoubleSide,
      }),
    );
  }
}
