from pydantic import BaseModel
from typing import Optional, Literal

class SourceCreate(BaseModel):
    name: str
    source_type: Literal["auto", "website", "api", "file", "image"] = "auto"
    website_url: Optional[str] = None
    api_url: Optional[str] = None
    data_format: Literal["JSON", "CSV"] = "JSON"
    asset_class: Literal["Crypto", "Forex", "Commodity", "Stock", "Fund"]
    symbol: str
    timeframe: str = "H1"
    timezone: str = "UTC"
    unit: str = "USD"
    is_active: bool = True

class ImageAnalysisRequest(BaseModel):
    image_urls: list[str]
    prompt_mode: Literal["comprehensive", "price_action_smc", "buy_sell_scan", "compare"] = "comprehensive"
    user_note: Optional[str] = None
