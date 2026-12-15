import { HttpClient, HttpHeaders } from '@angular/common/http';
import { EventEmitter, Injectable } from '@angular/core';
import { Router } from '@angular/router';
import { JwtHelperService } from '@auth0/angular-jwt';
import { Observable, Subscription } from 'rxjs';
import { environment } from 'src/environments/environment';
import { IToken } from '../../interfaces/IToken';
import { IUser } from '../../interfaces/IUser';
import { CToken } from '../../models/CToken';
import { CEmployee } from '../../models/CEmployee';

@Injectable({
  providedIn: 'root',
})
export class GeneralService {
  private baseurl = environment.apiUrl + '';
  private departmentsurl = this.baseurl + 'faculty/departments';

  public headerText: string = 'Home';

  static decodedUserToken: any;
  jwthelper = new JwtHelperService();
  user!: IUser;
  private decToken!: CToken;
  tokenKey = 't3673654367237632467432623463426324st';

  constructor(
    private router: Router,
    private http: HttpClient
  ) { }




  toggleLoginModalComponent = new EventEmitter();
  hideLoginModalComponent = new EventEmitter();
  subsShowLoginModal!: Subscription;
  subsCloseLoginModal!: Subscription;
  /*signup Modal*/
  toggleSigupModalComponent = new EventEmitter();
  hideSigupModalComponent = new EventEmitter();
  subsShowSigupModal!: Subscription;
  subsCloseSigupModal!: Subscription;

  /*Login Modal*/
  toggleLoginModalComponentButtonClick() {
    this.toggleLoginModalComponent.emit();
    // console.log('invoked service');
  }

  hideLoginModalComponentButtonClick() {
    this.hideLoginModalComponent.emit();
    // console.log('invoked service');
  }



  /*signup Modal*/
  toggleSigupModalComponentButtonClick() {
    this.toggleSigupModalComponent.emit();
    // console.log('invoked service');
  }
  hideSigupModalComponentButtonClick() {
    this.hideSigupModalComponent.emit();
    // console.log('invoked service');
  }

  private decodeToken(): CToken {
    const token = localStorage.getItem(this.tokenKey);
    if (token) {
      const decToken = this.jwthelper.decodeToken(token);
      this.decToken = decToken;
      this.decToken = new CToken();
      this.decToken.userId = Number(decToken.user_id);
      this.decToken.username = decToken.username;
      this.decToken.email = decToken.email;
      this.decToken.employee=decToken.employee
      console.log("Looking CREDS--->", decToken)
      this.decToken.user = decToken.user
      // role: decToken.role,
      this.decToken.exp = decToken.exp;
      // iat: decToken.iat,
      // nbf: decToken.nbf,
      // console.log('Dec token----->', this.decToken)

      return this.decToken;
    }

    return this.decToken;
  }

  public decodedToken() {
    if (this.decToken) {
      return this.decToken;
    } else {
      return this.decodeToken();
    }
  }



  public isfromSingin: boolean = false;

  setUserToken(userToken: any) {
    console.log('User toke------>', userToken);
    localStorage.setItem('t3673654367237632467432623463426324st', userToken);
    this.decodeToken();
    console.log('Token Set');
    this.isfromSingin = true;
  }


 

  notificationkey = 'Notification3673654367237632467432623415gH4ktuiW';

  public setNotificationToken(notificationToken: any) {
    localStorage.setItem(this.notificationkey, notificationToken);
    this.decodeToken();
    console.log('Notification Token Set');
  }

  public notificationTokenExist(): boolean {
    return !!localStorage.getItem(this.notificationkey);
  }

  isSocialUser(): any { }
  getHttpHeaders(): HttpHeaders {
    const httpHeaders = new HttpHeaders({
      'Content-Type': 'application/json',
      Authorization: 'Bearer ' + localStorage.getItem(this.tokenKey),
    });
    return httpHeaders;
  }

  public getUID(): string {
    try {
      return localStorage.getItem('uidhdajfhjajfhjkdf');

    } catch (error) {
      return null;
    }
  }

  public setUID(uid: string) {

    localStorage.setItem('uidhdajfhjajfhjkdf', uid);
  }

  loggedIn() {
    try {
      const token = localStorage.getItem(this.tokenKey);
      const isExpired = this.jwthelper.isTokenExpired(token);
      // console.log(isExpired);
      return !isExpired;
    } catch (error) {
      this.logout();
      return false;
    }
  }

  logout() {
    localStorage.removeItem(this.tokenKey);
    localStorage.removeItem(this.notificationkey);

    // this.router.navigate(['']);
    window.location.reload();
  }

  /*
  getSignedUser() {
    return (this.userDetails = {
      id: 1,
      username: 'Kumbirai2',
      surname: 'Bodzo',
      email: 'bodzok2@gmail.com',
      activated: true,
      jobPosition: {
        id: 0,
        name: 'Bungee'
      },
      operation: {
        id: 0,
        name: null
      },
      roles: ['Admin']
    });
  }
  */
}
