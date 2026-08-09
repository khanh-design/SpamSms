# ID sources package
from src.id.payu import PayuSpammer
from src.id.matahari import MatahariSpammer
from src.id.alodok import AlodokSpammer
from src.id.olx import OlxSpammer
from src.id.socil import SocilSpammer

__all__ = [
    "PayuSpammer",
    "MatahariSpammer",
    "AlodokSpammer",
    "OlxSpammer",
    "SocilSpammer",
]
