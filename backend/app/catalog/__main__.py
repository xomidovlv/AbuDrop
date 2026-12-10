"""CLI: python -m app.catalog sync [--dataset skins_not_grouped] | seed-demo"""
import argparse
import asyncio

from app.catalog.loader import sync_skins
from app.catalog.providers.bymykel import ByMykelProvider
from app.config import settings
from app.db import SessionLocal


async def _sync(dataset: str) -> None:
    provider = ByMykelProvider(
        base_url=settings.bymykel_base_url,
        language=settings.bymykel_language,
        cache_dir=__import__("pathlib").Path(settings.catalog_cache_dir),
    )
    try:
        with SessionLocal() as session:
            report = await sync_skins(session, provider, dataset)
        print(f"{report.dataset}: received={report.received} upserted={report.upserted} "
              f"rejected={len(report.rejected)} new={len(report.new_names)}")
        if report.new_names:
            import httpx
            from datetime import datetime, timezone
            from app.services.notifications import notify_new_skins
            batch = datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S")
            async with httpx.AsyncClient() as client:
                with SessionLocal() as session:
                    result = await notify_new_skins(session, client, report.new_names, batch)
            print(f"notifications: {result}")
    finally:
        await provider.aclose()


def main() -> None:
    parser = argparse.ArgumentParser(prog="app.catalog")
    sub = parser.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("sync")
    s.add_argument("--dataset", default="skins_not_grouped", choices=["skins", "skins_not_grouped", "all"])
    sub.add_parser("seed-demo")
    args = parser.parse_args()
    if args.cmd == "sync":
        asyncio.run(_sync(args.dataset))
    elif args.cmd == "seed-demo":
        from app.catalog.demo import seed_demo
        with SessionLocal() as session:
            print(f"demo rows seeded: {seed_demo(session)}")


if __name__ == "__main__":
    main()
