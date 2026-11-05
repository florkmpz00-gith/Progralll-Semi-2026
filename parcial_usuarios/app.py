from http.server import HTTPServer, BaseHTTPRequestHandler
import urllib.parse
import pymysql

HOST = "127.0.0.1"
PUERTO = 8080

def conectar_db():
    return pymysql.connect(
        host="localhost",
        user="root",
        password="",
        database="db_academica",
        cursorclass=pymysql.cursors.DictCursor
    )

class ServidorApp(BaseHTTPRequestHandler):

    def do_GET(self):
        url_parsed = urllib.parse.urlparse(self.path)
        ruta = url_parsed.path
        query_params = urllib.parse.parse_qs(url_parsed.query)

        if ruta == "/" or ruta == "/login":
            html_login = """<!DOCTYPE html>
            <html lang="es">
            <head>
                <meta charset="UTF-8">
                <title>Login - UGB usss027925</title>
                <style>
                    body { font-family: Arial, sans-serif; background-color: #eef2f5; display: flex; justify-content: center; align-items: center; height: 100vh; margin: 0; }
                    .login-card { background: white; padding: 30px; border-radius: 8px; box-shadow: 0px 4px 12px rgba(0,0,0,0.15); width: 320px; }
                    h2 { margin-top: 0; color: #333; text-align: center; }
                    label { font-weight: bold; margin-top: 10px; display: block; }
                    input[type="text"], input[type="password"] { width: 100%; padding: 10px; margin-top: 5px; margin-bottom: 15px; border: 1px solid #ccc; border-radius: 4px; box-sizing: border-box; }
                    button { width: 100%; padding: 10px; background-color: #0056b3; color: white; border: none; border-radius: 4px; font-size: 16px; cursor: pointer; }
                </style>
            </head>
            <body>
                <div class="login-card">
                    <h2>Iniciar Sesión</h2>
                    <form action="/login" method="POST">
                        <label>Usuario:</label>
                        <input type="text" name="usuario" required>
                        <label>Contraseña:</label>
                        <input type="password" name="clave" required>
                        <button type="submit">Ingresar</button>
                    </form>
                </div>
            </body>
            </html>"""
            self.send_response(200)
            self.send_header("Content-type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(html_login.encode("utf-8"))

        elif ruta == "/usuarios":
            try:
                conexion = conectar_db()
                with conexion.cursor() as cursor:
                    buscar = query_params.get('buscar', [''])[0]
                    if buscar:
                        sql = "SELECT * FROM usuarios_usss027925 WHERE usuario LIKE %s OR nombre LIKE %s"
                        cursor.execute(sql, (f"%{buscar}%", f"%{buscar}%"))
                    else:
                        cursor.execute("SELECT * FROM usuarios_usss027925")
                    usuarios = cursor.fetchall()
                conexion.close()

                filas_html = ""
                for u in usuarios:
                    filas_html += f"""
                    <tr>
                        <td>{u['idUsuario']}</td>
                        <td>{u['usuario']}</td>
                        <td>{u['clave']}</td>
                        <td>{u['nombre']}</td>
                        <td>{u['direccion']}</td>
                        <td>{u['telefono']}</td>
                        <td>
                            <a class='btn btn-warning' href='/usuarios?editar={u['idUsuario']}'>Editar</a>
                            <a class='btn btn-danger' href='/usuarios/eliminar?id={u['idUsuario']}' onclick='return confirm("¿Deseas eliminar este usuario?");'>Eliminar</a>
                        </td>
                    </tr>
                    """

                id_editar = query_params.get('editar', [''])[0]
                val_id, val_usu, val_cla, val_nom, val_dir, val_tel = "", "", "", "", "", ""
                
                if id_editar:
                    conexion = conectar_db()
                    with conexion.cursor() as cursor:
                        cursor.execute("SELECT * FROM usuarios_usss027925 WHERE idUsuario = %s", (id_editar,))
                        res = cursor.fetchone()
                        if res:
                            val_id = str(res['idUsuario'])
                            val_usu = str(res['usuario'])
                            val_cla = str(res['clave'])
                            val_nom = str(res['nombre'])
                            val_dir = str(res['direccion'])
                            val_tel = str(res['telefono'])
                    conexion.close()

                html_usuarios = f"""<!DOCTYPE html>
                <html lang="es">
                <head>
                    <meta charset="UTF-8">
                    <title>Gestión de Usuarios - UGB usss027925</title>
                    <style>
                        body {{ font-family: Arial, sans-serif; margin: 25px; background-color: #f8f9fa; }}
                        .header {{ display: flex; justify-content: space-between; align-items: center; background: #343a40; color: white; padding: 15px 20px; border-radius: 6px; }}
                        .header h2 {{ margin: 0; }}
                        .header a {{ color: #ffc107; text-decoration: none; font-weight: bold; }}
                        .container {{ display: flex; gap: 20px; margin-top: 20px; }}
                        .form-section {{ background: white; padding: 20px; border-radius: 6px; box-shadow: 0 2px 5px rgba(0,0,0,0.1); width: 350px; }}
                        .table-section {{ flex-grow: 1; background: white; padding: 20px; border-radius: 6px; box-shadow: 0 2px 5px rgba(0,0,0,0.1); }}
                        input[type="text"] {{ width: 100%; padding: 8px; margin-top: 4px; margin-bottom: 12px; border: 1px solid #ced4da; border-radius: 4px; box-sizing: border-box; }}
                        button, .btn {{ padding: 8px 12px; border: none; border-radius: 4px; color: white; cursor: pointer; text-decoration: none; font-size: 14px; display: inline-block; }}
                        .btn-primary {{ background-color: #007bff; width: 100%; }}
                        .btn-warning {{ background-color: #ffc107; color: black; }}
                        .btn-danger {{ background-color: #dc3545; }}
                        .btn-secondary {{ background-color: #6c757d; }}
                        table {{ width: 100%; border-collapse: collapse; margin-top: 10px; }}
                        th, td {{ padding: 10px; border: 1px solid #dee2e6; text-align: left; }}
                        th {{ background-color: #007bff; color: white; }}
                        .search-box {{ display: flex; gap: 10px; margin-bottom: 15px; }}
                    </style>
                </head>
                <body>
                    <div class="header">
                        <h2>Gestión de Usuarios - UGB</h2>
                        <div>
                            <span>Desarrollado por: <strong>usss027925</strong></span> | 
                            <a href="/login">Cerrar Sesión</a>
                        </div>
                    </div>
                    <div class="container">
                        <div class="form-section">
                            <h3>Registro / Edición</h3>
                            <form action="/usuarios/guardar" method="POST">
                                <input type="hidden" name="idUsuario" value="{val_id}">
                                <label>Usuario:</label>
                                <input type="text" name="usuario" value="{val_usu}" required>
                                <label>Clave:</label>
                                <input type="text" name="clave" value="{val_cla}" required>
                                <label>Nombre Completo:</label>
                                <input type="text" name="nombre" value="{val_nom}" required>
                                <label>Dirección:</label>
                                <input type="text" name="direccion" value="{val_dir}" required>
                                <label>Teléfono:</label>
                                <input type="text" name="telefono" value="{val_tel}" required>
                                <button type="submit" class="btn btn-primary">Guardar Datos</button>
                                <a href="/usuarios" class="btn btn-secondary" style="margin-top: 5px; width: 100%; text-align: center; box-sizing: border-box; display: inline-block;">Limpiar / Nuevo</a>
                            </form>
                        </div>
                        <div class="table-section">
                            <h3>Lista de Usuarios Registrados</h3>
                            <form action="/usuarios" method="GET" class="search-box">
                                <input type="text" name="buscar" placeholder="Buscar por usuario o nombre..." value="{buscar}" style="margin:0;">
                                <button type="submit" class="btn btn-secondary">Buscar</button>
                            </form>
                            <table>
                                <thead>
                                    <tr>
                                        <th>ID</th>
                                        <th>Usuario</th>
                                        <th>Clave</th>
                                        <th>Nombre</th>
                                        <th>Dirección</th>
                                        <th>Teléfono</th>
                                        <th>Acciones</th>
                                    </tr>
                                </thead>
                                <tbody>
                                    {filas_html}
                                </tbody>
                            </table>
                        </div>
                    </div>
                </body>
                </html>"""

                self.send_response(200)
                self.send_header("Content-type", "text/html; charset=utf-8")
                self.end_headers()
                self.wfile.write(html_usuarios.encode("utf-8"))

            except Exception as e:
                self.send_response(500)
                self.end_headers()
                self.wfile.write(f"Error: {e}".encode("utf-8"))

        elif ruta == "/usuarios/eliminar":
            id_usuario = query_params.get('id', [''])[0]
            if id_usuario:
                try:
                    conexion = conectar_db()
                    with conexion.cursor() as cursor:
                        cursor.execute("DELETE FROM usuarios_usss027925 WHERE idUsuario = %s", (id_usuario,))
                        conexion.commit()
                    conexion.close()
                except Exception as e:
                    print(f"Error: {e}")
            self.send_response(303)
            self.send_header('Location', '/usuarios')
            self.end_headers()
        else:
            self.send_response(404)
            self.end_headers()
            self.wfile.write(b"404 No encontrado")

    def do_POST(self):
        content_length = int(self.headers['Content-Length'])
        post_data = self.rfile.read(content_length).decode('utf-8')
        params = urllib.parse.parse_qs(post_data)

        if self.path == "/login":
            usuario = params.get('usuario', [''])[0]
            clave = params.get('clave', [''])[0]
            try:
                conexion = conectar_db()
                with conexion.cursor() as cursor:
                    sql = "SELECT * FROM usuarios_usss027925 WHERE usuario = %s AND clave = %s"
                    cursor.execute(sql, (usuario, clave))
                    resultado = cursor.fetchone()
                conexion.close()

                if resultado:
                    self.send_response(303)
                    self.send_header('Location', '/usuarios')
                    self.end_headers()
                else:
                    self.send_response(200)
                    self.send_header("Content-type", "text/html; charset=utf-8")
                    self.end_headers()
                    self.wfile.write(b"<script>alert('Usuario o clave incorrectos'); window.location='/login';</script>")
            except Exception as e:
                self.send_response(500)
                self.end_headers()
                self.wfile.write(f"Error: {e}".encode("utf-8"))

        elif self.path == "/usuarios/guardar":
            id_usuario = params.get('idUsuario', [''])[0]
            usuario = params.get('usuario', [''])[0]
            clave = params.get('clave', [''])[0]
            nombre = params.get('nombre', [''])[0]
            direccion = params.get('direccion', [''])[0]
            telefono = params.get('telefono', [''])[0]
            try:
                conexion = conectar_db()
                with conexion.cursor() as cursor:
                    if id_usuario and id_usuario != "":
                        sql = "UPDATE usuarios_usss027925 SET usuario=%s, clave=%s, nombre=%s, direccion=%s, telefono=%s WHERE idUsuario=%s"
                        cursor.execute(sql, (usuario, clave, nombre, direccion, telefono, id_usuario))
                    else:
                        sql = "INSERT INTO usuarios_usss027925 (usuario, clave, nombre, direccion, telefono) VALUES (%s, %s, %s, %s, %s)"
                        cursor.execute(sql, (usuario, clave, nombre, direccion, telefono))
                    conexion.commit()
                conexion.close()
            except Exception as e:
                print(f"Error: {e}")
            self.send_response(303)
            self.send_header('Location', '/usuarios')
            self.end_headers()

def run():
    server_address = (HOST, PUERTO)
    httpd = HTTPServer(server_address, ServidorApp)
    print(f"Servidor corriendo en http://{HOST}:{PUERTO}")
    httpd.serve_forever()

if __name__ == "__main__":
    run()