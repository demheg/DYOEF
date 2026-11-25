import { TestBed } from '@angular/core/testing';
import { provideHttpClient } from '@angular/common/http';
import { provideHttpClientTesting } from '@angular/common/http/testing';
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

  it('accepts only matching part kinds per slot', () => {
    const fixture = TestBed.createComponent(App);
    const app = fixture.componentInstance;
    const cap: any = { part_id: 'c1', kind: 'capacitor', series: 'WCAP-FTX2' };
    const cmc: any = { part_id: 'l1', kind: 'cmc', series: 'WE-CMB' };
    expect(app.slotAccepts('x_cap', cap)).toBe(true);
    expect(app.slotAccepts('x_cap', cmc)).toBe(false);
    expect(app.slotAccepts('cmc', cmc)).toBe(true);
    expect(app.slotAccepts('cmc', cap)).toBe(false);
  });
});
