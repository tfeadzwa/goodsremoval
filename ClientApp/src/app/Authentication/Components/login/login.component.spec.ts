import { CommonModule } from '@angular/common';
import { TestBed } from '@angular/core/testing';
import { ReactiveFormsModule } from '@angular/forms';
import { RouterTestingModule } from '@angular/router/testing';
import { of } from 'rxjs';
import { RelocationApi } from '../../../asset/services/relocation-api.service';
import { LoginComponent } from './login.component';

describe('LoginComponent', () => {
  it('shows the sign-in form when there is no staff session', async () => {
    await TestBed.configureTestingModule({
      imports: [CommonModule, ReactiveFormsModule, RouterTestingModule],
      declarations: [LoginComponent],
      providers: [{ provide: RelocationApi, useValue: { session: () => of({ employee: null }) } }],
    }).compileComponents();
    const fixture = TestBed.createComponent(LoginComponent);
    fixture.detectChanges();
    expect(fixture.nativeElement.querySelector('input[type="email"]')).toBeTruthy();
  });
});
