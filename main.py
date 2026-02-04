def main():
    from app.server import serve
    import os
    host = os.getenv("HOST", "127.0.0.1")
    port = int(os.getenv("PORT", "8000"))
    print(f"Iniciando servidor en http:
    
    //{host}:{port}")
    serve(host=host, port=port)


if __name__ == "__main__":
    main()
