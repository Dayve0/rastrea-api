import json
import urllib.parse
import requests
from bs4 import BeautifulSoup
from schemas import ProdutoPadrao

# Função auxiliar para varrer o JSON gigante do Next.js e achar a lista de produtos
def encontrar_produtos_no_json(obj):
    # Se achamos uma lista, vamos olhar o primeiro item para ver se tem cara de produto da Kabum
    if isinstance(obj, list) and len(obj) > 0:
        primeiro_item = obj[0]
        # IMPORTANTE Caso os nomes não baterem, olhar manualmente quais valores o site usa
        if isinstance(primeiro_item, dict) and "name" in primeiro_item and "price" in primeiro_item and "code" in primeiro_item:
            return obj # Achamos a lista de produtos!
            
        # Se não for a lista certa, continua procurando dentro desta lista
        for item in obj:
            resultado = encontrar_produtos_no_json(item)
            if resultado: return resultado
            
    # Se for um dicionário (objeto), varre todas as chaves (props, pageProps, data, etc.)
    elif isinstance(obj, dict):
        for valor in obj.values():
            resultado = encontrar_produtos_no_json(valor)
            if resultado: return resultado
            
    # Retorna lista vazia se não achar nada neste galho
    return []


def scrap_kabum(produto: str) -> list[ProdutoPadrao]:
    query_formatada = urllib.parse.quote(produto)
    # Formatando a query para busca
    url = f"https://www.kabum.com.br/busca/{query_formatada}"

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
        "Accept-Language": "pt-BR,pt;q=0.9,en-US;q=0.8,en;q=0.7",
    }

    try:
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        html_base = response.text
    except requests.exceptions.RequestException as e:
        print(f"Erro ao acessar a página da Kabum: {e}")
        return []

    soup = BeautifulSoup(html_base, "lxml")
    
    # 1. Pega a tag com á página do Next.js
    script_tag = soup.find("script", id="__NEXT_DATA__")
    
    if not script_tag:
        print("Script __NEXT_DATA__ não encontrado na página.")
        return []

    try:
        # 2. Converte a string do script para um dicionário Python
        next_data = json.loads(script_tag.string)
        
        product_list_json = encontrar_produtos_no_json(next_data)

        # Salva o resultado limpo em um arquivo para você poder estudar!
        # with open("produtos_kabum.json", "w", encoding="utf-8") as f:
        #     json.dump(product_list_json, f, indent=4, ensure_ascii=False)

        # print("Arquivo salvo! Abra produtos_kabum.json")
        
        product_list = []
        
        # 4. Mapeia os dados limpos do JSON para o seu contrato Pydantic
        for product in product_list_json:
            try:
                code = product.get("code", "")
                title = product.get("name", "Título não encontrado")
                
                current_price = product.get("price", 0.00) 
                original_price = product.get("oldPrice", 0.00)
                pix_price = product.get("priceWithDiscount", 0.00)
                
                max_parcels = product.get("maxInstallment", "Nada")
                discount = product.get("discountPercentage", 0)
                
                stock = product.get("quantity", 0)
                rating = product.get("rating", 0)
                ratingCount = product.get("ratingCount", 0)
                available = product.get("available", False)
        
                image = product.get("image", "https://via.placeholder.com/150")
                
                # Monta o link do produto usando o código interno dele
                link = f"https://www.kabum.com.br/produto/{code}" if code else "https://www.kabum.com.br"
                
                seller = product.get("sellerName", "Não informado")
                manufacturer = product.get("manufacturer", {}).get("name", "Não informado")
                
                cupoum = None if not product.get("stamps", {}) else product.get("stamps", {}).get("title", "Nenhum")     
                
                shipping = product.get("flags", {}).get("isFreeShipping", False)        
                
                formatted_product = ProdutoPadrao(
                    title=title,
                    seller=seller,
                    manufacturer=manufacturer,
                    source=link,
                    current_price=current_price,
                    old_price=original_price,
                    pix_price=pix_price,
                    discount=discount,
                    max_parcels=max_parcels,
                    stock=stock,
                    rating=rating,
                    ratingCount=ratingCount,
                    available=available,
                    img_link=image,
                    cupoum=cupoum,
                    free_shipping=shipping
                )
                product_list.append(formatted_product)
            except Exception as e:
                print(f"Erro ao instanciar Pydantic para o item {product.get('code')}: {e}")
                continue
                
        return product_list

    except json.JSONDecodeError:
        print("Falha ao decodificar o JSON do __NEXT_DATA__.")
        return []