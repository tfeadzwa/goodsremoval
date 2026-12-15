import { NgModule } from '@angular/core';
import { RouterModule, Routes } from '@angular/router';
import { RemovalComponent } from './components/removal/removal.component';
import { ApprovalsComponent } from './components/approvals/approvals.component';
import { SecurityCheckComponent } from './components/security-check/security-check.component';
import { StatusComponent } from './components/status/status.component';
import { ReportsComponent } from './components/reports/reports.component';
import { SecurityGuard } from '../Authentication/security.guard';
import { CollectorGuard } from '../Authentication/collector.guard';
import { ApprovalsGuard } from '../Authentication/approvals.guard';


const routes: Routes = [
  {

    path: '',
    redirectTo:'approvals',
    pathMatch:'full'
  },

{
  canActivate: [CollectorGuard],
  path:'removals',
  component:RemovalComponent
},
  {
    canActivate: [ApprovalsGuard],
    path: 'approvals',
    component: ApprovalsComponent
  },
  {
    canActivate: [SecurityGuard],
    path: 'security-check',
    component: SecurityCheckComponent
  },
  {
    path: 'status',
    component: StatusComponent
  },
  {
    path: 'tracking',
    component: StatusComponent
  },

   {
    path: 'reports',
    component: ReportsComponent
  }


];

@NgModule({
  imports: [
    RouterModule.forChild(routes),
  ],
  exports: [RouterModule],
})
export class AssetRoutingModule {}
