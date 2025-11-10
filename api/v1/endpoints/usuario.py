from typing import List, Optional, Any

from fastapi import APIRouter, HTTPException, Depends, Response, status
from fastapi.security import OAuth2PasswordRequestForm
from fastapi.responses import JSONResponse

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.exc import IntegrityError

from models.usuario_model import UsuarioModel
from schemas.usuario_schema import UsuarioSchemaBase, UsuarioSchemaCrate, UsuarioSchemaArtigos, UsuarioSchemaUpdate
from core.deps import get_session, get_current_user
from core.security import gerar_hash_senha
from core.auth import autenticar_usuario, criar_token_acesso


router = APIRouter()


#GET Logado
@router.get('/logado', response_model=UsuarioSchemaBase)
def get_logado(
    usuario_logado: UsuarioModel = Depends(get_current_user)):
    return usuario_logado


#POST Signup
@router.post('/signup', status_code=status.HTTP_201_CREATED, response_model=UsuarioSchemaBase)
async def post_usuario(
    usuario: UsuarioSchemaCrate,
    db: AsyncSession = Depends(get_session)
):
    novo_usuario = UsuarioModel(
        nome=usuario.nome,
        sobrenome=usuario.sobrenome,
        email=usuario.email,
        senha=gerar_hash_senha(usuario.senha),
        eh_admin=usuario.eh_admin
    )
    async with db as session:
        try:
            session.add(novo_usuario)
            await session.commit()
            await session.refresh(novo_usuario)
        except IntegrityError:
            raise HTTPException(
                status_code=status.HTTP_406_NOT_ACCEPTABLE,
                detail='Ja existe um usuario com este email cadastrado.'
            )
        else:
            return novo_usuario

# GET Usuarios
@router.get('/', response_model=List[UsuarioSchemaBase])
async def get_usuarios(db: AsyncSession = Depends(get_session)):
    async with db as session:
        query = select(UsuarioModel)
        result = await session.execute(query)
        usuarios: List[UsuarioModel] = result.scalars().unique().all()
        return usuarios 
    
    # GET Usuario por ID
@router.get('/{usuario_id}', response_model=UsuarioSchemaArtigos, status_code=status.HTTP_200_OK)
async def get_usuario(
    usuario_id: int,
    db: AsyncSession = Depends(get_session)):
    async with db as session:
        query = select(UsuarioModel).filter(UsuarioModel.id == usuario_id)
        result = await session.execute(query)
        usuario: UsuarioSchemaArtigos = result.scalars().unique().one_or_none()
        if usuario:
            return usuario
        else:
            raise HTTPException(detail='Usuario nao encontrado', status_code=status.HTTP_404_NOT_FOUND)
        

# PUT Usuario
@router.put('/{usuario_id}', response_model=UsuarioSchemaBase, status_code=status.HTTP_202_ACCEPTED)
async def put_usuario(
    usuario_id: int,
    usuario: UsuarioSchemaUpdate,
    db: AsyncSession = Depends(get_session)
):
    async with db as session:
        query = select(UsuarioModel).filter(UsuarioModel.id == usuario_id)
        result = await session.execute(query)
        usuario_up: UsuarioSchemaBase = result.scalars().unique().one_or_none()
        if usuario_up:
            if usuario.nome:
                usuario_up.nome = usuario.nome
            if usuario.sobrenome:
                usuario_up.sobrenome = usuario.sobrenome
            if usuario.email:
                usuario_up.email = usuario.email
            if usuario.eh_admin:
                usuario_up.eh_admin = usuario.eh_admin
            if usuario.senha:
                usuario_up.senha = gerar_hash_senha(usuario.senha)
            await session.commit()
            return usuario_up
        else:
            raise HTTPException(detail='Usuario nao encontrado', status_code=status.HTTP_404_NOT_FOUND)
        
        # DELETE Usuario
@router.delete('/{usuario_id}', status_code=status.HTTP_204_NO_CONTENT) 
async def delete_usuario(
    usuario_id: int,
    db: AsyncSession = Depends(get_session)
):
    async with db as session:
        query = select(UsuarioModel).filter(UsuarioModel.id == usuario_id)
        result = await session.execute(query)
        usuario_del: UsuarioSchemaArtigos = result.scalars().unique().one_or_none()
        if usuario_del:
            await session.delete(usuario_del)
            await session.commit()
            return Response(status_code=status.HTTP_204_NO_CONTENT)
        else:
            raise HTTPException(detail='Usuario nao encontrado', status_code=status.HTTP_404_NOT_FOUND)
        

# POST Login
@router.post('/login', status_code=status.HTTP_200_OK)
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: AsyncSession = Depends(get_session)
):
    usuario = await autenticar_usuario(email=form_data.username, senha=form_data.password, db=db)

    if not usuario:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail='Email ou senha incorretos'
        )

    token_acesso = criar_token_acesso(sub=str(usuario.id))

    return JSONResponse(
        status_code=status.HTTP_200_OK,
        content={
            "access_token": token_acesso,
            "token_type": "bearer"
        }
    )
