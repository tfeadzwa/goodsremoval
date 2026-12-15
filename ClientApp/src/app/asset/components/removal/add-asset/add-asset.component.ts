import { Component, Input, OnInit } from '@angular/core';
import { FormGroup, FormBuilder, Validators } from '@angular/forms';
import { SweetAlertService } from 'src/app/Shared/services/sweetalert/sweetAlert.service';
import { AssetService } from 'src/app/asset/services/asset.service';

@Component({
  selector: 'app-add-asset',
  templateUrl: './add-asset.component.html',
  styleUrls: ['./add-asset.component.scss']
})
export class AddAssetComponent implements OnInit {

  public addAssetForm!: FormGroup;

  @Input() public product;
  public isUpdate = false;
  constructor(
    public fb: FormBuilder,
    public asset_service: AssetService,
    public alert: SweetAlertService
  ) { }

  ngOnInit() {
    this.addAssetForm = this.fb.group({
      name: ['tv', [Validators.required]],
      brand: ['sonny', [Validators.required]],
      description: ['iyoyo', [Validators.required]],
      serial: ['12133ff', [Validators.required]],
      destination: [1, [Validators.required]],
      source: [2, [Validators.required]],
      specs: [['dhdh','gsgs'], [Validators.required]],
    });







    // if (this.product) {
    //   this.isUpdate = true;
    //   this.addProductForm.get('name').setValue(this.product.name);
    //   this.addProductForm.get('brand').setValue(this.product.price);
    //   this.addProductForm.get('description').setValue(this.product.description);
    //   this.addProductForm.get('category').setValue(this.product.category.id);
    //   console.log('Editing product', this.product);
    // }






  }







  public saveAsset(){
    this.asset_service.postAsset(this.addAssetForm.value).subscribe((res)=>{

this.alert.success2("Asset Set for removal")
this.asset_service.setAssets()

    })
  }













  // public SaveProduct() {
  //   if (this.isUpdate) {
  //     console.log('Is updating');

  //     let frm: FormData = this.addProductForm.value;
  //     frm['id'] = this.product.id;

  //     this.product_service.updateProduct(frm).subscribe((res) => {
  //       this.alert.success('Product Updated');
  //       this.product_service.setProducts();

  //       this.product_service.updateDialog = false;
  //     });
  //   } else {
  //     this.product_service
  //       .saveProduct(this.addProductForm.value)
  //       .subscribe((res) => {
  //         this.alert.success('Product Saved');

  //         this.product_service.setProducts();
  //         this.product_service.addDialog = false;
  //       });
  //   }
  // }
}
