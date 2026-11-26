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
} from '@angular/core';
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { Board, ComponentEntry } from './models';

const KIND_COLORS: Record<string, number> = {
  cmc: 0x3a3a3a,
  diff_choke: 0x3a3a3a,
  x_cap: 0xc0272d,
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
  template: '<div #host class="board3d-host"></div>@if (webglError) {<p class="webgl-fallback">3D view is not available in this browser (WebGL missing).</p>}',
  styles: ['.board3d-host { position: absolute; inset: 0; display: block; }'],
})
export class Board3dComponent implements AfterViewInit, OnChanges, OnDestroy {
  webglError = false;
  @ViewChild('host', { static: true }) host!: ElementRef<HTMLDivElement>;
  @Input() board: Board | null = null;
  @Input() assignment: Record<string, string | null> = {};
  @Input() components: ComponentEntry[] = [];

  private zone = inject(NgZone);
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
    const cz = h / 2;
    this.controls.target.set(cx, 0, cz);
    this.camera.position.set(cx + w * 0.45, w * 0.85, cz + w * 0.95);
    this.camera.lookAt(cx, 0, cz);
  }

  private labelSprite(text: string): THREE.Sprite {
    const canvas = document.createElement('canvas');
    canvas.width = 128;
    canvas.height = 48;
    const ctx = canvas.getContext('2d')!;
    ctx.fillStyle = '#ffffff';
    ctx.font = 'bold 30px sans-serif';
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

    const pcb = new THREE.Mesh(
      new THREE.BoxGeometry(w, 1.6, h),
      new THREE.MeshStandardMaterial({ color: 0x2b2b2b, roughness: 0.8 }),
    );
    pcb.position.set(w / 2, -0.8, h / 2);
    this.group.add(pcb);
    const edges = new THREE.LineSegments(
      new THREE.EdgesGeometry(pcb.geometry),
      new THREE.LineBasicMaterial({ color: 0x000000 }),
    );
    edges.position.copy(pcb.position);
    this.group.add(edges);

    const placed = new Map(this.board.layout.map((l) => [l.slot, l]));
    for (const slot of this.board.slots) {
      const partId = this.assignment[slot.slot_id];
      const pos = placed.get(slot.slot_id);
      if (!partId || !pos) continue;
      const part = this.components.find((c) => c.part_id === partId);
      if (!part) continue;
      const [dx, dz, dy] = part.dims_mm ?? [6, 6, 6];
      const mesh = new THREE.Mesh(
        new THREE.BoxGeometry(dx, dy, dz),
        new THREE.MeshStandardMaterial({
          color: KIND_COLORS[slot.kind] ?? 0x888888,
          roughness: 0.55,
        }),
      );
      mesh.position.set(pos.x, dy / 2, pos.y);
      this.group.add(mesh);
      const outline = new THREE.LineSegments(
        new THREE.EdgesGeometry(mesh.geometry),
        new THREE.LineBasicMaterial({ color: 0x222222 }),
      );
      outline.position.copy(mesh.position);
      this.group.add(outline);
      const label = this.labelSprite(slot.slot_id);
      label.position.set(pos.x, dy + 6, pos.y);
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
