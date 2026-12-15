import { IToken } from "../interfaces/IToken";
import { CUser } from "../models/CUser";
import { CEmployee } from "./CEmployee";

export class CToken implements IToken{
  userId: number;
  username: string;
  email: string;
  exp: number;
  employee:CEmployee;
  user: CUser;
  // role: string[];
  // iat: number;
  // nbf: number;
}
