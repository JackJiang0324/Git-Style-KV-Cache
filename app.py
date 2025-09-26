from flask import Flask, jsonify
import os, pymysql, pathlib


MYSQL_HOST = os.getenv("MYSQL_HOST", "127.0.0.1")
MYSQL_PORT = int(os.getenv("MYSQL_PORT", "3306"))
MYSQL_USER = os.getenv("MYSQL_USER", "root")
MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", "yourpass")
MYSQL_DB = os.getenv("MYSQL_DB", "kvchat")

app = Flask(__name__)

def get_db_conn():
    return pymysql.connect(
        host=MYSQL_HOST, port=MYSQL_PORT,
        user=MYSQL_USER, password=MYSQL_PASSWORD,
        database=MYSQL_DB,
        cursorclass=pymysql.cursors.DictCursor,
        autocommit=True,
    )

def get_server_conn():
    # 不指定 database，用于 /init-db 导入 schema.sql
    return pymysql.connect(
        host=MYSQL_HOST, port=MYSQL_PORT,
        user=MYSQL_USER, password=MYSQL_PASSWORD,
        cursorclass=pymysql.cursors.DictCursor,
        autocommit=True,
    )

@app.get("/hello")
def hello():
    
    with get_db_conn() as conn, conn.cursor() as cur:
        cur.execute("SELECT 'Hello World' AS msg;")
        row = cur.fetchone()
    return jsonify(row)

@app.get("/init-db")
def init_db():
   
    schema_path = pathlib.Path(__file__).with_name("schema.sql")
    sql = schema_path.read_text(encoding="utf-8")
    statements = [s.strip() for s in sql.split(";") if s.strip()]
    with get_server_conn() as conn, conn.cursor() as cur:
        for s in statements:
            cur.execute(s + ";")
    return {"ok": True, "msg": "schema applied"}

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
