import { GeneralService } from 'src/app/Shared/services/general-service/general.service';
import { HttpClient, HttpHeaders } from '@angular/common/http';
import { Injectable } from '@angular/core';
import { Router } from '@angular/router';
import { JwtHelperService } from '@auth0/angular-jwt';
import { Observable } from 'rxjs';
import { map } from 'rxjs/operators';
import { IToken } from 'src/app/Shared/interfaces/IToken';
import { environment } from 'src/environments/environment';
import { IUser } from 'src/app/Shared/interfaces/IUser';
import { IUserLogin } from 'src/app/Shared/interfaces/IUserLogin';
import { CEmployee } from 'src/app/Shared/models/CEmployee';
// import { IToken } from '../../interfaces/IToken';
// import { IUserLogin } from '../../interfaces/IUserLogin';

@Injectable({
  providedIn: 'root',
})
export class RestAuthService {
  // static decodedUserToken;
  private baseUrl = environment.apiUrl + 'auth/';

  // private authBaseurl = this.baseUrl + 'rest/';
  private loginUrl = this.baseUrl + 'rest/login/';
  private signupUrl = this.baseUrl + 'rest/signup/';
  private userdata = this.baseUrl + 'employee';
  jwthelper = new JwtHelperService();

  decodedToken: IToken;
  constructor(
    private http: HttpClient,

    // private authService: AuthService,
    private generalService: GeneralService,
    private router: Router
  ) { }

  public register(model: any): Observable<any> {
    // console.log(model);

    return this.http.post<any>(this.signupUrl, model).pipe(
      map(
        (response) => {
          // if there is a result and token then login is successful

          //console.log(response);
          //const user = response.user;
          const token = response.token;
          // storing the userdata to local storage

          if (token) {
            this.generalService.setUserToken(token);
          }

          return response;
        },
        (error) => {
          console.log(error);
          // console.log(error.OPTIONS);
        }
      )
    );
  }

  public saveUID(uid): Observable<any> {
    return this.http.post<any>(this.loginUrl, uid).pipe(
      map(
        (response) => {
          // if there is a result and token then login is successful
          // console.log(response);
          // if (response) {
          //   this.generalService.setUID(uid);
          // }

          return response;
        },
        (error) => {
          console.log(error);
        }
      )
    );
  }

  public login(model: IUserLogin): Observable<any> {

    return this.http.post<any>(this.loginUrl, model).pipe(
      map(
        (response) => {
          // if there is a result and token then login is successful
          // console.log(response);
          if (response) {

            this.generalService.setUserToken(response.token);

      


          }

          return response;
        },
        (error) => {
          console.log(error);
          console.log('I am Kings---->');
        }
      )
    );
  }










}
