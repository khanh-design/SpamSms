# VN sources package — 5 Playwright + 4 HTTP API extras (all verified working)
from src.vn.longchau import LongChauSpammer
from src.vn.bhx import BhxSpammer
from src.vn.pharmacity import PharmacitySpammer
from src.vn.tgdd import TgddSpammer
from src.vn.dienmayxanh import DienmayxanhSpammer

from src.vn.extras import (
    MochaSpammer, ViettelPostSpammer,
    Tv360Spammer, FptShopSpammer,
)

__all__ = [
    "LongChauSpammer", "BhxSpammer", "PharmacitySpammer",
    "TgddSpammer", "DienmayxanhSpammer",
    "MochaSpammer", "ViettelPostSpammer", "Tv360Spammer", "FptShopSpammer",
]
