# Gato Climático

Aplicação web que combina a previsão atual de uma cidade com uma imagem de gato relacionada ao clima. Informe o nome da cidade para consultar as condições meteorológicas e receber uma foto temática — por exemplo, um gato de óculos para tempo limpo ou um gato com tema de inverno para neve.

Além da página web, o projeto disponibiliza uma API HTTP que retorna os dados em JSON ou XML.

## Funcionalidades

- Consulta clima atual por cidade, com temperatura em Celsius, condição, descrição e umidade.
- Escolha de uma categoria de busca de imagem de gato com base na condição meteorológica.
- Interface web em português com formulário, apresentação do resultado e mensagens de erro.
- Endpoint de API com suporte a JSON (padrão) e XML.
- Endpoint de status para verificar se o serviço está respondendo.

## Tecnologias e serviços

- **Python** — linguagem da aplicação.
- **Flask** — servidor web, rotas e renderização de templates.
- **Requests** — chamadas HTTP para serviços externos.
- **Jinja2** — templates HTML renderizados pelo Flask.
- **HTML5 e CSS3** — estrutura e estilos da interface.
- **Bootstrap 5.3** — componentes e layout responsivo.
- **OpenWeatherMap** — dados meteorológicos.
- **The Cat API** — imagens de gatos.
- **dicttoxml** — conversão de dicionários para XML.

## Estrutura do projeto

```text
.
└── app/
    ├── main.py
    ├── static/
    │   └── style.css
    └── templates/
        └── index.html
```

## Requisitos

- Python 3
- Chaves de acesso válidas para OpenWeatherMap e The Cat API

Instale as dependências:

```bash
pip install Flask requests dicttoxml
```

## Configuração e execução

1. Configure suas chaves de API para OpenWeatherMap e The Cat API no arquivo `app/main.py`.
2. Na raiz do projeto, inicie o servidor:

   ```bash
   python app/main.py
   ```

3. Abra `http://127.0.0.1:5000` no navegador.

O servidor é iniciado em modo de depuração pelo código atual. Use um servidor de aplicação adequado e desative o modo de depuração antes de publicar em produção.

> **Segurança:** não publique chaves de API no GitHub. Para um uso público, carregue-as de variáveis de ambiente ou de um mecanismo de configuração seguro.

## API

### Consultar clima e gato

```http
GET /api/v1/tempo?city=São Paulo
```

Por padrão, a resposta é JSON. Para solicitar XML:

```http
GET /api/v1/tempo?city=São Paulo&format=xml
```

A resposta inclui a localização, dados do clima, URL da imagem selecionada, categoria usada na busca e a origem dos dados. O parâmetro `city` é obrigatório; `format` aceita `json` ou `xml`.

### Verificar o status

```http
GET /api/v1/status
```

Retorna um objeto JSON indicando o status do serviço.

## Como o clima escolhe o gato

| Condição | Categoria de busca |
| --- | --- |
| Céu limpo (`Clear`) | `sunglasses` |
| Nublado (`Clouds`) | `sleepy` |
| Chuva ou garoa (`Rain`, `Drizzle`) | `wet` |
| Neve (`Snow`) | `winter` |
| Trovoada (`Thunderstorm`) | `scared` |
| Névoa, neblina ou bruma (`Mist`, `Fog`, `Haze`) | `cute` |
| Outras condições | `cute` |

## Observações

- A disponibilidade e os limites das consultas dependem das APIs externas e das respectivas chaves.
- A conversão para XML usa `dicttoxml`; confirme que o módulo está importado em `app/main.py` para habilitar esse formato.
