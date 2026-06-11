from fastapi import FastAPI, HTTPException
from database import get_connection
import traceback

app = FastAPI()

@app.get("/search")
def search_palettes(query: str):
    conn = None
    cursor = None

    try:
        conn = get_connection()
        cursor = conn.cursor()

        search_value = f"%{query.lower()}%"

        sql = """
        SELECT
            p.palette_id,
            p.palette_name,
            p.description,
            p.color1,
            p.color2,
            p.color3,
            p.color4,
            p.color5,
            t.tag_name
        FROM palette_storage p
        LEFT JOIN palette_link ptm
            ON p.palette_id = ptm.palette_id
        LEFT JOIN tags t
            ON ptm.tag_id = t.tag_id
        WHERE LOWER(p.palette_name) LIKE %s
           OR LOWER(COALESCE(t.tag_name, '')) LIKE %s
        """

        cursor.execute(sql, (search_value, search_value))
        rows = cursor.fetchall()

        result = {}

        for row in rows:
            palette_id = row[0]

            if palette_id not in result:
                result[palette_id] = {
                    "Palette_Id": row[0],
                    "Name": row[1],
                    "Description": row[2],
                    "Colors": [c for c in row[3:8] if c],
                    "Tags": []
                }

            if row[8]:
                result[palette_id]["Tags"].append(row[8])

        return list(result.values())

    except Exception as e:
        traceback.print_exc()
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )

    finally:
        if cursor:
            cursor.close()

        if conn:
            conn.close()