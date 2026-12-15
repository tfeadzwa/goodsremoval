import { Component, OnInit } from '@angular/core';
import { FormBuilder, Validators } from '@angular/forms';
import { ActivatedRoute, Router } from '@angular/router';
import { finalize } from 'rxjs';
import { RelocationApi, requestError } from '../../../asset/services/relocation-api.service';

type LoginMode = 'signin' | 'verify' | 'request' | 'reset';

@Component({
  selector: 'app-login',
  templateUrl: './login.component.html',
  styleUrls: ['./login.component.scss'],
})
export class LoginComponent implements OnInit {
  mode: LoginMode = 'signin';
  busy = false;
  ready = false;
  visiblePassword = false;
  error = '';
  notice = '';
  form = this.fb.nonNullable.group({
    email: ['', [Validators.required, Validators.email]],
    password: ['', Validators.required],
    code: ['', [Validators.required, Validators.pattern('[0-9]{6}')]],
  });
  readonly headings: Record<LoginMode, string> = {
    signin: 'Sign in',
    verify: 'Check your email',
    request: 'Reset your password',
    reset: 'Create a new password',
  };

  constructor(
    private fb: FormBuilder,
    private route: ActivatedRoute,
    private router: Router,
    private api: RelocationApi,
  ) {}

  ngOnInit(): void {
    if (this.route.snapshot.data['reset']) this.mode = 'reset';
    this.initialize();
    this.notice = history.state?.notice || '';
  }

  initialize(): void {
    this.error = '';
    this.api.session().subscribe({
      next: session => {
        this.ready = true;
        if (session.employee && this.mode === 'signin') this.enter();
      },
      error: () => { this.error = 'The service is unavailable. Check your connection and try again.'; },
    });
  }

  setMode(mode: LoginMode): void {
    this.mode = mode;
    this.error = '';
    this.notice = '';
    this.visiblePassword = false;
    this.form.controls.password.reset();
    this.form.controls.code.reset();
  }

  submit(): void {
    if (this.busy || !this.ready) return;
    const controls = this.form.controls;
    const required = {
      signin: [controls.email, controls.password],
      verify: [controls.code],
      request: [controls.email],
      reset: [controls.password],
    }[this.mode];
    required.forEach(control => control.markAsTouched());
    if (required.some(control => control.invalid)) {
      this.error = this.mode === 'verify' ? 'Enter the six-digit verification code.' : 'Complete the required fields.';
      return;
    }

    const { email, password, code } = this.form.getRawValue();
    this.error = '';
    this.notice = '';
    this.busy = true;
    if (this.mode === 'signin') {
      this.api.signIn({ email, password }).pipe(finalize(() => this.busy = false)).subscribe({
        next: response => response.verification_required ? this.setMode('verify') : this.enter(),
        error: error => this.error = requestError(error, 'Unable to sign in. Please try again.'),
      });
    } else if (this.mode === 'verify') {
      this.api.verify(code).pipe(finalize(() => this.busy = false)).subscribe({
        next: () => this.enter(),
        error: error => this.error = requestError(error, 'Unable to verify this code.'),
      });
    } else if (this.mode === 'request') {
      this.api.resetRequest(email).pipe(finalize(() => this.busy = false)).subscribe({
        next: response => this.notice = response.detail,
        error: error => this.error = requestError(error, 'Unable to request a reset link.'),
      });
    } else {
      const query = this.route.snapshot.queryParamMap;
      this.api.resetPassword({ uid: query.get('uid') || '', token: query.get('token') || '', password })
        .pipe(finalize(() => this.busy = false)).subscribe({
          next: response => this.router.navigate(['/login'], { replaceUrl: true, state: { notice: response.detail } }),
          error: error => this.error = requestError(error, 'Unable to update your password.'),
        });
    }
  }

  private enter(): void {
    const returnUrl = this.route.snapshot.queryParamMap.get('returnUrl');
    const workspaceRoute = /^\/(status|removals|approvals|security-check|tracking|reports)(?:\?.*)?$/;
    this.router.navigateByUrl(returnUrl && workspaceRoute.test(returnUrl) ? returnUrl : '/status', { replaceUrl: true });
  }
}

