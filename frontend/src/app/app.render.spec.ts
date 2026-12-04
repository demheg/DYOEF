import { TestBed } from '@angular/core/testing';
import { provideHttpClient } from '@angular/common/http';
import { provideHttpClientTesting } from '@angular/common/http/testing';
import { appConfig } from './app.config';
import { App } from './app';

describe('App rendering (full appConfig)', () => {
  it('renders the board picker hint', async () => {
    await TestBed.configureTestingModule({
      imports: [App],
      providers: [appConfig.providers, provideHttpClient(), provideHttpClientTesting()],
    }).compileComponents();
    const fixture = TestBed.createComponent(App);
    fixture.detectChanges();
    const el: HTMLElement = fixture.nativeElement;
    expect(el.querySelector('h1')?.textContent).toContain('Design Your EMC-Filter');
    expect(el.textContent).toContain('Choose one of the four evaluation board designs');
    const logo = el.querySelector<HTMLImageElement>('img.we-logo');
    expect(logo?.alt).toBe('Würth Elektronik');
    expect(logo?.getAttribute('src')).toBe('assets/welogodark.png');
    expect(el.querySelector('.product-name')?.textContent).toBe('ASGARD');
    expect(el.querySelector('.title-divider')).toBeTruthy();
  });

  it('renders the board dropdown with a light overlay', async () => {
    await TestBed.configureTestingModule({
      imports: [App],
      providers: [appConfig.providers, provideHttpClient(), provideHttpClientTesting()],
    }).compileComponents();
    const fixture = TestBed.createComponent(App);
    Object.defineProperty(window, 'matchMedia', {
      configurable: true,
      writable: true,
      value: () => ({
        matches: false,
        media: '',
        addListener: () => undefined,
        removeListener: () => undefined,
        addEventListener: () => undefined,
        removeEventListener: () => undefined,
        dispatchEvent: () => false,
      }),
    });
    fixture.detectChanges();
    const select = fixture.nativeElement.querySelector('p-select') as HTMLElement;
    select.click();
    fixture.detectChanges();
    const overlay = document.querySelector('.p-select-overlay.board-select-panel') as HTMLElement;
    expect(overlay).toBeTruthy();
    expect(getComputedStyle(overlay).backgroundColor).toBe('rgb(255, 255, 255)');
  });

  it('uses dark frame labels, export buttons, and input text', async () => {
    await TestBed.configureTestingModule({
      imports: [App],
      providers: [appConfig.providers, provideHttpClient(), provideHttpClientTesting()],
    }).compileComponents();
    const fixture = TestBed.createComponent(App);
    fixture.componentInstance.board.set({
      order_code: 'test',
      name: 'Test',
      description: '',
      voltage_rating: '',
      mounting: '',
      size_mm: [100, 70],
      layout: [],
      slots: [],
    });
    fixture.detectChanges();
    const heading = fixture.nativeElement.querySelector('.card-head h2') as HTMLElement;
    const button = fixture.nativeElement.querySelector('.exports button') as HTMLElement;
    const input = fixture.nativeElement.querySelector('.cond-input') as HTMLElement;
    expect(getComputedStyle(heading).color).toBe('rgb(29, 37, 45)');
    expect(getComputedStyle(heading).fontWeight).toBe('700');
    expect(getComputedStyle(button).color).toBe('rgb(29, 37, 45)');
    expect(getComputedStyle(input).color).toBe('rgb(29, 37, 45)');
  });
});
