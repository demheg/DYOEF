import {
  FUNCTION_COLORS,
  functionColor,
  functionColorNumber,
  toneColor,
  WE_COLORS,
} from './we-palette';

describe('WE corporate palette', () => {
  it('contains the approved RGB values converted to hex', () => {
    expect(WE_COLORS).toEqual({
      red: '#e3000b',
      black: '#1d252d',
      grey: '#333f48',
      middleGrey: '#7c878e',
      lightGrey: '#c1c6c8',
      lightGreen: '#bbb323',
      darkGreen: '#286140',
      lightYellow: '#f0b323',
      darkYellow: '#db8a06',
      lightBlue: '#48a9c5',
      darkBlue: '#005670',
    });
  });

  it('uses one functional palette for schematic and 3D components', () => {
    expect(FUNCTION_COLORS['x_cap']).toBe(WE_COLORS.darkGreen);
    expect(FUNCTION_COLORS['y_cap']).toBe(WE_COLORS.darkGreen);
    expect(FUNCTION_COLORS['smt_cap']).toBe(WE_COLORS.darkGreen);
    expect(FUNCTION_COLORS['cmc']).toBe(WE_COLORS.darkBlue);
    expect(FUNCTION_COLORS['diff_choke']).toBe(WE_COLORS.lightYellow);
    expect(FUNCTION_COLORS['vdr']).toBe(WE_COLORS.lightYellow);
    expect(FUNCTION_COLORS['resistor']).toBe(WE_COLORS.darkGreen);
    expect(functionColorNumber('cmc')).toBe(0x005670);
    expect(functionColor('unknown')).toBe(WE_COLORS.darkBlue);
  });

  it('creates lighter differential and darker common-mode overlay tones', () => {
    expect(toneColor(WE_COLORS.darkBlue, 0.25)).toBe('#408094');
    expect(toneColor(WE_COLORS.darkBlue, -0.25)).toBe('#004154');
    expect(toneColor(WE_COLORS.red, 0)).toBe(WE_COLORS.red);
  });
});
