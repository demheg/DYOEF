import {
  AfterViewInit,
  Component,
  ElementRef,
  Input,
  NgZone,
  OnChanges,
  OnDestroy,
  ViewChild,
  inject,
  signal,
} from '@angular/core';
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { STLLoader } from 'three/addons/loaders/STLLoader.js';
import { HttpClient } from '@angular/common/http';
import { Board, ComponentEntry } from './models';

const KIND_COLORS: Record<string, number> = {
  cmc: 0xd4a017,
  diff_choke: 0xd4a017,
  x_cap: 0xcc0000,
  y_cap: 0x1f4e9c,
  smt_cap: 0xb5651d,
  resistor: 0xd8c8a0,
  fuse: 0xeeeeee,
  vdr: 0xe8a000,
};

/**
 * Parametric 3D view of the populated board: PCB slab plus component bodies
 * placed at the reference layout coordinates, sized from the public datasheet
 * dimensions. Not the original WE CAD data.
 */
@Component({
  selector: 'app-board3d',
  standalone: true,
  template: `<div #host class="board3d-host"></div>
    @if (webglError) {
      <p class="webgl-fallback">3D view is not available in this browser (WebGL missing).</p>
    }
    <span class="model-count">{{ loadedModels() }} of {{ populatedSlots() }} parts use genuine WE models</span>`,
  styles: [
    '.board3d-host { position: absolute; inset: 0; display: block; }',
    '.model-count { position: absolute; bottom: 4px; left: 8px; font-size: 10px; color: #888; }',
  ],
})
export class Board3dComponent implements AfterViewInit, OnChanges, OnDestroy {
  webglError = false;
  loadedModels = signal(0);
  populatedSlots = signal(0);
  @ViewChild('host', { static: true }) host!: ElementRef<HTMLDivElement>;
  @Input() board: Board | null = null;
  @Input() assignment: Record<string, string | null> = {};
  @Input() components: ComponentEntry[] = [];

  private zone = inject(NgZone);
  private http = inject(HttpClient);
  private renderer?: THREE.WebGLRenderer;
  private scene = new THREE.Scene();
  private camera?: THREE.PerspectiveCamera;
  private controls?: OrbitControls;
  private group = new THREE.Group();
  private resizeObserver?: ResizeObserver;
  private raf = 0;

  ngAfterViewInit(): void {
    this.zone.runOutsideAngular(() => this.init());
  }

  private init(): void {
    const el = this.host.nativeElement;
    try {
      this.renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
    } catch {
      this.webglError = true;
      return;
    }
    this.renderer.setPixelRatio(window.devicePixelRatio);
    el.appendChild(this.renderer.domElement);

    this.camera = new THREE.PerspectiveCamera(42, 1, 0.1, 2000);

    this.scene.add(new THREE.AmbientLight(0xffffff, 1.1));
    const dir = new THREE.DirectionalLight(0xffffff, 1.8);
    dir.position.set(60, 120, 80);
    this.scene.add(dir);
    this.scene.add(this.group);

    this.controls = new OrbitControls(this.camera, this.renderer.domElement);
    this.controls.enableDamping = true;
    this.centerCamera();

    this.resizeObserver = new ResizeObserver(() => this.resize());
    this.resizeObserver.observe(el);
    this.resize();
    this.rebuild();

    const tick = () => {
      this.raf = requestAnimationFrame(tick);
      this.controls?.update();
      this.renderer?.render(this.scene, this.camera!);
    };
    tick();
  }

  private resize(): void {
    const el = this.host.nativeElement;
    const w = el.clientWidth || 400;
    const h = el.clientHeight || 300;
    this.camera!.aspect = w / h;
    this.camera!.updateProjectionMatrix();
    this.renderer!.setSize(w, h);
  }

  ngOnChanges(): void {
    this.rebuild();
    this.centerCamera();
  }

  /** frame the actual board (real EAGLE outline size) */
  private centerCamera(): void {
    if (!this.camera || !this.controls || !this.board) return;
    const [w, h] = this.board.size_mm;
    const cx = w / 2;
    const cz = -h / 2;
    this.controls.target.set(cx, 0, cz);
    this.camera.position.set(cx + w * 0.45, w * 0.85, cz + w * 0.95);
    this.camera.lookAt(cx, 0, cz);
  }

  private stlLoader = new STLLoader();
  private modelCache = new Map<string, Promise<THREE.BufferGeometry>>();

  /** genuine WE STEP model (converted to STL), if available for this part */
  private modelUrl(part: ComponentEntry): string | null {
    const fp = part.footprint;
    if (!fp) return null;
    // the WE-CMB-M package is shared across order codes; one model suffices
    const file = fp.startsWith('L_Wurth_WE-CMB-M_') ? 'L_Wurth_WE-CMB-M_744823210' : fp;
    return `assets/models/${file}.stl`;
  }

  private loadModel(url: string): Promise<THREE.BufferGeometry> {
    if (!this.modelCache.has(url)) {
      this.modelCache.set(url, this.fetchGeometry(url));
    }
    return this.modelCache.get(url)!;
  }

  private fetchGeometry(url: string, attempt = 0): Promise<THREE.BufferGeometry> {
    const absolute = url.startsWith('http') ? url : new URL(url, document.baseURI).href;
    return this.http
      .get(absolute, { responseType: 'arraybuffer' })
      .toPromise()
      .then((ab) => {
        if (!ab) throw new Error('empty model response');
        return new STLLoader().parse(ab);
      })
      .catch((err: any) => {
        if (attempt < 2) {
          // the network occasionally truncates large downloads; retry once
          console.warn('3D model fetch failed, retrying:', url, err?.status ?? err);
          return this.fetchGeometry(url, attempt + 1);
        }
        throw err;
      });
  }

  private addRealModel(part: ComponentEntry, slotKind: string, x: number, y: number, rot: string): void {
    const url = this.modelUrl(part);
    if (!url) return;
    this.loadModel(url)
      .then((geometry) => {
        geometry.computeVertexNormals();
        const mesh = new THREE.Mesh(
          geometry,
          new THREE.MeshStandardMaterial({
            color: KIND_COLORS[slotKind] ?? 0x888888,
            roughness: 0.55,
            metalness: 0.15,
          }),
        );
        // Global CAD->scene basis change only (same for every part): the
        // STEP models are already oriented with pins facing down and in
        // the PCB's XY rotation, so NO per-component rotation is applied.
        geometry.rotateX(-Math.PI / 2);
        geometry.computeVertexNormals();
        mesh.material.side = THREE.DoubleSide;
        // THT: position at pin 1 (from the pad registration). SMD: centre.
        const t = this.board?.model_transforms?.[(part as any).__slot]?.[(part as any).part_id] ??
          this.board?.model_transforms?.[(part as any).__slot]?.['__default'];
        if (t) {
          mesh.position.set(t.tx, 0, -t.ty);
        } else {
          mesh.position.set(x, 0, -y);
        }
        const fallback = this.group.getObjectByName(`fallback-${(part as any).__slot}`);
        if (fallback) this.group.remove(fallback);
        const ghost = this.group.getObjectByName(`fallback-outline-${(part as any).__slot}`);
        if (ghost) this.group.remove(ghost);
        this.group.add(mesh);
        this.zone.run(() => this.loadedModels.update((n) => n + 1));
        console.info('[3D] loaded', url);
      })
      .catch((err: any) => {
        console.warn('3D model load failed:', url, err);
        /* model not available: the parametric box stays as the fallback */
      });
  }

  /** real EAGLE outline details: mounting holes and silkscreen text */
  private addBoardDetails(): void {
    if (!this.board) return;
    for (const hole of this.board.holes ?? []) {
      const r = hole.drill / 2;
      const ring = new THREE.Mesh(
        new THREE.RingGeometry(r * 1.05, r * 1.7, 24),
        new THREE.MeshStandardMaterial({ color: 0xc9a227, metalness: 0.6, roughness: 0.4 }),
      );
      ring.rotation.x = -Math.PI / 2;
      ring.position.set(hole.x, 0.06, -hole.y);
      this.group.add(ring);
      const dark = new THREE.Mesh(
        new THREE.CircleGeometry(r * 1.02, 24),
        new THREE.MeshBasicMaterial({ color: 0x111111 }),
      );
      dark.rotation.x = -Math.PI / 2;
      dark.position.set(hole.x, 0.07, -hole.y);
      this.group.add(dark);
    }
  }

  /** exact copper texture rendered from the EAGLE data (top + bottom) */
  private addCopperTexture(): void {
    if (!this.board) return;
    const [w, h] = this.board.size_mm;
    const url = `assets/boards/textures/${this.board.order_code}.png`;
    new THREE.TextureLoader().load(url, (tex) => {
      tex.colorSpace = THREE.SRGBColorSpace;
      for (const bottom of [false, true]) {
        const plane = new THREE.Mesh(
          new THREE.PlaneGeometry(w, h),
          new THREE.MeshBasicMaterial({ map: tex, transparent: true }),
        );
        plane.rotation.x = bottom ? Math.PI / 2 : -Math.PI / 2;
        plane.position.set(w / 2, bottom ? -1.62 : 0.02, -h / 2);
        this.group.add(plane);
      }
    });
  }

  /** copper traces and pads from the EAGLE design file (top layer) */
  private addCopper(): void {
    if (!this.board) return;
    const mat = new THREE.MeshBasicMaterial({ color: 0xc9a227 });
    const geoms: THREE.BufferGeometry[] = [];
    for (const t of this.board.traces ?? []) {
      const bottom = t.kind.endsWith('_bottom');
      if (t.kind === 'via') {
        const r = (t as any).drill / 2;
        const ring = new THREE.Mesh(
          new THREE.RingGeometry(r, r * 1.6, 16),
          new THREE.MeshBasicMaterial({ color: 0xc9a227 }),
        );
        ring.rotation.x = -Math.PI / 2;
        ring.position.set((t as any).x, 0.06, -(t as any).y);
        this.group.add(ring);
        const hole = new THREE.Mesh(
          new THREE.CircleGeometry(r * 0.9, 16),
          new THREE.MeshBasicMaterial({ color: 0x111111 }),
        );
        hole.rotation.x = -Math.PI / 2;
        hole.position.set((t as any).x, 0.07, -(t as any).y);
        this.group.add(hole);
        continue;
      }
      if (t.kind === 'wire' || t.kind === 'wire_bottom') {
        const z = bottom ? -1.66 : 0.05;
        const dx = t.x2 - t.x1;
        const dy = t.y2 - t.y1;
        const len = Math.hypot(dx, dy);
        if (len < 0.01) continue;
        const g = new THREE.PlaneGeometry(len, t.width || 0.254);
        g.rotateX(-Math.PI / 2);
        g.rotateY(Math.atan2(dy, dx));
        g.translate((t.x1 + t.x2) / 2, bottom ? -1.66 : -0.05, -(t.y1 + t.y2) / 2);
        geoms.push(g);
      } else if (t.kind === 'rect' || t.kind === 'rect_bottom') {
        const g = new THREE.BoxGeometry(
          Math.abs(t.x2 - t.x1) || 0.01,
          0.02,
          Math.abs(t.y2 - t.y1) || 0.01,
        );
        g.translate((t.x1 + t.x2) / 2, bottom ? -1.66 : -0.05, -(t.y1 + t.y2) / 2);
        geoms.push(g);
      } else if (t.kind === 'polygon' || t.kind === 'polygon_bottom') {
        const shape = new THREE.Shape(
          t.vertices.map(([x, y]: number[]) => new THREE.Vector2(x, y)),
        );
        const g = new THREE.ShapeGeometry(shape);
        g.rotateX(-Math.PI / 2);  // lay the pour flat on the board
        if (bottom) g.translate(0, -1.66, 0);
        geoms.push(g);
      }
    }
    for (const p of this.board.pads ?? []) {
      if (p.kind === 'smd') {
        const g = new THREE.BoxGeometry(p.dx, 0.06, p.dy);
        g.translate(p.x, 0.08, -p.y);
        geoms.push(g);
      } else {
        const r = p.drill / 2;
        const ring = new THREE.RingGeometry(r, r * 1.6, 16);
        ring.rotateX(-Math.PI / 2);
        ring.translate(p.x, 0.06, -p.y);
        geoms.push(ring);
        const dark = new THREE.Mesh(
          new THREE.CircleGeometry(r * 0.95, 16),
          new THREE.MeshBasicMaterial({ color: 0x111111 }),
        );
        dark.rotation.x = -Math.PI / 2;
        dark.position.set(p.x, 0.07, -p.y);
        this.group.add(dark);
      }
    }
    if (geoms.length) {
      this.group.add(new THREE.Mesh(mergeGeometries(geoms, false), mat));
    }
    this.addSilkscreen();
  }

  /** silkscreen wires and text on the board top */
  private addSilkscreen(): void {
    if (!this.board) return;
    const mat = new THREE.MeshBasicMaterial({ color: 0xeeeeee });
    for (const item of this.board.silkscreen ?? []) {
      if (item.kind === 'wire') {
        const dx = item.x2 - item.x1;
        const dy = item.y2 - item.y1;
        const len = Math.hypot(dx, dy);
        if (len < 0.01) continue;
        const bottom = item.layer === '22' || item.layer === '103';
        const height = bottom ? -1.62 : 0.06;
        if (item.curve) {
          const angle = THREE.MathUtils.degToRad(item.curve);
          const radius = len / (2 * Math.sin(Math.abs(angle) / 2));
          const centerX = (item.x1 + item.x2) / 2 - (dy / len) * len / (2 * Math.tan(angle / 2));
          const centerY = (item.y1 + item.y2) / 2 + (dx / len) * len / (2 * Math.tan(angle / 2));
          const start = Math.atan2(item.y1 - centerY, item.x1 - centerX);
          const segments = Math.max(8, Math.ceil(Math.abs(item.curve) / 5));
          const points = Array.from({ length: segments + 1 }, (_, index) => {
            const theta = start + angle * index / segments;
            return new THREE.Vector3(
              centerX + radius * Math.cos(theta),
              height,
              -(centerY + radius * Math.sin(theta)),
            );
          });
          const curve = new THREE.CatmullRomCurve3(points, false, 'centripetal');
          const arc = new THREE.TubeGeometry(
            curve,
            segments,
            (item.width || 0.127) / 2,
            4,
            false,
          );
          this.group.add(new THREE.Mesh(arc, mat));
          continue;
        }
        const g = new THREE.PlaneGeometry(len, item.width || 0.127);
        g.rotateX(bottom ? Math.PI / 2 : -Math.PI / 2);
        g.rotateY((bottom ? -1 : 1) * Math.atan2(dy, dx));
        g.translate((item.x1 + item.x2) / 2, height, -(item.y1 + item.y2) / 2);
        this.group.add(new THREE.Mesh(g, mat));
      } else {
        const plane = this.textPlane(item.text, Math.max(0.6, item.size || 1.0));
        const bottom = item.layer === '22' || item.layer === '103';
        plane.rotation.x = bottom ? Math.PI / 2 : -Math.PI / 2;
        plane.position.set(item.x, bottom ? -1.62 : 0.06, -item.y);
        this.group.add(plane);
      }
    }
  }

  /** flat text plane printed on the board (real silkscreen, no billboard) */
  private textPlane(text: string, heightMm: number): THREE.Mesh {
    const aspect = Math.max(2, text.length * 0.7);
    const canvas = document.createElement('canvas');
    canvas.width = Math.round(256 * aspect);
    canvas.height = 128;
    const ctx = canvas.getContext('2d')!;
    ctx.fillStyle = '#ffffff';
    ctx.font = 'bold 96px sans-serif';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(text, canvas.width / 2, 64);
    const tex = new THREE.CanvasTexture(canvas);
    const plane = new THREE.Mesh(
      new THREE.PlaneGeometry(heightMm * aspect, heightMm),
      new THREE.MeshBasicMaterial({ map: tex, transparent: true }),
    );
    return plane;
  }

  private labelSprite(text: string): THREE.Sprite {
    const canvas = document.createElement('canvas');
    canvas.width = 128;
    canvas.height = 48;
    const ctx = canvas.getContext('2d')!;
    // silkscreen text: white, sitting on the board surface
    ctx.fillStyle = '#0b6b3a';
    ctx.fillRect(0, 0, 128, 48);
    ctx.fillStyle = '#ffffff';
    ctx.font = 'bold 28px sans-serif';
    ctx.textAlign = 'center';
    ctx.fillText(text, 64, 34);
    const sprite = new THREE.Sprite(
      new THREE.SpriteMaterial({ map: new THREE.CanvasTexture(canvas), depthTest: false }),
    );
    sprite.scale.set(16, 6, 1);
    return sprite;
  }

  private rebuild(): void {
    if (!this.renderer || !this.board) return;
    this.group.clear();
    const [w, h] = this.board.size_mm;

    const shape = new THREE.Shape();
    const outline = this.board.outline?.length
      ? this.board.outline
      : [[0, 0], [w, 0], [w, h], [0, h]];
    shape.moveTo(outline[0][0], outline[0][1]);
    for (const [x, y] of outline.slice(1)) shape.lineTo(x, y);
    shape.closePath();
    const geometry = new THREE.ExtrudeGeometry(shape, { depth: 1.6, bevelEnabled: false });
    geometry.rotateX(-Math.PI / 2);
    const pcb = new THREE.Mesh(
      geometry,
      new THREE.MeshStandardMaterial({ color: 0x0b6b3a, roughness: 0.8 }),
    );
    pcb.position.y = -1.6;
    this.group.add(pcb);
    const edges = new THREE.LineSegments(
      new THREE.EdgesGeometry(pcb.geometry),
      new THREE.LineBasicMaterial({ color: 0x666666 }),
    );
    edges.position.copy(pcb.position);
    this.group.add(edges);
    this.addBoardDetails();
    this.addCopperTexture();

    this.populatedSlots.set(Object.values(this.assignment).filter(Boolean).length);
    const placed = new Map(this.board.layout.map((l) => [l.slot, l]));
    for (const slot of this.board.slots) {
      const partId = this.assignment[slot.slot_id];
      const pos = placed.get(slot.slot_id);
      if (!partId || !pos) continue;
      const part = this.components.find((c) => c.part_id === partId);
      if (!part) continue;
      (part as any).__slot = slot.slot_id;
      this.addRealModel(part, slot.kind, pos.x, pos.y, pos.rot ?? 'R0');
      const [dx, dz, dy] = part.dims_mm ?? [6, 6, 6];
      const mesh = new THREE.Mesh(
        new THREE.BoxGeometry(dx, dy, dz),
        new THREE.MeshStandardMaterial({
          color: KIND_COLORS[slot.kind] ?? 0x888888,
          roughness: 0.55,
        }),
      );
      mesh.position.set(pos.x, dy / 2, pos.y);
      mesh.name = `fallback-${slot.slot_id}`;
      this.group.add(mesh);
      const outline = new THREE.LineSegments(
        new THREE.EdgesGeometry(mesh.geometry),
        new THREE.LineBasicMaterial({ color: 0x222222 }),
      );
      outline.position.copy(mesh.position);
      outline.name = `fallback-outline-${slot.slot_id}`;
      this.group.add(outline);
      const label = this.textPlane(slot.slot_id, 2.0);
      label.position.set(pos.x, 0.035, -pos.y);
      this.group.add(label);
    }
  }

  ngOnDestroy(): void {
    cancelAnimationFrame(this.raf);
    this.resizeObserver?.disconnect();
    this.controls?.dispose();
    this.renderer?.dispose();
  }
}
