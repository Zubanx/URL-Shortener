from typing import Union
from fastapi import FastAPI
from pydantic import BaseModel, HttpUrl
from datetime import datetime, timezone
from utils import encode_base62, decode_base62
from database import get_cursor
from fastapi.responses import RedirectResponse
from fastapi.exceptions import HTTPException



app = FastAPI()

class URLItem(BaseModel):
    id: int
    url: str
    short_code: str
    created_at: datetime
    updated_at : Union[datetime, None] = None

class LongURLItem(BaseModel):
    url: str



@app.post('/api/v1/shorten', status_code=201)
async def create_short_url(item: LongURLItem) -> URLItem:
    with get_cursor(commit=True) as cursor:
        url = str(item.url)

        # Check if URL already exists
        cursor.execute(
            "SELECT * FROM urls WHERE url = %s",
            (url,)
        )
        existing = cursor.fetchone()
        
        if existing:
            # URL already exists, return existing short code
            return URLItem(
                id=existing['id'],
                url=existing['url'],
                short_code=existing['short_code'],
                created_at=existing['created_at']
            )
        
        # Insert and get all columns back
        cursor.execute(
            "INSERT INTO urls (url, short_code) VALUES (%s, %s) RETURNING *",
            (url, 'temp')
        )
        result = cursor.fetchone()
        assert result is not None  
        
        # Encode ID to short_code
        short_code = encode_base62(result['id'])

        
        # Update with actual short_code
        cursor.execute(
            "UPDATE urls SET short_code = %s WHERE id = %s",
            (short_code, result['id'])
        )
        
        return URLItem(
            id=result['id'],
            url=result['url'],
            short_code=short_code,
            created_at=result['created_at']
        )

        
@app.get('/{short_code}')
async def redirect(short_code:str):
    with get_cursor(commit=False) as cursor:
        cursor.execute(
            "SELECT url FROM urls WHERE short_code = %s", (short_code,)
        )
        result = cursor.fetchone()
        print(f"{result}")
        if not result:
            raise HTTPException(status_code=404)
        return RedirectResponse(url=result['url'])



    