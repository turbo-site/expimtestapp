from fastapi import APIRouter
from pydantic import BaseModel, Field

from services.operationService import addPurchase, addSale

router = APIRouter()


class PurchasePayload(BaseModel):
    product_id: int
    purchase_date: str
    qty: int
    unit_cost_kop: int
    doc_no: str = ''


class ExpensePayload(BaseModel):
    kind: str
    amount_kop: int


class SalePayload(BaseModel):
    product_id: int
    marketplace: str
    sale_date: str
    qty: int
    unit_price_kop: int
    expenses: list[ExpensePayload] = Field(default_factory=list)


@router.post('/purchases')
def createPurchase(payload: PurchasePayload):
    """
    Создаёт поступление.

    @param {PurchasePayload} payload
    @returns {dict}
    """
    return addPurchase(payload.model_dump())


@router.post('/sales')
def createSale(payload: SalePayload):
    """
    Создаёт продажу с расходами.

    @param {SalePayload} payload
    @returns {dict}
    """
    return addSale(payload.model_dump())
