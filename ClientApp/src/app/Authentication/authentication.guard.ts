import { Injectable } from '@angular/core';
import {
  ActivatedRouteSnapshot, CanActivate,
  CanActivateChild, Router, RouterStateSnapshot
} from '@angular/router';
import { GeneralService } from '../Shared/services/general-service/general.service';


@Injectable({
  providedIn: 'root'
})
export class AuthenticationGuard implements CanActivate {
  constructor(
    private router: Router,
    // private authenticationService: AuthenticationService,

    //private eventEmitterService: EventEmitterService
    private general_service: GeneralService,
  ) { }
  canActivate(
    route: ActivatedRouteSnapshot,
    state: RouterStateSnapshot
  ): boolean {


    if (this.general_service.loggedIn()) {
      // this.sweetAlert.success('successfully logged in auth guard');
      return true;
    }
    // this.sweetAlert.error('auth failed');
    this.router.navigate(['login'], { queryParams: { returnUrl: state.url } });
    // this.router.navigate(['/signin']);
    return false;
  }


}
