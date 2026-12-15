import { Component, ElementRef, OnDestroy, OnInit, ViewChild } from '@angular/core';
import { FormBuilder, Validators } from '@angular/forms';
import { ActivatedRoute, NavigationEnd, Router } from '@angular/router';
import { filter, finalize, forkJoin, Subscription, timer } from 'rxjs';
import { Campus, Movement, RelocationApi, Staff, requestError } from './services/relocation-api.service';

type Page = 'status' | 'removals' | 'approvals' | 'security-check' | 'tracking' | 'reports';
type Panel = 'new' | 'details' | 'confirm' | 'profile';

interface WorkspacePage {
  label: string;
  title: string;
  description: string;
  icon: string;
  roles?: Staff['role'][];
}

const PAGES: Record<Page, WorkspacePage> = {
  status: { label: 'Overview', title: 'Relocation overview', description: 'Monitor ICT asset movements across GZU campuses.', icon: 'pi-th-large' },
  removals: { label: 'Requests', title: 'Relocation requests', description: 'Submit and review campus asset transfers.', icon: 'pi-inbox', roles: ['collector'] },
  approvals: { label: 'Approvals', title: 'Approvals', description: 'Review requests awaiting your authorisation.', icon: 'pi-check-square', roles: ['hod', 'assets'] },
  'security-check': { label: 'Security checks', title: 'Security checks', description: 'Match the equipment at your campus gate to the digital record.', icon: 'pi-shield', roles: ['security'] },
  tracking: { label: 'Tracking', title: 'Track relocations', description: 'See the latest verified checkpoint and GPS position when one is available.', icon: 'pi-map-marker' },
  reports: { label: 'Reports', title: 'Relocation reports', description: 'Filter completed transfers and export their audit records.', icon: 'pi-chart-bar', roles: ['collector', 'assets'] },
};

@Component({
  templateUrl: './asset.component.html',
})
export class AssetComponent implements OnInit, OnDestroy {
  @ViewChild('panelElement') dialog!: ElementRef<HTMLDialogElement>;
  readonly pages = Object.entries(PAGES) as [Page, WorkspacePage][];
  readonly stages = [
    { icon: 'pi-file', title: 'Request', text: 'ICT staff' },
    { icon: 'pi-check-circle', title: 'Approval', text: 'Head of Department and Asset Management' },
    { icon: 'pi-sign-out', title: 'Departure', text: 'Source campus security' },
    { icon: 'pi-map-marker', title: 'Arrival', text: 'Destination campus security' },
  ];
  readonly pageSize = 8;
  staff: Staff | null = null;
  page: Page = 'status';
  campuses: Campus[] = [];
  movements: Movement[] = [];
  search = '';
  status = '';
  start = '';
  end = '';
  pageIndex = 0;
  loading = true;
  refreshing = false;
  saving = false;
  exporting = false;
  signingOut = false;
  error = '';
  panelError = '';
  notice = '';
  panel: Panel = 'details';
  selected: Movement | null = null;
  action = '';
  private subscriptions = new Subscription();

  readonly newForm = this.fb.nonNullable.group({
    name: ['', [Validators.required, Validators.maxLength(60)]],
    asset_type: ['', [Validators.required, Validators.maxLength(60)]],
    brand: ['', Validators.maxLength(30)],
    serial: ['', [Validators.required, Validators.maxLength(100)]],
    quantity: [1, [Validators.required, Validators.min(1), Validators.max(100000), Validators.pattern('[0-9]+')]],
    destination: [0, Validators.min(1)],
    description: ['', [Validators.required, Validators.maxLength(500)]],
    tracker_id: ['', [Validators.maxLength(64), Validators.pattern('[A-Za-z0-9_:-]*')]],
  });
  readonly confirmForm = this.fb.nonNullable.group({
    ec: ['', [Validators.required, Validators.maxLength(30)]],
    password: ['', Validators.required],
    note: ['', Validators.maxLength(500)],
    inspected: [false],
  });
  readonly profileForm = this.fb.nonNullable.group({
    first_name: ['', [Validators.required, Validators.maxLength(150)]],
    last_name: ['', [Validators.required, Validators.maxLength(150)]],
    phone: ['', Validators.maxLength(100)],
  });

  constructor(
    private api: RelocationApi,
    private fb: FormBuilder,
    private router: Router,
    private route: ActivatedRoute,
  ) {}

  ngOnInit(): void {
    this.setPage();
    this.subscriptions.add(this.router.events.pipe(filter(event => event instanceof NavigationEnd))
      .subscribe(() => this.setPage()));
    this.initialize();
    this.subscriptions.add(timer(30000, 30000).subscribe(() => {
      if (this.staff && !document.hidden && !this.refreshing && !this.saving) this.refresh(true);
    }));
  }

  ngOnDestroy(): void { this.subscriptions.unsubscribe(); }

  initialize(): void {
    this.error = '';
    this.loading = true;
    this.subscriptions.add(this.api.session().subscribe({
      next: session => {
        if (!session.employee) {
          this.goToLogin();
          return;
        }
        this.staff = session.employee;
        this.setPage();
        this.subscriptions.add(forkJoin({ campuses: this.api.campuses(), movements: this.api.movements() })
          .pipe(finalize(() => this.loading = false))
          .subscribe({
            next: data => {
              this.campuses = data.campuses;
              this.movements = data.movements;
            },
            error: error => error.status === 401 ? this.goToLogin() :
              this.error = requestError(error, 'Could not load relocation data. Try refreshing.'),
          }));
      },
      error: error => {
        this.loading = false;
        this.error = requestError(error, 'Could not connect to the Goods Removal System.');
      },
    }));
  }

  refresh(silent = false): void {
    if (this.refreshing) return;
    this.refreshing = true;
    this.subscriptions.add(this.api.movements().pipe(finalize(() => this.refreshing = false)).subscribe({
      next: data => {
        this.movements = data;
        this.error = '';
        this.limitPage();
        if (this.selected && this.panel === 'details') {
          this.selected = data.find(row => row.id === this.selected?.id) || null;
        }
      },
      error: error => error.status === 401 ? this.goToLogin() :
        this.error = silent ? 'Live updates are temporarily unavailable. Showing the last loaded records.' :
          requestError(error, 'Could not refresh relocation data.'),
    }));
  }

  private goToLogin(): void {
    this.router.navigate(['/login'], { queryParams: { returnUrl: this.router.url }, replaceUrl: true });
  }

  private setPage(): void {
    const next = (this.route.firstChild?.snapshot.data['page'] || 'status') as Page;
    if (this.staff && !this.canAccess(PAGES[next])) {
      this.router.navigateByUrl('/status', { replaceUrl: true });
      return;
    }
    if (this.page !== next) {
      this.page = next;
      this.search = '';
      this.status = '';
      this.start = '';
      this.end = '';
      this.pageIndex = 0;
      this.notice = '';
    }
  }

  canAccess(page: WorkspacePage): boolean {
    return !page.roles || page.roles.includes(this.staff?.role);
  }

  get currentPage(): WorkspacePage { return PAGES[this.page]; }
  get queueSize(): number { return this.movements.filter(row => !!row.action).length; }
  get pending(): number {
    return this.movements.filter(row => ['collected', 'approved_hod_first', 'approved_assets', 'approved_hod'].includes(row.status)).length;
  }
  get inTransit(): number { return this.movements.filter(row => row.status === 'security_source').length; }
  get completed(): number { return this.movements.filter(row => row.status === 'delivered').length; }
  get initials(): string {
    return this.staff?.name.trim().split(/\s+/).slice(0, 2).map(name => name[0]).join('').toUpperCase() || 'GZ';
  }
  get destinationOptions(): Campus[] { return this.campuses.filter(campus => campus.id !== this.staff?.campus); }
  get filtersInvalid(): boolean { return !!(this.start && this.end && this.start > this.end); }

  get filtered(): Movement[] {
    const query = this.search.trim().toLowerCase();
    const reference = /^(?:gr-)?0*(\d+)$/.exec(query);
    const checkpoint = this.status;
    return this.movements.filter(row => {
      if ((this.page === 'approvals' || this.page === 'security-check') && !row.action) return false;
      if (this.page === 'tracking' && !['security_source', 'delivered'].includes(row.status)) return false;
      if (this.page === 'reports') {
        if (row.status !== 'delivered') return false;
        const date = row.completed_at ? this.harareDate(row.completed_at) : '';
        if ((this.start || this.end) && !date) return false;
        if ((this.start && date < this.start) || (this.end && date > this.end)) return false;
      }
      if (checkpoint && row.status !== checkpoint) return false;
      return !query || Number(reference?.[1]) === row.id ||
        [row.name, row.serial, row.source, row.destination, row.requester].some(value => value.toLowerCase().includes(query));
    });
  }

  get visible(): Movement[] {
    return this.filtered.slice(this.pageIndex * this.pageSize, (this.pageIndex + 1) * this.pageSize);
  }

  statusClass(status: string): string {
    return ({
      delivered: 'complete', security_source: 'transit', approved_hod: 'departure', declined: 'declined',
    })[status] || 'pending';
  }

  private harareDate(value: string): string {
    const date = new Date(new Date(value).getTime() + 2 * 60 * 60 * 1000);
    return date.toISOString().slice(0, 10);
  }

  private limitPage(): void {
    this.pageIndex = Math.min(this.pageIndex, Math.max(0, Math.ceil(this.filtered.length / this.pageSize) - 1));
  }

  show(panel: Panel, row?: Movement, action?: string): void {
    this.panel = panel;
    this.panelError = '';
    this.notice = '';
    if (row) this.selected = row;
    if (panel === 'new') this.newForm.reset();
    if (panel === 'confirm') {
      this.action = action || row?.action || '';
      this.confirmForm.reset({ ec: this.staff?.ec || '' });
    }
    if (panel === 'profile' && this.staff) this.profileForm.reset(this.staff);
    if (!this.dialog.nativeElement.open) this.dialog.nativeElement.showModal();
  }

  closePanel(): void { this.dialog.nativeElement.close(); }
  clearPanel(): void {
    this.selected = null;
    this.panelError = '';
    this.confirmForm.reset();
  }

  saveNew(): void {
    this.newForm.markAllAsTouched();
    if (this.saving || this.newForm.invalid) return;
    this.saving = true;
    this.panelError = '';
    this.api.create(this.newForm.getRawValue()).pipe(finalize(() => this.saving = false)).subscribe({
      next: row => {
        this.updateRow(row);
        this.closePanel();
        this.notice = `${row.reference} was submitted for Head of Department approval.`;
      },
      error: error => this.panelError = requestError(error, 'Could not submit the relocation.'),
    });
  }

  saveAction(): void {
    this.confirmForm.markAllAsTouched();
    const data = this.confirmForm.getRawValue();
    const checkpoint = this.action === 'departure' || this.action === 'arrival';
    if (!this.selected || this.saving || this.confirmForm.invalid) return;
    if (checkpoint && !data.inspected) {
      this.panelError = 'Confirm that you matched the equipment to this request.';
      return;
    }
    if (this.action === 'declined' && !data.note.trim()) {
      this.panelError = 'Enter a reason for declining this request.';
      return;
    }
    this.saving = true;
    this.panelError = '';
    this.api.confirm(this.selected.id, { ...data, action: this.action })
      .pipe(finalize(() => this.saving = false)).subscribe({
        next: row => {
          this.updateRow(row);
          this.closePanel();
          this.notice = `${row.reference} updated. ${row.status_label}.`;
        },
        error: error => {
          this.confirmForm.controls.password.reset();
          this.panelError = requestError(error, 'Could not confirm the action.');
          if (error.status === 409 || error.status === 404) this.refresh();
        },
      });
  }

  saveProfile(): void {
    this.profileForm.markAllAsTouched();
    if (this.saving || this.profileForm.invalid) return;
    this.saving = true;
    this.panelError = '';
    this.api.profile(this.profileForm.getRawValue()).pipe(finalize(() => this.saving = false)).subscribe({
      next: session => {
        this.staff = session.employee;
        this.closePanel();
        this.notice = 'Your profile was updated.';
      },
      error: error => this.panelError = requestError(error, 'Could not update your profile.'),
    });
  }

  signOut(): void {
    if (this.signingOut) return;
    this.signingOut = true;
    this.api.signOut().pipe(finalize(() => this.signingOut = false)).subscribe({
      next: () => this.router.navigateByUrl('/login', { replaceUrl: true }),
      error: error => this.error = requestError(error, 'Could not sign out. Please try again.'),
    });
  }

  exportReport(): void {
    if (this.exporting || this.filtersInvalid) return;
    this.exporting = true;
    this.api.report({ search: this.search.trim(), start: this.start, end: this.end })
      .pipe(finalize(() => this.exporting = false)).subscribe({
        next: blob => {
          const url = URL.createObjectURL(blob);
          const link = document.createElement('a');
          link.href = url;
          link.download = 'gzu-completed-relocations.csv';
          link.click();
          setTimeout(() => URL.revokeObjectURL(url), 5000);
          this.notice = 'The completed relocation report was downloaded.';
        },
        error: () => this.error = 'Could not download the report. Check your filters and try again.',
      });
  }

  mapLink(row: Movement): string {
    const { latitude, longitude } = row.location;
    return `https://www.openstreetmap.org/?mlat=${encodeURIComponent(latitude)}&mlon=${encodeURIComponent(longitude)}#map=15/${latitude}/${longitude}`;
  }

  trackRow(_: number, row: Movement): number { return row.id; }

  private updateRow(row: Movement): void {
    if (this.movements.some(item => item.id === row.id)) {
      this.movements = this.movements.map(item => item.id === row.id ? row : item);
    } else {
      this.movements = [row, ...this.movements];
    }
    this.limitPage();
  }
}
