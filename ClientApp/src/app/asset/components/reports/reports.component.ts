import { Component, OnInit } from '@angular/core';
import { AssetService } from '../../services/asset.service';
import { SweetAlertService } from 'src/app/Shared/services/sweetalert/sweetAlert.service';

@Component({
  selector: 'app-reports',
  templateUrl: './reports.component.html',
  styleUrls: ['./reports.component.scss']
})
export class ReportsComponent implements OnInit {

  public selectedAsset

  constructor(public asset_service: AssetService, public alert: SweetAlertService) { }

  ngOnInit(): void {
  }



  public getStatuses():string[]{

return ['collected','approved_assets','approved_hod','security_source','security_destination','delivered']


  }
}
