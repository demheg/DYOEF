import { componentColor } from './component-colors';
import { ComponentEntry } from './models';

function part(kind: string, series: string): ComponentEntry {
  return { part_id: 'test', kind, series, order_code: null };
}

describe('photo-matched component colors', () => {
  it('uses copper for CMC and differential-choke windings', () => {
    expect(componentColor(part('cmc', 'WE-CMB')).toString(16)).toBe('b87333');
    expect(componentColor(part('diff_choke', 'WE-FI')).toString(16)).toBe('b87333');
  });

  it('uses black bodies for WE-UCF and WE-PBF', () => {
    expect(componentColor(part('cmc', 'WE-UCF')).toString(16)).toBe('1f1f1f');
    expect(componentColor(part('diff_choke', 'WE-PBF')).toString(16)).toBe('303030');
  });

  it('matches the other component families', () => {
    expect(componentColor(part('x_cap', 'WCAP-FTX2')).toString(16)).toBe('c8102e');
    expect(componentColor(part('y_cap', 'WCAP-CSSA')).toString(16)).toBe('b9a68a');
    expect(componentColor(part('smt_cap', 'WCAP-CSGP')).toString(16)).toBe('b9a68a');
    expect(componentColor(part('resistor', 'generic')).toString(16)).toBe('2f5597');
    expect(componentColor(part('fuse', 'generic')).toString(16)).toBe('4c9a45');
    expect(componentColor(part('vdr', 'WE-VD')).toString(16)).toBe('f2c500');
  });
});
