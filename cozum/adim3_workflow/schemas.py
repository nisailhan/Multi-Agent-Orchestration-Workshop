"""Agent'lar arasında taşınan verinin şekli."""

from pydantic import BaseModel, Field


class Profil(BaseModel):
    konu: str = Field(description="Öğrenilecek konu")
    seviye: str = Field(description="başlangıç, orta veya ileri")
    hedef: str = Field(description="Kullanıcının ulaşmak istediği somut sonuç")
    haftalik_saat: int = Field(ge=1, le=60, description="Belirtilmediyse 5")
    hafta_sayisi: int = Field(ge=1, le=12, description="Belirtilmediyse 4")


class Hafta(BaseModel):
    hafta: int
    odak: str
    kaynak: str = Field(description="Kaynağın adı ve platformu, URL yazma")
    cikti: str = Field(description="Hafta sonunda ortaya çıkacak somut şey")
    saat: float


class Plan(BaseModel):
    baslik: str
    haftalar: list[Hafta]
