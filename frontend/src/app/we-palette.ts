export const WE_COLORS = {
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
} as const;

export const FUNCTION_COLORS: Record<string, string> = {
  x_cap: WE_COLORS.darkGreen,
  y_cap: WE_COLORS.darkGreen,
  smt_cap: WE_COLORS.darkGreen,
  cmc: WE_COLORS.darkBlue,
  diff_choke: WE_COLORS.lightYellow,
  vdr: WE_COLORS.lightYellow,
  resistor: WE_COLORS.darkGreen,
  fuse: WE_COLORS.darkGreen,
};

export function functionColor(kind: string): string {
  return FUNCTION_COLORS[kind] ?? WE_COLORS.darkBlue;
}

export function functionColorNumber(kind: string): number {
  return Number.parseInt(functionColor(kind).slice(1), 16);
}

export function toneColor(hex: string, amount: number): string {
  const ratio = Math.min(Math.abs(amount), 1);
  const target = amount >= 0 ? 255 : 0;
  const channels = [1, 3, 5].map((offset) => {
    const value = Number.parseInt(hex.slice(offset, offset + 2), 16);
    return Math.round(value + (target - value) * ratio)
      .toString(16)
      .padStart(2, '0');
  });
  return `#${channels.join('')}`;
}
