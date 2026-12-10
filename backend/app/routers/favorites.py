from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.catalog.models import CatalogSkin
from app.db import get_session
from app.deps import get_current_user
from app.models import Favorite, User
from app.schemas_user import FavoriteListOut, FavoriteOut

router = APIRouter(prefix="/api/favorites", tags=["favorites"])


def _out(skin: CatalogSkin) -> FavoriteOut:
    return FavoriteOut(skin_id=skin.id, name=skin.name, weapon=skin.weapon, wear=skin.wear,
                       rarity=skin.rarity, image=skin.image, is_demo=skin.provider == "demo")


@router.get("", response_model=FavoriteListOut)
def list_favorites(user: User = Depends(get_current_user), db: Session = Depends(get_session)):
    rows = db.execute(
        select(CatalogSkin).join(Favorite, Favorite.skin_id == CatalogSkin.id)
        .where(Favorite.user_id == user.id).order_by(Favorite.created_at.desc()).limit(500)
    ).scalars().all()
    return FavoriteListOut(items=[_out(r) for r in rows], total=len(rows))


@router.post("/{skin_id}", response_model=FavoriteOut)
def add_favorite(skin_id: int, response: Response, user: User = Depends(get_current_user), db: Session = Depends(get_session)):
    skin = db.get(CatalogSkin, skin_id)
    if skin is None:
        raise HTTPException(status_code=404, detail="Skin topilmadi")
    existing = db.scalar(select(Favorite).where(Favorite.user_id == user.id, Favorite.skin_id == skin_id))
    if existing:
        response.status_code = status.HTTP_200_OK
        return _out(skin)
    try:
        db.add(Favorite(user_id=user.id, skin_id=skin_id))
        db.commit()
    except IntegrityError:
        db.rollback()  # concurrent duplicate: the unique constraint held
    response.status_code = status.HTTP_201_CREATED
    return _out(skin)


@router.delete("/{skin_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_favorite(skin_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_session)):
    db.query(Favorite).filter(Favorite.user_id == user.id, Favorite.skin_id == skin_id).delete()
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
