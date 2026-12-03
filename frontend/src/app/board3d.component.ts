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
import { STLLoader } from 'three/addons/loaders/STLLoader.js';
import { HttpClient } from '@angular/common/http';
import { Board, ComponentEntry } from './models';
import { boardShape, EagleBoardLayers } from './board3d-layers';
import { resolveModelTransform, transformModelGeometry } from './board3d-transform';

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

@Component({
  selector: 'app-board3d',
  standalone: true,
  template: `<div #host class="board3d-host"></div>
    @if (webglError) {
      <p class="webgl-fallback">3D view is not available in this browser (WebGL missing).</p>
    }
    <span class="model-count"
      >{{ loadedModels() }} of {{ populatedSlots() }} parts use genuine WE models</span
    >`,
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
  private modelCache = new Map<string, Promise<THREE.BufferGeometry>>();
  private revision = 0;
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

  private centerCamera(): void {
    if (!this.camera || !this.controls || !this.board) return;
    const [w, h] = this.board.size_mm;
    const cx = w / 2;
    const cz = -h / 2;
    this.controls.target.set(cx, 0, cz);
    this.camera.position.set(cx + w * 0.45, w * 0.85, cz + w * 0.95);
    this.camera.lookAt(cx, 0, cz);
  }

  private modelUrl(part: ComponentEntry): string | null {
    const fp = part.footprint;
    if (!fp) return null;
    const file = fp.startsWith('L_Wurth_WE-CMB-M_') ? 'L_Wurth_WE-CMB-M_744823210' : fp;
    return `assets/models/${file}.stl`;
  }

  private loadModel(url: string): Promise<THREE.BufferGeometry> {
    if (!this.modelCache.has(url)) this.modelCache.set(url, this.fetchGeometry(url));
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
        if (attempt < 2) return this.fetchGeometry(url, attempt + 1);
        throw err;
      });
  }

  private addRealModel(part: ComponentEntry, slot: string, layout: Board['layout'][number]): void {
    const url = this.modelUrl(part);
    if (!url || !this.board) return;
    const transform = resolveModelTransform(this.board, slot, part.part_id, layout);
    const revision = this.revision;
    this.loadModel(url)
      .then((cached) => {
        if (revision !== this.revision) return;
        const geometry = cached.clone();
        transformModelGeometry(geometry, transform);
        const mesh = new THREE.Mesh(
          geometry,
          new THREE.MeshStandardMaterial({
            color: KIND_COLORS[part.kind] ?? 0x888888,
            roughness: 0.55,
            metalness: 0.15,
            side: THREE.DoubleSide,
          }),
        );
        mesh.position.set(transform.tx, 0, -transform.ty);
        const fallback = this.group.getObjectByName(`fallback-${slot}`);
        const outline = this.group.getObjectByName(`fallback-outline-${slot}`);
        if (fallback) this.group.remove(fallback);
        if (outline) this.group.remove(outline);
        this.group.add(mesh);
        this.zone.run(() => this.loadedModels.update((n) => n + 1));
      })
      .catch(() => {
        // The parametric body remains when WE has no usable public 3D model.
      });
  }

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
    return new THREE.Mesh(
      new THREE.PlaneGeometry(heightMm * aspect, heightMm),
      new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(canvas), transparent: true }),
    );
  }

  private rebuild(): void {
    if (!this.renderer || !this.board) return;
    this.revision++;
    this.group.clear();
    this.loadedModels.set(0);
    const shape = boardShape(this.board);
    const geometry = new THREE.ExtrudeGeometry(shape, { depth: 1.6, bevelEnabled: false });
    geometry.rotateX(-Math.PI / 2);
    const pcb = new THREE.Mesh(
      geometry,
      new THREE.MeshStandardMaterial({ color: 0x0b6b3a, roughness: 0.8 }),
    );
    pcb.position.y = -1.6;
    this.group.add(pcb);
    this.group.add(new EagleBoardLayers(this.board).build());

    this.populatedSlots.set(Object.values(this.assignment).filter(Boolean).length);
    const placed = new Map(this.board.layout.map((layout) => [layout.slot, layout]));
    for (const slot of this.board.slots) {
      const partId = this.assignment[slot.slot_id];
      const pos = placed.get(slot.slot_id);
      if (!partId || !pos) continue;
      const part = this.components.find((candidate) => candidate.part_id === partId);
      if (!part) continue;
      const transform = resolveModelTransform(this.board, slot.slot_id, part.part_id, pos);
      this.addRealModel(part, slot.slot_id, pos);
      const [dx, dz, dy] = part.dims_mm ?? [6, 6, 6];
      const mesh = new THREE.Mesh(
        new THREE.BoxGeometry(dx, dy, dz),
        new THREE.MeshStandardMaterial({
          color: KIND_COLORS[slot.kind] ?? 0x888888,
          roughness: 0.55,
        }),
      );
      mesh.position.set(transform.body_tx ?? pos.x, dy / 2, -(transform.body_ty ?? pos.y));
      mesh.rotation.y = -THREE.MathUtils.degToRad(transform.rot);
      mesh.name = `fallback-${slot.slot_id}`;
      this.group.add(mesh);
      const outline = new THREE.LineSegments(
        new THREE.EdgesGeometry(mesh.geometry),
        new THREE.LineBasicMaterial({ color: 0x222222 }),
      );
      outline.position.copy(mesh.position);
      outline.rotation.copy(mesh.rotation);
      outline.name = `fallback-outline-${slot.slot_id}`;
      this.group.add(outline);
      const label = this.textPlane(slot.slot_id, 2.0);
      label.geometry.rotateX(-Math.PI / 2);
      label.position.set(pos.x, 0.07, -pos.y);
      this.group.add(label);
    }
  }

  ngOnDestroy(): void {
    this.revision++;
    cancelAnimationFrame(this.raf);
    this.resizeObserver?.disconnect();
    this.controls?.dispose();
    this.renderer?.dispose();
  }
}
