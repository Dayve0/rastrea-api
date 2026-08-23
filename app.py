import subprocess
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from scrapers import kabum 
from schemas import RespostaPesquisa

app = FastAPI()

# Configuração essencial de CORS para o Next.js conseguir ler os dados
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # A URL padrão do seu Next.js
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/pesquisar",response_model=RespostaPesquisa)
def pesquisar_produto(termo: str, loja: str = "kabum"):
    
    # Um padrão simples de roteamento para decidir qual script rodar
    scrapers_disponiveis = {
        "kabum": kabum.scrap_kabum,
    }
    
    if loja not in scrapers_disponiveis:
        raise HTTPException(status_code=400, detail="Marketplace não suportado.")
        
    try:
        # Executa a função correspondente à loja solicitada
        funcao_scraping = scrapers_disponiveis[loja]
        resultados = funcao_scraping(termo)
        
        return {
            "status": "sucesso",
            "loja": loja,
            "termo": termo,
            "total": len(resultados),
            "dados": resultados
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro na extração: {str(e)}")


if __name__ == "__main__":
    app.run(debug=True)