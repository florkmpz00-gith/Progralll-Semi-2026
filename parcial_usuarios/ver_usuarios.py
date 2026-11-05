import pymysql

try:
    connection = pymysql.connect(
        host="localhost",
        user="root",
        password="",
        database="db_academica",
        cursorclass=pymysql.cursors.DictCursor
    )
    with connection.cursor() as cursor:
        cursor.execute("SELECT * FROM usuarios_usss027925")
        usuarios = cursor.fetchall()
        print("\n--- DATOS DE LA TABLA ---")
        for u in usuarios:
            print(u)  
        print("-------------------------\n")
    connection.close()
except Exception as e:
    print(f"Error: {e}")