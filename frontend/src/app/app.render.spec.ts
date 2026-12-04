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
    expect(logo?.getAttribute('src')).toBe('assets/Wuerth_Elektronik.png');
    expect(el.querySelector('.product-name')?.textContent).toBe('ASGARDEXPERT');
    expect(el.querySelector('.title-divider')).toBeTruthy();
  });
});
