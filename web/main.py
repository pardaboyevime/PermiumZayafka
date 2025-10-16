from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pathlib import Path
import uvicorn
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.database import get_database

app = FastAPI(title="Stars Narxini Hisoblash", version="1.0.0")

templates = Jinja2Templates(directory="web/templates")
app.mount("/static", StaticFiles(directory="web/static"), name="static")

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/prices")
async def get_prices():
    try:
        db = get_database()
        stars_price = db.get_stars_price()
        if not stars_price:
            star_price_uzs = 230
            star_price_usd = 0.0181
            star_price_rub = 1.4375
        else:
            star_price_uzs = stars_price.price_per_star_uzs
            star_price_usd = stars_price.price_per_star_usd
            star_price_rub = stars_price.price_per_star_rub
        
        return {
            "success": True,
            "star_price_uzs": star_price_uzs,
            "star_price_usd": star_price_usd,
            "star_price_rub": star_price_rub
        }
    except Exception as e:
        print(f"Database error: {e}")
        return {
            "success": True,
            "star_price_uzs": 230,
            "star_price_usd": 0.0181,
            "star_price_rub": 1.4375
        }

@app.post("/calculate")
async def calculate_stars(stars_amount: int = Form(...)):
    if stars_amount <= 0:
        return {"error": "Stars miqdori musbat son bo'lishi kerak!"}
    
    try:
        db = get_database()
        stars_price = db.get_stars_price()
        price_per_star_uzs = stars_price.price_per_star_uzs
        price_per_star_usd = stars_price.price_per_star_usd
        price_per_star_rub = stars_price.price_per_star_rub
        if not stars_price:
            star_price_uzs = 230
            star_price_usd = 0.0181
            star_price_rub = 1.4375
        else:
            star_price_uzs = price_per_star_uzs
            star_price_usd = price_per_star_usd
            star_price_rub = price_per_star_rub
        
        total_uzs = stars_amount * star_price_uzs
        total_usd = stars_amount * star_price_usd
        total_rub = stars_amount * star_price_rub
        
        return {
            "success": True,
            "stars_amount": stars_amount,
            "total_uzs": total_uzs,
            "total_usd": total_usd,
            "total_rub": total_rub,
            "star_price_uzs": star_price_uzs,
            "star_price_usd": star_price_usd,
            "star_price_rub": star_price_rub
        }
    except Exception as e:
        print(f"Database error: {e}")
        star_price_uzs = 230
        star_price_usd = 0.0181
        star_price_rub = 1.4375
        
        total_uzs = stars_amount * star_price_uzs
        total_usd = stars_amount * star_price_usd
        total_rub = stars_amount * star_price_rub
        
        return {
            "success": True,
            "stars_amount": stars_amount,
            "total_uzs": total_uzs,
            "total_usd": total_usd,
            "total_rub": total_rub,
            "star_price_uzs": star_price_uzs,
            "star_price_usd": star_price_usd,
            "star_price_rub": star_price_rub
        }

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000) 