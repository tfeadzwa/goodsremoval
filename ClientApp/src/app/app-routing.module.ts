import { NgModule } from '@angular/core';
import { RouterModule, Routes } from '@angular/router';
import { AssetComponent } from './asset/asset.component';
import { LoginComponent } from './Authentication/Components/login/login.component';

const routes: Routes = [
  { path: 'login', component: LoginComponent },
  { path: 'reset-password', component: LoginComponent, data: { reset: true } },
  {
    path: '',
    component: AssetComponent,
    children: [
      { path: '', pathMatch: 'full', redirectTo: 'status' },
      { path: 'status', data: { page: 'status' }, children: [] },
      { path: 'removals', data: { page: 'removals' }, children: [] },
      { path: 'approvals', data: { page: 'approvals' }, children: [] },
      { path: 'security-check', data: { page: 'security-check' }, children: [] },
      { path: 'tracking', data: { page: 'tracking' }, children: [] },
      { path: 'reports', data: { page: 'reports' }, children: [] },
    ],
  },
  { path: '**', redirectTo: 'status' },
];

@NgModule({
  imports: [RouterModule.forRoot(routes, { scrollPositionRestoration: 'top' })],
  exports: [RouterModule],
})
export class AppRoutingModule {}
