import { Component, Input, OnInit } from '@angular/core';
import { FormGroup, FormBuilder, Validators } from '@angular/forms';
import { AssetService } from 'src/app/asset/services/asset.service';
import { CAsset } from 'src/app/Shared/models/casset';
import { SweetAlertService } from 'src/app/Shared/services/sweetalert/sweetAlert.service';

@Component({
  selector: 'app-view-asset',
  templateUrl: './view-asset.component.html',
  styleUrls: ['./view-asset.component.scss']
})
export class ViewAssetComponent implements OnInit {
  public viewAssetForm!: FormGroup;

  @Input() public asset:CAsset;
  public isUpdate = false;
  constructor(
    public fb: FormBuilder,
    public asset_service: AssetService,
    public alert: SweetAlertService
  ) { }

  ngOnInit() {
    this.viewAssetForm = this.fb.group({
       name: [null, [Validators.required]],
      brand: [null, [Validators.required]],
      description: [null, [Validators.required]],
      serial: [null, [Validators.required]],
      destination: [null, [Validators.required]],
      source: [null, [Validators.required]],
      specs: [null, [Validators.required]],
    });

    this.viewAssetForm.get('destination').setValue(this.asset_service.getSingleOrganization(this.asset.destination).name)
    this.viewAssetForm.get('source').setValue(this.asset_service.getSingleOrganization(this.asset.source).name)
    this.viewAssetForm.get('name').setValue(this.asset.name)
    this.viewAssetForm.get('brand').setValue(this.asset.name)
    this.viewAssetForm.get('description').setValue(this.asset.description)
    this.viewAssetForm.get('serial').setValue(this.asset.serial)
    this.viewAssetForm.get('specs').setValue(this.asset.specs)




this.viewAssetForm.disable()








  }

}
