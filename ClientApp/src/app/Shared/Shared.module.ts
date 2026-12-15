
import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { SharedComponent } from './Shared.component';
import { RouterModule } from '@angular/router';
import { FormsModule, ReactiveFormsModule } from '@angular/forms';
import { HttpClientModule } from '@angular/common/http';
import { PrimengSharedModules } from './primeng-shared.module';

@NgModule({
  imports: [CommonModule],
  exports: [
    RouterModule,

    ReactiveFormsModule,
    FormsModule,
    HttpClientModule,
    PrimengSharedModules,

  ],
  declarations: [SharedComponent,],
})
export class SharedModule {}
