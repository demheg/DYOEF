import { Component, OnInit, computed, inject, signal } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { SelectModule } from 'primeng/select';
import { SelectButtonModule } from 'primeng/selectbutton';
import { InputNumberModule } from 'primeng/inputnumber';
import { ButtonModule } from 'primeng/button';
import { CardModule } from 'primeng/card';
import { DragDropModule } from 'primeng/dragdrop';
import { ChartModule } from 'primeng/chart';
import { TagModule } from 'primeng/tag';
import { MessageModule } from 'primeng/message';

import { ApiService, downloadBlob } from './api.service';
import {
  Board,
  ComponentEntry,
  Conditions,
  DesignRequest,
  SimResult,
  SpiceSimulator,
} from './models';

const KIND_LABELS: Record<string, string> = {
  x_cap: 'X capacitor',
  y_cap: 'Y capacitor',
  smt_cap: 'capacitor',
  cmc: 'common mode choke',
  diff_choke: 'differential choke',
  resistor: 'resistor',
  fuse: 'fuse',
  vdr: 'varistor',
};

/** slot kinds that accept capacitor library entries */
const CAP_SLOTS = new Set(['x_cap', 'y_cap', 'smt_cap']);

@Component({
  selector: 'app-root',
  imports: [
    CommonModule,
    FormsModule,
    SelectModule,
    SelectButtonModule,
    InputNumberModule,
    ButtonModule,
    CardModule,
    DragDropModule,
    ChartModule,
    TagModule,
    MessageModule,
  ],
  templateUrl: './app.html',
  styleUrl: './app.scss',
})
export class App implements OnInit {
  private api = inject(ApiService);
  readonly KIND_LABELS = KIND_LABELS;

  boards = signal<Board[]>([]);
  board = signal<Board | null>(null);
  components = signal<ComponentEntry[]>([]);
  assignment = signal<Record<string, string | null>>({});
  result = signal<SimResult | null>(null);
  error = signal<string | null>(null);
  dragged = signal<ComponentEntry | null>(null);

  conditions: Conditions = {
    mode: 'dm',
    z_source_ohm: 50,
    z_load_ohm: 50,
    f_start_hz: 10e3,
    f_stop: 100e6,
    points: 201,
  };

  modeOptions = [
    { label: 'Differential mode', value: 'dm' },
    { label: 'Common mode', value: 'cm' },
  ];

  ngOnInit(): void {
    this.api.boards().subscribe((b) => this.boards.set(b));
    this.api.components().subscribe((c) => this.components.set(c));
  }

  selectBoard(orderCode: string): void {
    const b = this.boards().find((x) => x.order_code === orderCode) ?? null;
    this.board.set(b);
    this.assignment.set({});
    this.result.set(null);
    this.error.set(null);
  }

  partById(partId: string | null): ComponentEntry | null {
    if (!partId) return null;
    return this.components().find((c) => c.part_id === partId) ?? null;
  }

  slotAccepts(slotKind: string, part: ComponentEntry): boolean {
    if (CAP_SLOTS.has(slotKind)) return part.kind === 'capacitor';
    return slotKind === part.kind;
  }

  compatibleParts(slotKind: string): ComponentEntry[] {
    return this.components().filter((c) => this.slotAccepts(slotKind, c));
  }

  slotKindsOfBoard(): string[] {
    const b = this.board();
    if (!b) return [];
    return [...new Set(b.slots.map((s) => s.kind))];
  }

  onDrop(slotId: string, slotKind: string): void {
    const part = this.dragged();
    if (!part) return;
    if (!this.slotAccepts(slotKind, part)) {
      this.error.set(`${part.series} is a ${part.kind}, slot needs a ${KIND_LABELS[slotKind] ?? slotKind}`);
      return;
    }
    this.error.set(null);
    this.assignment.update((a) => ({ ...a, [slotId]: part.part_id }));
    this.dragged.set(null);
    this.refresh();
  }

  clearSlot(slotId: string): void {
    this.assignment.update((a) => ({ ...a, [slotId]: null }));
    this.refresh();
  }

  request(): DesignRequest {
    return {
      board: this.board()!.order_code,
      assignment: this.assignment(),
      conditions: this.conditions,
    };
  }

  refresh(): void {
    if (!this.board()) return;
    this.api.simulate(this.request()).subscribe({
      next: (r) => {
        this.result.set(r);
        this.error.set(null);
      },
      error: (e) => this.error.set(e.error?.detail ?? 'simulation failed'),
    });
  }

  exportSpice(sim: SpiceSimulator): void {
    this.api
      .exportSpice(this.request(), sim)
      .subscribe((b) => downloadBlob(b, `${this.board()!.order_code}_${sim}.cir`));
  }

  exportKicad(): void {
    this.api
      .exportKicad(this.request())
      .subscribe((b) => downloadBlob(b, `${this.board()!.order_code}_kicad.zip`));
  }

  exportSummary(): void {
    this.api
      .exportSummary(this.request())
      .subscribe((b) => downloadBlob(b, `${this.board()!.order_code}_summary.md`));
  }

  formatPart(p: ComponentEntry | null): string {
    if (!p) return 'empty';
    const oc = p.order_code ? ` [${p.order_code}]` : '';
    return `${p.series}${oc}`;
  }

  chartData = computed(() => {
    const r = this.result();
    if (!r) return null;
    const labels = r.points.map((p) => p.frequency_hz);
    return {
      labels,
      datasets: [
        {
          label: `Insertion loss (${r.mode.toUpperCase()}) [dB]`,
          data: r.points.map((p) => p.insertion_loss_db),
          borderColor: '#00549f',
          backgroundColor: '#00549f',
          pointRadius: 0,
          borderWidth: 2,
          yAxisID: 'y',
        },
        {
          label: '|Zin| [ohm]',
          data: r.points.map((p) => p.zin_mag_ohm),
          borderColor: '#e3000f',
          backgroundColor: '#e3000f',
          pointRadius: 0,
          borderWidth: 2,
          yAxisID: 'y1',
        },
      ],
    };
  });

  chartOptions: any = {
    responsive: true,
    maintainAspectRatio: false,
    scales: {
      x: { type: 'logarithmic', title: { display: true, text: 'Frequency [Hz]' } },
      y: { position: 'left', title: { display: true, text: 'Insertion loss [dB]' } },
      y1: {
        position: 'right',
        type: 'logarithmic',
        title: { display: true, text: '|Zin| [ohm]' },
        grid: { drawOnChartArea: false },
      },
    },
    plugins: { legend: { position: 'bottom' } },
  };
}
