from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.catalog.models import CatalogSkin
from app.db import get_session
from app.deps import AdminContext, require_permission
from app.models import AdminAuditLog
from app.schemas_catalog_admin import CatalogAdminCreateIn, CatalogAdminPatchIn
from app.schemas import SkinOut

router = APIRouter(prefix="/api/admin/catalog", tags=["admin", "catalog"])


@router.get("/skins")
def admin_catalog_list(
    q: str | None = Query(default=None, max_length=128),
    page: int = Query(default=1, ge=1, le=100_000),
    page_size: int = Query(default=25, ge=1, le=100),
    ctx: AdminContext = Depends(require_permission("catalog:view")),
    db: Session = Depends(get_session),
):
    query = select(CatalogSkin)
    if q:
        term = f"%{q.lower()}%"
        query = query.where(or_(func.lower(CatalogSkin.name).like(term), func.lower(CatalogSkin.source_id).like(term)))
    total = db.scalar(select(func.count()).select_from(CatalogSkin)) or 0
    if q:
        total_query = select(func.count()).select_from(CatalogSkin)
        term = f"%{q.lower()}%"
        total_query = total_query.where(or_(func.lower(CatalogSkin.name).like(term), func.lower(CatalogSkin.source_id).like(term)))
        total = db.scalar(total_query) or 0
    rows = db.scalars(query.order_by(CatalogSkin.name.asc(), CatalogSkin.wear.asc()).offset((page - 1) * page_size).limit(page_size)).all()
    return {
        "items": [SkinOut.model_validate(row) for row in rows],
        "total": total,
        "page": page,
        "pages": max(1, (total + page_size - 1) // page_size),
    }


@router.post("/skins", status_code=201)
def admin_catalog_create(
    body: CatalogAdminCreateIn,
    ctx: AdminContext = Depends(require_permission("catalog:create")),
    db: Session = Depends(get_session),
):
    existing = db.scalar(select(CatalogSkin).where(CatalogSkin.provider == "admin", CatalogSkin.source_id == body.source_id))
    if existing:
        raise HTTPException(status_code=409, detail="Bu source_id bilan skin mavjud")
    row = CatalogSkin(
        provider="admin",
        source_id=body.source_id,
        name=body.name,
        weapon=body.weapon,
        category=body.category,
        wear=body.wear,
        rarity=body.rarity,
        image=body.image,
        stattrak=body.stattrak,
        souvenir=body.souvenir,
        is_visible=True,
        is_featured=False,
        is_new=True,
        synced_at=datetime.now(timezone.utc),
    )
    db.add(row)
    db.flush()
    db.add(AdminAuditLog(actor_user_id=ctx.user.id, action="catalog_skin_created", target_user_id=None, details=f'{{"skin_id":{row.id},"source_id":"{body.source_id}"}}'))
    db.commit()
    db.refresh(row)
    return SkinOut.model_validate(row)


@router.patch("/skins/{skin_id}")
def admin_catalog_patch(
    skin_id: int,
    body: CatalogAdminPatchIn,
    ctx: AdminContext = Depends(require_permission("catalog:update")),
    db: Session = Depends(get_session),
):
    row = db.get(CatalogSkin, skin_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Skin topilmadi")
    changes = {}
    for field in ("name", "is_visible", "is_featured", "is_new"):
        value = getattr(body, field)
        if value is not None:
            setattr(row, field, value)
            changes[field] = value
    db.add(AdminAuditLog(actor_user_id=ctx.user.id, action="catalog_skin_updated", details=str(changes).replace("'", '"')))
    db.commit()
    db.refresh(row)
    return SkinOut.model_validate(row)


@router.delete("/skins/{skin_id}")
def admin_catalog_archive(
    skin_id: int,
    ctx: AdminContext = Depends(require_permission("catalog:delete")),
    db: Session = Depends(get_session),
):
    row = db.get(CatalogSkin, skin_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Skin topilmadi")
    row.is_visible = False
    db.add(AdminAuditLog(actor_user_id=ctx.user.id, action="catalog_skin_archived", details=f'{{"skin_id":{skin_id}}}'))
    db.commit()
    return {"archived": True, "skin_id": skin_id}
