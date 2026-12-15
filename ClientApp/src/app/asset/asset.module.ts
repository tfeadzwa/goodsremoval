import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { AssetComponent } from './asset.component';
import { SharedModule } from '../Shared/Shared.module';
import { RemovalComponent } from './components/removal/removal.component';
import { ApprovalsComponent } from './components/approvals/approvals.component';
import { SecurityCheckComponent } from './components/security-check/security-check.component';
import { StatusComponent } from './components/status/status.component';
import { ReportsComponent } from './components/reports/reports.component';
import { AssetRoutingModule } from './asset-routing.module';
import { AddAssetComponent } from './components/removal/add-asset/add-asset.component';
import { ViewAssetComponent } from './components/reports/view-asset/view-asset.component';
import { TrackingComponent } from './components/tracking/tracking.component';


@NgModule({
  declarations: [
    AssetComponent,

    ApprovalsComponent,
    RemovalComponent,
    SecurityCheckComponent,
    StatusComponent,
    ReportsComponent,
    AddAssetComponent,
    ViewAssetComponent,
    ViewAssetComponent,
    TrackingComponent,
  ],
  imports: [
    CommonModule,
    SharedModule,
    AssetRoutingModule
  ]
})
export class AssetModule { }
