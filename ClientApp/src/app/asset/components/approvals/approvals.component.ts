import { Component, OnInit } from '@angular/core';
import { CAsset } from 'src/app/Shared/models/casset';
import { GeneralService } from 'src/app/Shared/services/general-service/general.service';
import { SweetAlertService } from 'src/app/Shared/services/sweetalert/sweetAlert.service';
import { AssetService } from '../../services/asset.service';

@Component({
  selector: 'app-approvals',
  templateUrl: './approvals.component.html',
  styleUrls: ['./approvals.component.scss']
})
export class ApprovalsComponent implements OnInit {

  constructor(public asset_service: AssetService, private alert: SweetAlertService, public general_service: GeneralService) { }

  ngOnInit(): void {
  }


  public approveAsset(id: number, approve: boolean, status: string) {
    console.log(status)
    this.asset_service.patchAsset(id, approve, status).subscribe((res) => {
      this.alert.success("Asset Approved Sucessfully");

      this.asset_service.setAssets();
    })
  }


  public getView(asset: CAsset): boolean {


    if (this.asset_service.getEmployee().job_post == 'assets') {

      return asset.status == 'collected'

    } else if (this.asset_service.getEmployee().job_post == 'hod') {

      return asset.status == "approved_assets"
    }

    return false;

  }


}
