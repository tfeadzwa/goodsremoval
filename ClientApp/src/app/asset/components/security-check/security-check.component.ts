import { Component, OnInit } from '@angular/core';
import { CAsset } from 'src/app/Shared/models/casset';
import { GeneralService } from 'src/app/Shared/services/general-service/general.service';
import { SweetAlertService } from 'src/app/Shared/services/sweetalert/sweetAlert.service';
import { AssetService } from '../../services/asset.service';

@Component({
  selector: 'app-security-check',
  templateUrl: './security-check.component.html',
  styleUrls: ['./security-check.component.scss']
})
export class SecurityCheckComponent implements OnInit {


  public status = ""
  constructor(public asset_service: AssetService, public alert: SweetAlertService, public general_service: GeneralService) { }

  ngOnInit(): void {
  }

  public getView(asset: CAsset): boolean {


    if (this.asset_service.getEmployee().job_post == 'security') {

      // console.log("Employed Check-->", asset.source, this.asset_service.getEmployee().organization)

      if ((asset.source == this.asset_service.getEmployee().organization) && (asset.status == "approved_hod")) {
        this.status = "security_source"
        return true;
      }
      else if ((asset.destination == this.asset_service.getEmployee().organization) && (asset.status == "security_source")) {
        this.status = "security_destination"
        return true;
      }


    }
    return false;

  }


  public passSecurity(id: number, pass: boolean, status: string) {

    console.log(this.status)
    this.asset_service.patchAsset(id, pass, this.status).subscribe((res) => {

      this.alert.success("Security Check Passed");
      this.asset_service.setAssets();
    });


  }



}
