import psycopg2

#connect to db

with psycopg2.connect(
    host="localhost",
    database="test",
    user="postgres",
    password="Deloitte2014",
) as conn:
    with conn.cursor() as cur:
        # execute query
        cur.execute("INSERT INTO user_account_s VALUES (%s, %s)", (6, "Jake"))
        cur.execute("SELECT * FROM user_account_s")
        cur.execute("SELECT * FROM user_account_s")

        rows = cur.fetchall()
        for row in rows:
            print(row)

        # close cursor and connection

conn.close()




