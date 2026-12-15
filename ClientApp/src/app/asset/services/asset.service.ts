import { HttpClient, HttpParams } from '@angular/common/http';
import { Injectable } from '@angular/core';
import { Observable } from 'rxjs/internal/Observable';
import { CEmployee } from 'src/app/Shared/models/CEmployee';
import { COrganization } from 'src/app/Shared/models/COrganization';
import { CAsset } from 'src/app/Shared/models/casset';
import { GeneralService } from 'src/app/Shared/services/general-service/general.service';
import { environment } from 'src/environments/environment';

@Injectable({
  providedIn: 'root'
})
export class AssetService {
    public addDialog=false;
    public moreDialog = false;
private assets:CAsset[]=[]
    private baseurl = environment.apiUrl + 'assets/';
    private removal_url=this.baseurl+'removal'
    private approval_url = this.baseurl + 'approval'
    private organization_url = this.baseurl + 'organization'
    private employeeUrl = environment.apiUrl + 'auth/employee/';

    private organizations:COrganization[]=[]
    private employee: CEmployee;

    constructor(private http: HttpClient,private general_service:GeneralService) { }

    public setEmployee(): Observable<CEmployee> {

        let re = this.http.get<CEmployee>(this.employeeUrl, {
            headers: this.general_service.getHttpHeaders(),
        });

     

        re.subscribe((res) => {
            this.employee = res;
            // console.log(this.products);
        });

        return re;
    }






    public getEmployee(): CEmployee {

        return this.employee;
    }





    public setOrganization(): Observable<COrganization[]> {
        let re = this.http.get<COrganization[]>(this.organization_url, {
         headers: this.general_service.getHttpHeaders(),
        });

        re.subscribe((res) => {
            this.organizations = res;
            // console.log(this.products);
        });

        return re;
    }

    public getOrganization(): COrganization[] {

        return this.organizations;

    }


    public getSingleOrganization(id:number):COrganization{


return this.organizations.find((x)=>x.id==id);

    }


    public setAssets(): Observable<CAsset[]> {
        let re = this.http.get<CAsset[]>(this.removal_url, {
            headers: this.general_service.getHttpHeaders(),
        });

        re.subscribe((res) => {
            this.assets = res;
            // console.log(this.products);
        });

        return re;
    }

public getAssets():CAsset[]{

return this.assets;

}

    public postAsset(data: any): Observable<any> {
   

        return this.http.post(this.removal_url, data, {
            // headers: this.generalService.getHttpHeaders(),
            // params: httpParams,
        });
    }



    public deleteAsset(id: number): Observable<any> {
        let parms = new HttpParams();
        parms=parms.append('asset_id',id)
        
        return this.http.delete(this.removal_url, {
            // headers: this.generalService.getHttpHeaders(),
            params: parms,
        });
    }





    public patchAsset(id: number,value:boolean,status:string): Observable<any> {
        let parms = new HttpParams();

        let type=""
        
        

        const post =this.getEmployee().job_post

        if(post=='assets'){
            type="approved_assets";
            
        }
        else if (post == 'hod'){
         type="approved_hod";
        }

        else if (post == 'security') {
            type = status
          
        }
  



        parms = parms.append('id', id)
        parms = parms.append('type', type)
        parms = parms.append('value', value)




        let data=[{'id':id,'type':type,'value':value}]


        return this.http.patch(this.removal_url,data, {
            // headers: this.generalService.getHttpHeaders(),
            params: parms,
        });
    }




}
