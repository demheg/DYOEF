import { TestBed } from '@angular/core/testing';
import { provideHttpClient } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { App } from './app';

describe('App', () => {
  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [App],
      providers: [provideHttpClient(), provideHttpClientTesting()],
    }).compileComponents();
  });

  it('should create the app', () => {
    const fixture = TestBed.createComponent(App);
    const app = fixture.componentInstance;
    expect(app).toBeTruthy();
  });

  it('filters slot candidates by kind and safety class', () => {
    const fixture = TestBed.createComponent(App);
    const app = fixture.componentInstance;
    const xCap: any = { part_id: 'c1', kind: 'capacitor', series: 'WCAP-FTX2', safety_class: 'X2' };
    const yCap: any = {
      part_id: 'c2',
      kind: 'capacitor',
      series: 'WCAP-CSSA',
      safety_class: 'X1/Y2',
    };
    const cmc: any = { part_id: 'l1', kind: 'cmc', series: 'WE-CMB' };
    expect(app.slotAccepts('x_cap', xCap)).toBe(true);
    expect(app.slotAccepts('x_cap', yCap)).toBe(false);
    expect(app.slotAccepts('y_cap', yCap)).toBe(true);
    expect(app.slotAccepts('y_cap', xCap)).toBe(false);
    expect(app.slotAccepts('smt_cap', yCap)).toBe(true);
    expect(app.slotAccepts('cmc', cmc)).toBe(true);
    expect(app.slotAccepts('cmc', xCap)).toBe(false);
  });

  it('groups dropdown options by product series', () => {
    const fixture = TestBed.createComponent(App);
    const app = fixture.componentInstance;
    app.components.set([
      { part_id: 'a', kind: 'cmc', series: 'WE-CMB', order_code: '1' } as any,
      { part_id: 'b', kind: 'cmc', series: 'WE-CMB', order_code: '2' } as any,
      { part_id: 'c', kind: 'cmc', series: 'WE-LF', order_code: '3' } as any,
    ]);
    const groups = app.groupedOptions('cmc');
    expect(groups.length).toBe(2);
    expect(groups[0].label).toBe('WE-CMB');
    expect(groups[0].items.length).toBe(2);
    expect(groups[1].label).toBe('WE-LF');
  });

  it('filters parts by exact mechanical compatibility', () => {
    const fixture = TestBed.createComponent(App);
    const app = fixture.componentInstance;
    app.components.set([
      { part_id: 'fits', kind: 'cmc', series: 'WE-CMB' } as any,
      { part_id: 'wrong-pitch', kind: 'cmc', series: 'WE-CMB' } as any,
    ]);
    const parts = app.compatibleParts('cmc', null, null, ['fits']);
    expect(parts.map((part) => part.part_id)).toEqual(['fits']);
  });

  it('shows the selected series and part number beside the schematic symbol', () => {
    const fixture = TestBed.createComponent(App);
    const app = fixture.componentInstance;
    app.components.set([
      {
        part_id: 'c1',
        kind: 'capacitor',
        series: 'WCAP-CSGP',
        order_code: '885012210001',
      } as any,
    ]);
    app.board.set({
      order_code: '7449983',
      name: '',
      description: '',
      voltage_rating: '',
      mounting: '',
      size_mm: [44, 30],
      layout: [],
      slots: [{ slot_id: 'CX1', kind: 'smt_cap', label: 'X capacitor', optional: true }],
    });
    app.assignment.set({ CX1: 'c1' });
    const host = document.createElement('div');
    host.innerHTML =
      '<svg><text data-slot-series="CX1"></text><text data-slot-value="CX1"></text></svg>';
    app.schematicHost = { nativeElement: host } as any;
    (app as any).updateSchematicValues();
    expect(host.querySelector('[data-slot-series]')!.textContent).toBe('WCAP-CSGP');
    expect(host.querySelector('[data-slot-value]')!.textContent).toBe('885012210001');
    app.assignment.set({ CX1: null });
    (app as any).updateSchematicValues();
    expect(host.querySelector('[data-slot-series]')!.textContent).toBe('');
    expect(host.querySelector('[data-slot-value]')!.textContent).toBe('');
  });

  it('uses the selected component functional color in the schematic', () => {
    const fixture = TestBed.createComponent(App);
    const app = fixture.componentInstance;
    app.board.set({
      order_code: '7449982',
      name: '',
      description: '',
      voltage_rating: '',
      mounting: '',
      size_mm: [98, 67],
      layout: [],
      slots: [{ slot_id: 'CMC', kind: 'cmc', label: 'Common mode choke', optional: false }],
    });
    app.selectedSlot.set('CMC');
    const host = document.createElement('div');
    host.innerHTML = '<svg><g data-slot="CMC"></g></svg>';
    app.schematicHost = { nativeElement: host } as any;
    (app as any).highlightSchematicSlot();
    expect(host.style.getPropertyValue('--selected-part-color')).toBe('#005670');
  });

  it('uses left click for single-component analysis and right click for editing', () => {
    const fixture = TestBed.createComponent(App);
    const app = fixture.componentInstance;
    const http = TestBed.inject(HttpTestingController);
    app.board.set({
      order_code: '7449982',
      name: '',
      description: '',
      voltage_rating: '',
      mounting: '',
      size_mm: [98, 67],
      layout: [],
      slots: [{ slot_id: 'CMC', kind: 'cmc', label: 'Common mode choke', optional: false }],
    });
    app.components.set([
      { part_id: 'cmc1', kind: 'cmc', series: 'WE-CMB', order_code: '744824' } as any,
    ]);
    app.assignment.set({ CMC: 'cmc1' });
    const host = document.createElement('div');
    host.innerHTML = '<svg><g data-slot="CMC"></g></svg>';
    app.schematicHost = { nativeElement: host } as any;
    (app as any).bindSchematic();
    const symbol = host.querySelector('[data-slot="CMC"]')!;
    symbol.dispatchEvent(new MouseEvent('click'));
    expect(app.selectedSlot()).toBe('CMC');
    expect(app.menuSlot()).toBeNull();
    let request = http.expectOne('/api/simulate');
    expect(request.request.body.assignment).toEqual({ CMC: 'cmc1' });
    const result = {
      dm: {
        mode: 'dm',
        points: [{ frequency_hz: 100, insertion_loss_db: 10, zin_mag_ohm: 50, zin_phase_deg: 0 }],
      },
      cm: {
        mode: 'cm',
        points: [{ frequency_hz: 100, insertion_loss_db: 20, zin_mag_ohm: 60, zin_phase_deg: 10 }],
      },
    };
    request.flush(result);
    expect(app.ilChartData()!.datasets.map((dataset: any) => dataset.borderColor)).toEqual([
      '#005670',
      '#005670',
    ]);
    expect(app.zinChartData()!.datasets.map((dataset: any) => dataset.borderColor)).toEqual([
      '#005670',
      '#005670',
    ]);

    const context = new MouseEvent('contextmenu', { cancelable: true });
    symbol.dispatchEvent(context);
    expect(context.defaultPrevented).toBe(true);
    expect(app.menuSlot()).toBe('CMC');
    request = http.expectOne('/api/simulate');
    request.flush(result);
    app.resetDesign();
    expect(app.assignment()).toEqual({});
    expect(app.result()).toBeNull();
    expect(app.selectedSlot()).toBeNull();
    expect(app.menuSlot()).toBeNull();
    http.verify();
  });

  it('clears component charts when the selected slot is unpopulated', () => {
    const fixture = TestBed.createComponent(App);
    const app = fixture.componentInstance;
    const http = TestBed.inject(HttpTestingController);
    app.board.set({
      order_code: '7449982',
      name: '',
      description: '',
      voltage_rating: '',
      mounting: '',
      size_mm: [98, 67],
      layout: [],
      slots: [{ slot_id: 'CMC', kind: 'cmc', label: 'Common mode choke', optional: false }],
    });
    app.result.set({
      dm: { mode: 'dm', points: [] },
      cm: { mode: 'cm', points: [] },
    });
    app.selectSlot('CMC');
    expect(app.result()).toBeNull();
    http.expectNone('/api/simulate');
  });
});

describe('App fixed slots', () => {
  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [App],
      providers: [provideHttpClient(), provideHttpClientTesting()],
    }).compileComponents();
  });

  it('does not open the selection menu for fixed slots', () => {
    const fixture = TestBed.createComponent(App);
    const app = fixture.componentInstance;
    app.board.set({
      order_code: '7449984',
      name: 'x',
      description: '',
      voltage_rating: '',
      mounting: '',
      size_mm: [100, 70],
      layout: [],
      slots: [
        { slot_id: 'F', kind: 'fuse', label: 'Fuse', optional: false, fixed_part: 'fuse-3.15a' },
      ],
    });
    app.openMenu('F');
    expect(app.menuSlot()).toBeNull();
    expect(app.effectivePartId('F')).toBe('fuse-3.15a');
  });
});
