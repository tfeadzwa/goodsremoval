import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';

import { AuthenticationRootComponent } from './Components/authentication-root/authentication-root.component';
import { SharedModule } from '../Shared/Shared.module';
import { AuthenticationRoutingModule } from './authentication-routing.module';
import { LoginComponent } from './Components/login/login.component';
import { SweetAlertService } from '../Shared/services/sweetalert/sweetAlert.service';

@NgModule({
  imports: [
    CommonModule, SharedModule,AuthenticationRoutingModule

  ],
  declarations: [AuthenticationRootComponent,LoginComponent,
  ],
  providers: [SweetAlertService]
})

export class AuthenticationModule { }
