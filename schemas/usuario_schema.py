from typing import Optional, List

from pydantic import BaseModel, EmailStr

from schemas.artigo_schema import ArtigoSchema



class UsuarioSchemaBase(BaseModel):
    id: Optional[int] = None
    nome: str
    sobrenome: str
    email: EmailStr
    eh_admin: bool = False
   
    class Config:
       # orm_mode = True
       from_attributes = True  # substitui orm_mode = True


class UsuarioSchemaCrate(UsuarioSchemaBase):  
    senha: str     


class UsuarioSchemaArtigos(UsuarioSchemaBase):
    artigos: Optional[List[ArtigoSchema]]   


class UsuarioSchemaUpdate(BaseModel):
   nome: Optional[str] = None
   sobrenome: Optional[str] = None
   email: Optional[EmailStr] = None
   senha: Optional[str] = None
   eh_admin: Optional[bool] = None