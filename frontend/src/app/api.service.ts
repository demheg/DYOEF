import { Injectable, inject } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';
import {
  Board,
  ComponentEntry,
  DesignRequest,
  SimResult,
  SpiceSimulator,
} from './models';

@Injectable({ providedIn: 'root' })
export class ApiService {
  private http = inject(HttpClient);

  boards(): Observable<Board[]> {
    return this.http.get<Board[]>('/api/boards');
  }

  schematic(orderCode: string): Observable<string> {
    return this.http.get(`/api/boards/${orderCode}/schematic.svg`, {
      responseType: 'text',
    });
  }

  components(kind?: string): Observable<ComponentEntry[]> {
    const params = kind ? { params: { kind } } : {};
    return this.http.get<ComponentEntry[]>('/api/components', params);
  }

  simulate(req: DesignRequest): Observable<SimResult> {
    return this.http.post<SimResult>('/api/simulate', req);
  }

  exportSpice(req: DesignRequest, simulator: SpiceSimulator): Observable<Blob> {
    return this.http.post(`/api/export/spice/${simulator}`, req, {
      responseType: 'blob',
    });
  }

  exportKicad(req: DesignRequest): Observable<Blob> {
    return this.http.post('/api/export/kicad', req, { responseType: 'blob' });
  }

  exportSummary(req: DesignRequest): Observable<Blob> {
    return this.http.post('/api/export/summary', req, { responseType: 'blob' });
  }
}

export function downloadBlob(blob: Blob, filename: string): void {
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = filename;
  a.click();
  URL.revokeObjectURL(url);
}
