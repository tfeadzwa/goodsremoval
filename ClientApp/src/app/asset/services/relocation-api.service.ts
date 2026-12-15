import { HttpClient, HttpErrorResponse, HttpParams } from '@angular/common/http';
import { Injectable } from '@angular/core';

export interface Staff {
  id: number;
  name: string;
  first_name: string;
  last_name: string;
  email: string;
  ec: string;
  role: 'collector' | 'hod' | 'assets' | 'security';
  role_name: string;
  campus: number;
  campus_name: string;
  phone: string;
}

export interface Campus { id: number; name: string; }

export interface MovementEvent {
  action: string;
  label: string;
  name: string;
  ec: string;
  role: string;
  campus: string;
  note: string;
  time: string;
}

export interface Movement {
  id: number;
  reference: string;
  name: string;
  asset_type: string;
  brand: string;
  serial: string;
  quantity: number | null;
  description: string;
  specs: string[];
  source: string;
  destination: string;
  status: string;
  status_label: string;
  requester: string;
  requester_ec: string;
  requested_at: string;
  completed_at: string | null;
  current_location: string;
  tracker_id: string;
  location: { latitude: string; longitude: string; recorded_at: string } | null;
  events: MovementEvent[];
  action: string | null;
  action_label: string | null;
  can_decline: boolean;
}

interface Session {
  employee?: Staff | null;
  verification_required?: boolean;
}

@Injectable({ providedIn: 'root' })
export class RelocationApi {
  constructor(private http: HttpClient) {}

  session() { return this.http.get<Session>('/api/auth/employee/'); }
  signIn(data: { email: string; password: string }) {
    return this.http.post<Session>('/api/auth/rest/login/', data);
  }
  verify(code: string) { return this.http.post<Session>('/api/auth/verify/', { code }); }
  signOut() { return this.http.post<Session>('/api/auth/logout/', {}); }
  resetRequest(email: string) {
    return this.http.post<{ detail: string }>('/api/auth/password-reset/', { email });
  }
  resetPassword(data: { uid: string; token: string; password: string }) {
    return this.http.post<{ detail: string }>('/api/auth/password-reset/confirm/', data);
  }
  profile(data: { first_name: string; last_name: string; phone: string }) {
    return this.http.patch<Session>('/api/auth/employee/', data);
  }
  campuses() { return this.http.get<Campus[]>('/api/assets/organization'); }
  movements() { return this.http.get<Movement[]>('/api/assets/removal'); }
  create(data: object) { return this.http.post<Movement>('/api/assets/removal', data); }
  confirm(id: number, data: object) {
    return this.http.post<Movement>(`/api/assets/removal/${id}/action`, data);
  }
  report(criteria: { search: string; start: string; end: string }) {
    let params = new HttpParams();
    for (const [field, value] of Object.entries(criteria)) {
      if (value) params = params.set(field, value);
    }
    return this.http.get('/api/assets/report', { params, responseType: 'blob' });
  }
}

export function requestError(error: HttpErrorResponse, fallback: string): string {
  const messages = error.error?.fields;
  if (messages) return (Object.values(messages).flat() as string[]).join(' ');
  return error.error?.detail || fallback;
}
