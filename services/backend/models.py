from uuid import UUID

from pydantic import AwareDatetime, BaseModel, Field


class Purchase(BaseModel):
    purchase_id: UUID
    item_id: str = Field(min_length=1)
    item_name: str = Field(min_length=1)
    quantity: int = Field(gt=0)
    unit_price_agorot: int = Field(ge=0)
    created_at: AwareDatetime
