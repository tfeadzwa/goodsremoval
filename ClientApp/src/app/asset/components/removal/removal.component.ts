import { Component, OnInit } from '@angular/core';
import { AssetService } from '../../services/asset.service';
import { SweetAlertService } from 'src/app/Shared/services/sweetalert/sweetAlert.service';
import { CAsset } from 'src/app/Shared/models/casset';

@Component({
  selector: 'app-removal',
  templateUrl: './removal.component.html',
  styleUrls: ['./removal.component.scss']
})
export class RemovalComponent implements OnInit {

  constructor(public asset_service:AssetService,private alert:SweetAlertService) { }

  ngOnInit(): void {
  }




  public deleteAsset(id:number){


this.asset_service.deleteAsset(id).subscribe((res)=>{


this.alert.success2("Asset deleted sucessfully");
this.asset_service.setAssets();
})

  }



public deliverAsset(asset:CAsset){

  this.asset_service.patchAsset(asset.id,true,'delivered').subscribe((res)=>{

    this.alert.success2("")
  })
}



}
