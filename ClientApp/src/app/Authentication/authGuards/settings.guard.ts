import { Injectable } from '@angular/core';
import {
  ActivatedRouteSnapshot, CanActivate,
  CanActivateChild, Router, RouterStateSnapshot
} from '@angular/router';
import { GeneralService } from 'src/app/Shared/services/general-service/general.service';
import { SweetAlertService } from 'src/app/Shared/services/sweetalert/sweetAlert.service';


@Injectable({
  providedIn: 'root'
})
export class SettingsGuard implements CanActivate {
  constructor(
    private router: Router,
    // private authenticationService: AuthenticationService,

    //private eventEmitterService: EventEmitterService
    private general_service: GeneralService,
    private alert:SweetAlertService,
  ) { }
  canActivate(
    route: ActivatedRouteSnapshot,
    state: RouterStateSnapshot
  ): boolean {

    if (!this.general_service.getSettings()) {
      console.log('Your settings are--->', this.general_service.getSettings());
      return true;
    }
    this.alert.error3("You dont have access to this feature, contact the developer!")
    return false;
  }


}
