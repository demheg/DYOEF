import {
  Component,
  ElementRef,
  OnInit,
  ViewChild,
  computed,
  inject,
  signal,
} from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { DomSanitizer, SafeHtml } from '@angular/platform-browser';
import { SelectModule } from 'primeng/select';
import { InputNumberModule } from 'primeng/inputnumber';
import { ButtonModule } from 'primeng/button';
import { ChartModule } from 'primeng/chart';
import { TagModule } from 'primeng/tag';
import { TabsModule } from 'primeng/tabs';

import { ApiService, downloadBlob } from './api.service';
import {
  Board,
  ComponentEntry,
  Conditions,
  DesignRequest,
  SimResult,
  SpiceSimulator,
  formatEng,
  formatValue,
} from './models';
import { Board3dComponent } from './board3d.component';

@Component({
  selector: 'app-root',
  imports: [
    CommonModule,
    FormsModule,
    SelectModule,
    InputNumberModule,
    ButtonModule,
    ChartModule,
    TagModule,
    TabsModule,
    Board3dComponent,
  ],
  templateUrl: './app.html',
  styleUrl: './app.scss',
})
export class App implements OnInit {
  private api = inject(ApiService);
  private sanitizer = inject(DomSanitizer);
  @ViewChild('schematicHost') schematicHost?: ElementRef<HTMLDivElement>;

  boards = signal<Board[]>([]);
  board = signal<Board | null>(null);
  components = signal<ComponentEntry[]>([]);
  assignment = signal<Record<string, string | null>>({});
  result = signal<SimResult | null>(null);
  error = signal<string | null>(null);
  schematic = signal<SafeHtml>('');
  selectedSlot = signal<string | null>(null);
  view = signal<'schematic' | '3d' | 'photo'>('schematic');
  readonly formatValue = formatValue;
  readonly formatEng = formatEng;

  conditions: Conditions = {
    mode: 'dm',
    z_source_ohm: 50,
    z_load_ohm: 50,
    f_start_hz: 10e3,
    f_stop: 100e6,
    points: 201,
  };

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
    this.selectedSlot.set(null);
    this.schematic.set('');
    this.view.set('schematic');
    if (b) {
      this.api.schematic(b.order_code).subscribe((svg) => {
        this.schematic.set(this.sanitizer.bypassSecurityTrustHtml(svg));
        setTimeout(() => this.bindSchematic(), 0);
      });
    }
  }

  // ---- slot / part logic -------------------------------------------------

  slotAccepts(slotKind: string, part: ComponentEntry): boolean {
    switch (slotKind) {
      case 'x_cap':
        return part.kind === 'capacitor' && part.safety_class === 'X2';
      case 'y_cap':
        return part.kind === 'capacitor' && (part.safety_class ?? '').includes('Y');
      case 'smt_cap':
        return part.kind === 'capacitor';
      default:
        return slotKind === part.kind;
    }
  }

  compatibleParts(slotKind: string): ComponentEntry[] {
    return this.components().filter((c) => this.slotAccepts(slotKind, c));
  }

  /** p-select option groups: one group per product series */
  groupedOptions(slotKind: string): any[] {
    const groups = new Map<string, any[]>();
    for (const p of this.compatibleParts(slotKind)) {
      const label = `${p.order_code ?? p.part_id} - ${formatValue(p)}`;
      if (!groups.has(p.series)) groups.set(p.series, []);
      groups.get(p.series)!.push({ label, value: p.part_id });
    }
    return [...groups.entries()].map(([series, items]) => ({ label: series, items }));
  }

  onPartChange(slotId: string, partId: string | null): void {
    this.assignment.update((a) => ({ ...a, [slotId]: partId }));
    this.selectedSlot.set(slotId);
    this.refresh();
    this.updateSchematicValues();
  }

  selectSlot(slotId: string): void {
    this.selectedSlot.set(slotId);
    this.highlightSchematicSlot();
  }

  partById(partId: string | null | undefined): ComponentEntry | null {
    if (!partId) return null;
    return this.components().find((c) => c.part_id === partId) ?? null;
  }

  selectedPart = computed<ComponentEntry | null>(() => {
    const slot = this.selectedSlot();
    if (!slot) return null;
    return this.partById(this.assignment()[slot]);
  });

  // ---- schematic ----------------------------------------------------------

  private bindSchematic(): void {
    const host = this.schematicHost?.nativeElement;
    if (!host) return;
    host.querySelectorAll<SVGGElement>('[data-slot]').forEach((g) => {
      g.addEventListener('click', () => {
        this.selectSlot(g.getAttribute('data-slot')!);
      });
    });
    this.updateSchematicValues();
  }

  private updateSchematicValues(): void {
    const host = this.schematicHost?.nativeElement;
    if (!host) return;
    host.querySelectorAll<SVGTextElement>('[data-slot-value]').forEach((t) => {
      const slot = t.getAttribute('data-slot-value')!;
      t.textContent = this.partById(this.assignment()[slot])?.order_code ?? '';
    });
    // 7449983: toggle the alternative second stage (CMC2 vs L1/L2)
    const a = this.assignment();
    const useDiff = !a['CMC2'] && (a['L1'] || a['L2']);
    host.querySelectorAll<SVGGElement>('[data-alt="diff"]').forEach((g) => {
      g.style.display = useDiff ? '' : 'none';
    });
    host.querySelectorAll<SVGGElement>('[data-slot="CMC2"]').forEach((g) => {
      g.style.display = useDiff ? 'none' : '';
    });
    this.highlightSchematicSlot();
  }

  private highlightSchematicSlot(): void {
    const host = this.schematicHost?.nativeElement;
    const sel = this.selectedSlot();
    host?.querySelectorAll<SVGGElement>('[data-slot]').forEach((g) => {
      g.classList.toggle('slot-selected', g.getAttribute('data-slot') === sel);
    });
  }

  // ---- simulation / export ------------------------------------------------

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
      .subscribe((b) => downloadBlob(b, `${this.board()!.order_code}_summary.pdf`));
  }

  chartData = computed(() => {
    const r = this.result();
    if (!r) return null;
    const labels = r.dm.points.map((p) => p.frequency_hz);
    const ds = (label: string, data: number[], color: string, axis: string, dash: number[]) => ({
      label,
      data,
      borderColor: color,
      backgroundColor: color,
      pointRadius: 0,
      borderWidth: 2,
      borderDash: dash,
      yAxisID: axis,
    });
    return {
      labels,
      datasets: [
        ds('IL differential [dB]', r.dm.points.map((p) => p.insertion_loss_db), '#00549f', 'y', []),
        ds('IL common mode [dB]', r.cm.points.map((p) => p.insertion_loss_db), '#cc0000', 'y', []),
        ds('|Zin| DM [Ω]', r.dm.points.map((p) => p.zin_mag_ohm), '#00549f', 'y1', [5, 4]),
        ds('|Zin| CM [Ω]', r.cm.points.map((p) => p.zin_mag_ohm), '#cc0000', 'y1', [5, 4]),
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
        title: { display: true, text: '|Zin| [Ω]' },
        grid: { drawOnChartArea: false },
      },
    },
    plugins: { legend: { position: 'bottom', labels: { boxWidth: 14, font: { size: 10 } } } },
  };
}
