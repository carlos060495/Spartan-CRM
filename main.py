import customtkinter as ctk
from database.conection import inicializar_db
from ventanas.ventana_main import VentanaPrincipal

def iniciar_app(conn):
    app = VentanaPrincipal(conn)
    app.ventana.mainloop()


if __name__ == "__main__":
    conn = inicializar_db()
    iniciar_app(conn)
