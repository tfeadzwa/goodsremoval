import { CommonModule } from '@angular/common';
import { TestBed } from '@angular/core/testing';
import { FormsModule, ReactiveFormsModule } from '@angular/forms';
import { RouterTestingModule } from '@angular/router/testing';
import { of } from 'rxjs';
import { AssetComponent } from './asset.component';
import { RelocationApi, Staff } from './services/relocation-api.service';

describe('AssetComponent', () => {
  it('opens the relocation form for an ICT staff member', async () => {
    const employee: Staff = {
      id: 1, name: 'Tariro Moyo', first_name: 'Tariro', last_name: 'Moyo', email: 'tariro@example.test',
      ec: 'TEST-1', role: 'collector', role_name: 'ICT staff', campus: 1, campus_name: 'Main Campus', phone: '',
    };
    await TestBed.configureTestingModule({
      imports: [CommonModule, FormsModule, ReactiveFormsModule, RouterTestingModule],
      declarations: [AssetComponent],
      providers: [{
        provide: RelocationApi,
        useValue: {
          session: () => of({ employee }),
          campuses: () => of([{ id: 2, name: 'Receiving Campus' }]),
          movements: () => of([]),
        },
      }],
    }).compileComponents();
    const fixture = TestBed.createComponent(AssetComponent);
    fixture.detectChanges();
    fixture.componentInstance.show('new');
    fixture.detectChanges();
    expect(fixture.nativeElement.querySelector('dialog[open] #dialog-title').textContent).toBe('New relocation');
    expect(fixture.nativeElement.querySelector('dialog[open] form')).toBeTruthy();
    fixture.componentInstance.closePanel();
  });
});
