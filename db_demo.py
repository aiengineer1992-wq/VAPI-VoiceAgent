from __future__ import annotations 
from sqlalchemy import text
from database import engine,init_db

def run_sql(query:str):
    #init_db()
    with engine.begin() as conn:
        result=conn.execute(text(query))
        return result.fetchall() if result.returns_rows else result.rowcount
    
query = "SELECT * FROM appointments"
print(run_sql(query))
print('************')
query = "INSERT INTO appointments (buyer_name, property_type, appointment_time,canceled,created_at) VALUES ('John Doe', 'Condo', '2024-07-01 10:00:00', False, datetime('now'))"
print(run_sql(query))
print('************')