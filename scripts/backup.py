"""자동 백업 스크립트.

매일 03:00에 cron 또는 launchd로 호출되도록 설계.
- joro.db → backups/YYYY-MM-DD.db로 복사
- 30일치 보관, 그 이상은 삭제
"""
import sys
from pathlib import Path
from datetime import datetime, timedelta
from shutil import copy2

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from config import Config


def main():
    if not Config.DB_PATH.exists():
        print(f"[backup] DB 없음, 건너뜀: {Config.DB_PATH}")
        return

    Config.BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    today = datetime.now().strftime("%Y-%m-%d")
    target = Config.BACKUP_DIR / f"auto_{today}.db"
    copy2(Config.DB_PATH, target)
    print(f"[backup] 완료: {target}")

    # 30일 초과 백업 삭제
    cutoff = datetime.now() - timedelta(days=30)
    deleted = 0
    for f in Config.BACKUP_DIR.glob("auto_*.db"):
        if datetime.fromtimestamp(f.stat().st_mtime) < cutoff:
            f.unlink()
            deleted += 1
    if deleted:
        print(f"[backup] 30일 초과 백업 {deleted}개 삭제")


if __name__ == "__main__":
    main()
