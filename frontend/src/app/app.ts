import { Component, ElementRef, OnInit, ViewChild, computed, inject, signal } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { DomSanitizer, SafeHtml } from '@angular/platform-browser';
import { SelectModule } from 'primeng/select';
import { ButtonModule } from 'primeng/button';
import { ChartModule } from 'primeng/chart';
import { TagModule } from 'primeng/tag';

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
import { functionColor, toneColor, WE_COLORS } from './we-palette';

const FREQUENCY_TICKS = [1, 10, 100, 1e3, 1e4, 1e5, 1e6, 1e7, 1e8, 1e9];

export function frequencyTickLabel(value: number): string {
  if (value >= 1e9) return `${value / 1e9} GHz`;
  if (value >= 1e6) return `${value / 1e6} MHz`;
  if (value >= 1e3) return `${value / 1e3} kHz`;
  return `${value} Hz`;
}

@Component({
  selector: 'app-root',
  imports: [
    CommonModule,
    FormsModule,
    SelectModule,
    ButtonModule,
    ChartModule,
    TagModule,
    Board3dComponent,
  ],
  templateUrl: './app.html',
  styleUrl: './app.scss',
})
export class App implements OnInit {
  private api = inject(ApiService);
  private sanitizer = inject(DomSanitizer);
  private simulationRevision = 0;
  @ViewChild('schematicHost') schematicHost?: ElementRef<HTMLDivElement>;

  boards = signal<Board[]>([]);
  board = signal<Board | null>(null);
  components = signal<ComponentEntry[]>([]);
  assignment = signal<Record<string, string | null>>({});
  result = signal<SimResult | null>(null);
  componentResult = signal<SimResult | null>(null);
  error = signal<string | null>(null);
  schematic = signal<SafeHtml>('');
  selectedSlot = signal<string | null>(null);
  menuSlot = signal<string | null>(null);
  menuSeries = signal<string | null>(null);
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
    this.api.boards().subscribe((b) => {
      // the line filter is offered as its four size variants; the base
      // 7449981 entry is not listed separately
      this.boards.set(
        b
          .filter((x) => x.order_code !== '7449981')
          .map((x) => {
            const name = x.name
              .replace(/^Evaluation Board\s*/i, '')
              .replace(/\s+-\s+WE-.*$/i, '')
              .trim();
            return { ...x, label: `${x.order_code} — Evaluation board ${name}` };
          })
          .sort((a, b) => a.order_code.localeCompare(b.order_code, undefined, { numeric: true })),
      );
    });
    this.api.components().subscribe((c) => this.components.set(c));
  }

  selectBoard(orderCode: string): void {
    const b = this.boards().find((x) => x.order_code === orderCode) ?? null;
    this.simulationRevision++;
    this.board.set(b);
    this.assignment.set({});
    this.result.set(null);
    this.componentResult.set(null);
    this.error.set(null);
    this.selectedSlot.set(null);
    this.schematic.set('');
    if (b) {
      this.api.schematic(b.order_code).subscribe((svg) => {
        this.schematic.set(this.sanitizer.bypassSecurityTrustHtml(svg));
        setTimeout(() => this.bindSchematic(), 0);
      });
      this.refresh();
    }
  }

  resetDesign(): void {
    this.simulationRevision++;
    this.assignment.set({});
    this.result.set(null);
    this.componentResult.set(null);
    this.error.set(null);
    this.selectedSlot.set(null);
    this.closeMenu();
    this.updateSchematicValues();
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

  compatibleParts(
    slotKind: string,
    allowedSeries?: string[] | null,
    allowedPrefixes?: string[] | null,
    allowedPartIds?: string[] | null,
  ): ComponentEntry[] {
    return this.components().filter(
      (c) =>
        this.slotAccepts(slotKind, c) &&
        (!allowedSeries || allowedSeries.includes(c.series)) &&
        (!allowedPrefixes ||
          (c.order_code != null && allowedPrefixes.some((p) => c.order_code!.startsWith(p)))) &&
        (!allowedPartIds || allowedPartIds.includes(c.part_id)),
    );
  }

  /** p-select option groups: one group per product series */
  groupedOptions(
    slotKind: string,
    allowedSeries?: string[] | null,
    allowedPrefixes?: string[] | null,
    allowedPartIds?: string[] | null,
  ): any[] {
    const groups = new Map<string, any[]>();
    for (const p of this.compatibleParts(
      slotKind,
      allowedSeries,
      allowedPrefixes,
      allowedPartIds,
    )) {
      const label = `${p.order_code ?? p.part_id} - ${formatValue(p)}`;
      const details = this.optionDetails(p);
      if (!groups.has(p.series)) groups.set(p.series, []);
      groups.get(p.series)!.push({ label, value: p.part_id, details });
    }
    return [...groups.entries()].map(([series, items]) => ({ label: series, items }));
  }

  onPartChange(slotId: string, partId: string | null): void {
    this.assignment.update((a) => ({ ...a, [slotId]: partId }));
    this.selectedSlot.set(slotId);
    this.refresh();
    this.updateSchematicValues();
  }

  /** second line in the dropdown: the ratings that matter for the choice */
  optionDetails(p: ComponentEntry): string {
    const out: string[] = [];
    if (p.rated_current_a) out.push(`${p.rated_current_a} A`);
    if (p.dcr_ohm) out.push(`DCR ${formatEng(p.dcr_ohm, 'Ω')}`);
    if (p.esr_ohm) out.push(`ESR ${formatEng(p.esr_ohm, 'Ω')}`);
    if (p.rated_voltage_v) out.push(p.rated_voltage_v);
    if (p.safety_class) out.push(p.safety_class);
    return out.join('  |  ');
  }

  selectSlot(slotId: string): void {
    this.selectedSlot.set(slotId);
    this.closeMenu();
    this.highlightSchematicSlot();
    this.refresh();
  }

  partById(partId: string | null | undefined): ComponentEntry | null {
    if (!partId) return null;
    return this.components().find((c) => c.part_id === partId) ?? null;
  }

  selectedPart = computed<ComponentEntry | null>(() => {
    const slot = this.selectedSlot();
    if (!slot) return null;
    return this.partById(this.effectivePartId(slot));
  });

  // ---- schematic ----------------------------------------------------------

  private bindSchematic(): void {
    const host = this.schematicHost?.nativeElement;
    if (!host) return;
    host.querySelectorAll<SVGGElement>('[data-slot]').forEach((g) => {
      g.addEventListener('click', () => {
        this.selectSlot(g.getAttribute('data-slot')!);
      });
      g.addEventListener('contextmenu', (event) => {
        event.preventDefault();
        this.openMenu(g.getAttribute('data-slot')!);
      });
    });
    this.updateSchematicValues();
  }

  private updateSchematicValues(): void {
    const host = this.schematicHost?.nativeElement;
    if (!host) return;
    host.querySelectorAll<SVGTextElement>('[data-slot-series]').forEach((t) => {
      const slot = t.getAttribute('data-slot-series')!;
      t.textContent = this.partById(this.effectivePartId(slot))?.series ?? '';
    });
    host.querySelectorAll<SVGTextElement>('[data-slot-value]').forEach((t) => {
      const slot = t.getAttribute('data-slot-value')!;
      const part = this.partById(this.effectivePartId(slot));
      t.textContent = part ? (part.order_code ?? part.part_id) : '';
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
    host?.style.setProperty('--selected-part-color', functionColor(this.slotKind(sel ?? '')));
    host?.querySelectorAll<SVGGElement>('[data-slot]').forEach((g) => {
      g.classList.toggle('slot-selected', g.getAttribute('data-slot') === sel);
    });
  }

  // ---- cascaded series -> part menu -------------------------------------

  isFixed(slotId: string): boolean {
    return !!this.board()?.slots.find((s) => s.slot_id === slotId)?.fixed_part;
  }

  /** fixed slots (e.g. the fuse on 7449984) resolve to their fixed part */
  effectivePartId(slotId: string): string | null {
    const fixed = this.board()?.slots.find((s) => s.slot_id === slotId)?.fixed_part;
    return this.assignment()[slotId] ?? fixed ?? null;
  }

  openMenu(slotId: string): void {
    this.selectedSlot.set(slotId);
    this.highlightSchematicSlot();
    this.refresh();
    if (this.isFixed(slotId)) return; // fixed parts cannot be changed
    this.menuSeries.set(null);
    this.menuSlot.set(slotId);
  }

  closeMenu(): void {
    this.menuSlot.set(null);
  }

  choosePart(partId: string): void {
    const slot = this.menuSlot();
    if (slot) this.onPartChange(slot, partId);
    this.closeMenu();
  }

  depopulateSlot(): void {
    const slot = this.menuSlot();
    if (slot) this.onPartChange(slot, null);
    this.closeMenu();
  }

  allowedSeries(slotId: string): string[] | null {
    return this.board()?.slots.find((s) => s.slot_id === slotId)?.allowed_series ?? null;
  }

  allowedPrefixes(slotId: string): string[] | null {
    return this.board()?.slots.find((s) => s.slot_id === slotId)?.allowed_order_prefixes ?? null;
  }

  allowedPartIds(slotId: string): string[] | null {
    return this.board()?.slots.find((s) => s.slot_id === slotId)?.allowed_part_ids ?? null;
  }

  slotKind(slotId: string): string {
    return this.board()?.slots.find((s) => s.slot_id === slotId)?.kind ?? '';
  }

  slotLabel(slotId: string): string {
    return this.board()?.slots.find((s) => s.slot_id === slotId)?.label ?? '';
  }

  seriesKindLabel(slotId: string): string {
    const labels: Record<string, string> = {
      x_cap: 'X capacitors',
      y_cap: 'Y capacitors',
      smt_cap: 'capacitors',
      cmc: 'common mode chokes',
      diff_choke: 'differential chokes',
      resistor: 'resistors',
      fuse: 'fuses',
      vdr: 'varistors',
    };
    return labels[this.slotKind(slotId)] ?? '';
  }

  seriesImage(series: string): string {
    // genuine WE product images supplied for the kit series
    const supplied: Record<string, string> = {
      'WE-CMB': 'WE-CMB.avif',
      'WE-CMBNC': 'WE-CMBNC.avif',
      'WE-LF': 'WE-LF.avif',
      'WE-UCF': 'WE-UCF.avif',
      'WE-PBF': 'WE-PBF.avif',
      'WCAP-CSSA': 'WCAP-CSSA.webp',
      'WCAP-FTX2': 'WCAP-FTX2.avif',
      'WCAP-CSGP': 'WCAP-CSGP.webp',
    };
    return supplied[series] ? `assets/series/${supplied[series]}` : 'assets/series/generic.svg';
  }

  partsOfSeries(series: string): any[] {
    const slot = this.menuSlot()!;
    return this.groupedOptions(
      this.slotKind(slot),
      this.allowedSeries(slot),
      this.allowedPrefixes(slot),
      this.allowedPartIds(slot),
    )
      .filter((g) => g.label === series)
      .flatMap((g) => g.items);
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
    const revision = ++this.simulationRevision;
    if (!this.board()) return;
    const slot = this.selectedSlot();
    const selectedPartId = slot ? this.effectivePartId(slot) : null;
    this.componentResult.set(null);
    const onError = (e: any) => {
      if (revision === this.simulationRevision) {
        this.error.set(e.error?.detail ?? 'simulation failed');
      }
    };
    this.api.simulate(this.request()).subscribe({
      next: (r) => {
        if (revision !== this.simulationRevision) return;
        this.result.set(r);
        this.error.set(null);
      },
      error: onError,
    });
    if (slot && selectedPartId) {
      const request = this.request();
      request.assignment = { [slot]: selectedPartId };
      this.api.simulate(request).subscribe({
        next: (r) => {
          if (revision === this.simulationRevision) this.componentResult.set(r);
        },
        error: onError,
      });
    }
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

  chartPalette = computed(() => {
    const slot = this.selectedSlot();
    const populated = slot && this.effectivePartId(slot);
    const base = populated ? functionColor(this.slotKind(slot)) : null;
    return {
      full: [WE_COLORS.red, WE_COLORS.black] as const,
      component: base ? ([toneColor(base, 0.25), toneColor(base, -0.25)] as const) : null,
    };
  });

  ilChartData = computed(() => {
    const r = this.result();
    if (!r) return null;
    const palette = this.chartPalette();
    const ds = (label: string, data: number[], color: string, borderDash: number[] = []) => ({
      label,
      data,
      borderColor: color,
      backgroundColor: color,
      borderDash,
      pointRadius: 0,
      borderWidth: 2,
      fill: false,
    });
    const datasets = [
      ds(
        'Filter differential [dB]',
        r.dm.points.map((p) => p.insertion_loss_db),
        palette.full[0],
      ),
      ds(
        'Filter common [dB]',
        r.cm.points.map((p) => p.insertion_loss_db),
        palette.full[1],
      ),
    ];
    const overlay = this.componentResult();
    const selected = this.selectedSlot();
    if (overlay && selected && palette.component) {
      datasets.push(
        ds(
          `${selected} differential [dB]`,
          overlay.dm.points.map((p) => p.insertion_loss_db),
          palette.component[0],
          [3, 2],
        ),
        ds(
          `${selected} common [dB]`,
          overlay.cm.points.map((p) => p.insertion_loss_db),
          palette.component[1],
          [3, 2],
        ),
      );
    }
    return { labels: r.dm.points.map((p) => p.frequency_hz), datasets };
  });

  zinChartData = computed(() => {
    const r = this.result();
    if (!r) return null;
    const palette = this.chartPalette();
    const ds = (label: string, data: number[], color: string, borderDash: number[] = []) => ({
      label,
      data,
      borderColor: color,
      backgroundColor: color,
      borderDash,
      pointRadius: 0,
      borderWidth: 2,
      fill: false,
    });
    const datasets = [
      ds(
        'Filter |Zin| differential [Ω]',
        r.dm.points.map((p) => p.zin_mag_ohm),
        palette.full[0],
      ),
      ds(
        'Filter |Zin| common [Ω]',
        r.cm.points.map((p) => p.zin_mag_ohm),
        palette.full[1],
      ),
    ];
    const overlay = this.componentResult();
    const selected = this.selectedSlot();
    if (overlay && selected && palette.component) {
      datasets.push(
        ds(
          `${selected} |Zin| differential [Ω]`,
          overlay.dm.points.map((p) => p.zin_mag_ohm),
          palette.component[0],
          [3, 2],
        ),
        ds(
          `${selected} |Zin| common [Ω]`,
          overlay.cm.points.map((p) => p.zin_mag_ohm),
          palette.component[1],
          [3, 2],
        ),
      );
    }
    return { labels: r.dm.points.map((p) => p.frequency_hz), datasets };
  });

  private chartOpts(yTitle: string, logY: boolean): any {
    return {
      responsive: true,
      maintainAspectRatio: false,
      font: { family: "'Titillium Web', sans-serif" },
      scales: {
        x: {
          type: 'logarithmic',
          title: { display: true, text: 'Frequency [Hz]' },
          afterBuildTicks: (axis: any) => {
            const ticks = FREQUENCY_TICKS.filter(
              (value) => value >= this.conditions.f_start_hz && value <= this.conditions.f_stop,
            );
            axis.ticks = (
              ticks.length ? ticks : [this.conditions.f_start_hz, this.conditions.f_stop]
            ).map((value) => ({ value }));
          },
          ticks: {
            autoSkip: false,
            maxRotation: 0,
            callback: (value: number) => frequencyTickLabel(value),
            font: { size: 10 },
          },
        },
        y: { type: logY ? 'logarithmic' : 'linear', title: { display: true, text: yTitle } },
      },
      plugins: { legend: { position: 'bottom', labels: { boxWidth: 14, font: { size: 10 } } } },
    };
  }

  ilChartOptions = this.chartOpts('Insertion loss [dB]', false);
  zinChartOptions = this.chartOpts('|Zin| [Ω]', true);
}
