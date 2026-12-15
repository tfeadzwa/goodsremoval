import { Injectable } from '@angular/core';
import {
  ActivatedRouteSnapshot, CanActivate,
  CanActivateChild, Router, RouterStateSnapshot
} from '@angular/router';
import { GeneralService } from '../Shared/services/general-service/general.service';
import { SweetAlertService } from '../Shared/services/sweetalert/sweetAlert.service';
import { AssetService } from '../asset/services/asset.service';


@Injectable({
  providedIn: 'root'
})
export class ApprovalsGuard implements CanActivate {
  constructor(
    private router: Router,
    // private authenticationService: AuthenticationService,

    //private eventEmitterService: EventEmitterService
    private general_service: GeneralService,
    private alert:SweetAlertService,
    private asset_service:AssetService
  ) { }
  canActivate(
    route: ActivatedRouteSnapshot,
    state: RouterStateSnapshot
  ): boolean {


    if ((this.asset_service.getEmployee().job_post == "assets") || (this.asset_service.getEmployee().job_post == "hod")) {
      return true;
    }
    this.alert.error3("You dont have access to this area")
    return false;
  }


}
