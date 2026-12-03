import { ComponentEntry } from './models';

const KIND_COLORS: Record<string, number> = {
  cmc: 0xb87333,
  diff_choke: 0xb87333,
  x_cap: 0xc8102e,
  y_cap: 0xb9a68a,
  smt_cap: 0xb9a68a,
  resistor: 0x2f5597,
  fuse: 0x4c9a45,
  vdr: 0xf2c500,
};

const SERIES_COLORS: Record<string, number> = {
  'WE-CMB': 0xb87333,
  'WE-CMBNC': 0xb87333,
  'WE-LF': 0xd4a017,
  'WE-FI': 0xb87333,
  'WE-UCF': 0x1f1f1f,
  'WE-PBF': 0x303030,
  'WE-VD': 0xf2c500,
};

export function componentColor(part: ComponentEntry): number {
  return SERIES_COLORS[part.series] ?? KIND_COLORS[part.kind] ?? 0x888888;
}
