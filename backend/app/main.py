from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.routers import admin_admins, admin_broadcast, admin_catalog, admin_core, admin_marketplace, admin_operations, admin_revenue, admin_users, auth, favorites, inventory, me, skins, steam, trade

app = FastAPI(title="ABUDROP API", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=list(settings.cors_origins),
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
    allow_headers=["Content-Type", "Authorization"],
)
app.include_router(skins.router)
app.include_router(auth.router)
app.include_router(me.router)
app.include_router(favorites.router)
app.include_router(steam.router)
app.include_router(trade.router)
app.include_router(inventory.router)
app.include_router(admin_core.router)
app.include_router(admin_users.router)
app.include_router(admin_catalog.router)
app.include_router(admin_marketplace.router)
app.include_router(admin_operations.router)
app.include_router(admin_admins.router)
app.include_router(admin_broadcast.router)
app.include_router(admin_revenue.router)


@app.get("/api/health")
def health():
    return {"status": "ok"}
