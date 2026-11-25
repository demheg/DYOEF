export interface Slot {
  slot_id: string;
  kind: string;
  label: string;
  optional: boolean;
}

export interface Board {
  order_code: string;
  name: string;
  description: string;
  voltage_rating: string;
  mounting: string;
  slots: Slot[];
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

export interface SimResult {
  mode: string;
  points: SweepPoint[];
}

export interface DesignRequest {
  board: string;
  assignment: Record<string, string | null>;
  conditions: Conditions;
}

export type SpiceSimulator = 'ltspice' | 'qspice' | 'ngspice';
