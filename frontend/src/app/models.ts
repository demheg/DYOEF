export interface Slot {
  slot_id: string;
  kind: string;
  label: string;
  optional: boolean;
  fixed_part?: string | null;
  allowed_series?: string[] | null;
  allowed_order_prefixes?: string[] | null;
  allowed_part_ids?: string[] | null;
}

export interface ModelTransform {
  rot: number;
  tx: number;
  ty: number;
  mirror?: string;
  placement_rot?: number;
  placement_mirror?: string;
  model_rot?: number | null;
  model_mirror?: string | null;
  body_tx?: number;
  body_ty?: number;
  registration_error_mm?: number;
  eagle_element?: string;
}

export interface BoardLayout {
  slot: string;
  x: number;
  y: number;
  rot?: string;
}

export interface EagleElement {
  kind: string;
  layer: string;
  source: string;
  side?: 'top' | 'bottom';
}

export interface EagleWire extends EagleElement {
  kind: 'wire' | 'wire_bottom';
  x1: number;
  y1: number;
  x2: number;
  y2: number;
  width: number;
  curve: number;
  cap: 'round' | 'flat';
}

export interface EaglePolygon extends EagleElement {
  kind: 'polygon' | 'polygon_bottom';
  vertices: number[][];
  holes?: number[][][];
}

export interface EagleRect extends EagleElement {
  kind: 'rect' | 'rect_bottom';
  x: number;
  y: number;
  x1: number;
  y1: number;
  x2: number;
  y2: number;
  rot: number;
}

export interface EagleCircle extends EagleElement {
  kind: 'circle' | 'circle_bottom';
  x: number;
  y: number;
  radius: number;
  width: number;
}

export interface EagleText extends EagleElement {
  kind: 'text' | 'text_bottom';
  text: string;
  x: number;
  y: number;
  size: number;
  rot: number;
  align: string;
  ratio: number;
  mirrored: boolean;
}

export interface Via extends EagleElement {
  kind: 'via';
  x: number;
  y: number;
  drill: number;
  diameter: number;
  shape: string;
}

export interface SmdPad extends EagleElement {
  kind: 'smd';
  name: string;
  x: number;
  y: number;
  dx: number;
  dy: number;
  rot: number;
  roundness: number;
}

export interface ThtPad extends EagleElement {
  kind: 'tht';
  name: string;
  x: number;
  y: number;
  drill: number;
  diameter: number;
  shape: string;
  rot: number;
}

export type EagleGraphic = EagleWire | EaglePolygon | EagleRect | EagleCircle | EagleText;
export type BoardTrace = EagleGraphic | Via;

export interface BoardHole {
  x: number;
  y: number;
  drill: number;
}

export interface Board {
  order_code: string;
  name: string;
  description: string;
  voltage_rating: string;
  mounting: string;
  size_mm: number[];
  outline?: number[][];
  layout: BoardLayout[];
  slots: Slot[];
  holes?: BoardHole[];
  traces?: BoardTrace[];
  pads?: (SmdPad | ThtPad)[];
  model_transforms?: Record<string, Record<string, ModelTransform>>;
  silkscreen?: EagleGraphic[];
  solder_mask?: EagleGraphic[];
}

export interface ComponentEntry {
  part_id: string;
  kind: string;
  order_code: string | null;
  series: string;
  inductance_h?: number;
  dcr_ohm?: number;
  rated_current_a?: number;
  capacitance_f?: number | null;
  esr_ohm?: number;
  esl_h?: number;
  resistance_ohm?: number;
  rated_voltage_v?: string | null;
  safety_class?: string | null;
  footprint?: string | null;
  dims_mm?: number[] | null;
}

export interface Conditions {
  mode: 'dm' | 'cm';
  z_source_ohm: number;
  z_load_ohm: number;
  f_start_hz: number;
  f_stop: number;
  points: number;
}

export interface SweepPoint {
  frequency_hz: number;
  insertion_loss_db: number;
  zin_mag_ohm: number;
  zin_phase_deg: number;
}

export interface ModeResult {
  mode: string;
  points: SweepPoint[];
}

export interface SimResult {
  dm: ModeResult;
  cm: ModeResult;
}

export interface DesignRequest {
  board: string;
  assignment: Record<string, string | null>;
  conditions: Conditions;
}

export type SpiceSimulator = 'ltspice' | 'qspice' | 'ngspice';

export function formatEng(v: number, unit: string): string {
  const scales: [number, string][] = [
    [1e-3, 'm'],
    [1e-6, 'µ'],
    [1e-9, 'n'],
    [1e-12, 'p'],
  ];
  if (Math.abs(v) >= 1) return `${+v.toPrecision(3)} ${unit}`;
  for (const [s, prefix] of scales) {
    if (Math.abs(v) >= s) return `${+(v / s).toPrecision(3)} ${prefix}${unit}`;
  }
  return `${v} ${unit}`;
}

export function formatValue(p: ComponentEntry | null): string {
  if (!p) return '';
  if (p.inductance_h) return formatEng(p.inductance_h, 'H');
  if (p.capacitance_f) return formatEng(p.capacitance_f, 'F');
  if (p.resistance_ohm) return formatEng(p.resistance_ohm, 'Ω');
  return p.series;
}
