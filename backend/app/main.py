from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from uuid import uuid4
from datetime import datetime, timezone
from app.core.database import init_db, get_db_connection
from app.models.schemas import SourceCreate
from app.adapters.api_adapter import OpenDataAdapter
from app.engines.data_engine import DataEngine
from app.engines.analysis_engine import AnalysisEngine
from app.engines.signal_engine import SignalEngine
from app.engines.excel_exporter import ExcelReportExporter

app = FastAPI(title="AI Market Analysis System (Full Phase 1-7)")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def startup():
    init_db()

@app.get("/")
def home():
    return {"system": "PHAN TICH THI TRUONG AI", "status": "RUNNING", "docs": "/docs"}

@app.post("/api/v1/sources")
def create_source(p: SourceCreate):
    sid = str(uuid4())
    conn = get_db_connection()
    conn.execute(
        "INSERT INTO sources (id, name, source_type, website_url, api_url, data_format, asset_class, symbol, timeframe, timezone, unit) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
        (sid, p.name, "api" if p.api_url else "website", p.website_url, p.api_url, p.data_format, p.asset_class, p.symbol.upper(), p.timeframe.upper(), p.timezone, p.unit)
    )
    conn.commit()
    conn.close()
    return {"id": sid, "status": "SAVED"}

@app.get("/api/v1/sources")
def get_sources():
    conn = get_db_connection()
    rows = [dict(r) for r in conn.execute("SELECT * FROM sources").fetchall()]
    conn.close()
    return rows

@app.post("/api/v1/sources/{source_id}/sync")
async def sync_source(source_id: str):
    conn = get_db_connection()
    src = conn.execute("SELECT * FROM sources WHERE id=?", (source_id,)).fetchone()
    if not src:
        conn.close()
        raise HTTPException(404, "Khong tim thay nguon")
    adapter = OpenDataAdapter(src["api_url"] or src["website_url"])
    raw = await adapter.fetch_and_parse()
    candles, warns = DataEngine.normalize_and_save(raw, source_id, src["symbol"], src["timeframe"], src["timezone"])
    conn.execute("UPDATE sources SET status='SYNCED', last_synced_at=? WHERE id=?", (datetime.now(timezone.utc).isoformat(), source_id))
    conn.commit()
    conn.close()
    return {"synced": len(candles), "warnings": warns}

@app.get("/api/v1/signal/{symbol}/{timeframe}")
def get_signal(symbol: str, timeframe: str):
    conn = get_db_connection()
    rows = [dict(r) for r in conn.execute("SELECT * FROM candles WHERE symbol=? AND timeframe=? ORDER BY timestamp ASC", (symbol.upper(), timeframe.upper())).fetchall()]
    conn.close()
    analysis = AnalysisEngine.run_full_analysis(rows)
    return SignalEngine.generate_signal(symbol.upper(), timeframe.upper(), "DB", analysis)

@app.get("/api/v1/export/excel/{symbol}/{timeframe}")
def export_excel(symbol: str, timeframe: str):
    path = ExcelReportExporter.generate_workbook(symbol, timeframe)
    return FileResponse(path, filename="PHAN_TICH_THI_TRUONG.xlsx")
