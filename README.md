# Conecta Raízes

Projeto acadêmico desenvolvido para aproximar agricultores familiares e pessoas ou organizações interessadas em comprar seus produtos. A proposta está relacionada à **ODS 2 – Fome Zero e Agricultura Sustentável**, buscando facilitar a identificação de possíveis oportunidades entre ofertas e demandas.

O sistema permite cadastrar usuários, registrar produtos disponíveis, informar necessidades de compra e enviar solicitações de contato. A recomendação de compatibilidade utiliza o algoritmo KNN.

## Tecnologias utilizadas

- **Python:** linguagem utilizada no desenvolvimento.
- **Streamlit:** criação da interface web.
- **JSON:** armazenamento dos cadastros e dos exemplos de treinamento.
- **Scikit-learn:** implementação do algoritmo KNN.
- **GitHub:** armazenamento do código-fonte e integração com o Streamlit Community Cloud.

## Funcionalidades

- Cadastro de usuários como agricultores ou compradores.
- Cadastro de ofertas de produtos.
- Cadastro de demandas de compra.
- Consulta de oportunidades recomendadas pelo sistema.
- Envio de solicitações de contato.
- Aceite ou recusa das solicitações recebidas.
- Exibição dos dados de contato após o aceite.
- Janelas flutuantes para confirmar o pedido de contato, aceitar um pedido e excluir ofertas ou demandas.
- Exclusão de ofertas e demandas pelo próprio usuário (pedidos pendentes ligados a elas são cancelados).

Os dois tipos de usuário podem cadastrar ofertas e demandas.

## Organização dos arquivos

```text
Conecta_Raizes/
├── aplicativo.py
├── interface.py
├── servicos.py
├── armazenamento.py
├── inteligencia_artificial.py
├── requirements.txt
├── README.md
├── .streamlit/
│   └── config.toml
├── imagens/
│   ├── logo.png
│   ├── agricultor.jpg
│   └── tomates.jpg
└── dados/
    ├── dados.json
    └── treinamento.json
```

- `aplicativo.py`: inicia a aplicação e organiza a navegação.
- `interface.py`: contém as telas e os elementos apresentados ao usuário.
- `servicos.py`: reúne operações de cadastro e solicitações de contato.
- `armazenamento.py`: carrega e grava os dados em JSON.
- `inteligencia_artificial.py`: prepara as características e executa a classificação com KNN.
- `imagens/`: logo e fotos da identidade visual (precisam ser enviadas ao GitHub junto com o código).
- `.streamlit/config.toml`: fixa o tema claro nas cores do projeto.
- `dados/dados.json`: arquivo utilizado para armazenar usuários, ofertas, demandas e solicitações.
- `dados/treinamento.json`: exemplos sintéticos utilizados no treinamento do KNN.
- `requirements.txt`: bibliotecas necessárias para executar a aplicação.

## Executar localmente

É necessário ter Python instalado.

1. Baixe ou clone este repositório.
2. Abra o terminal na pasta do projeto.
3. (Opcional, mas recomendado) Crie um ambiente virtual:

   ```bash
   python -m venv .venv
   ```

4. Ative o ambiente virtual.

   **Windows:**

   ```powershell
   .venv\Scripts\Activate.ps1
   ```

   **Linux ou macOS:**

   ```bash
   source .venv/bin/activate
   ```

5. Instale as dependências:

   ```bash
   pip install -r requirements.txt
   ```

6. Inicie o sistema:

   ```bash
   streamlit run aplicativo.py
   ```

O Streamlit abrirá a aplicação no navegador. Caso isso não aconteça automaticamente, o terminal mostrará o endereço local para acesso.

## Publicar no Streamlit Community Cloud

1. Crie um repositório no GitHub e envie para ele os arquivos e pastas que estão dentro de `Conecta_Raizes`.
2. Confirme que `aplicativo.py`, `requirements.txt` e a pasta `dados` estão na raiz do repositório.
3. Acesse [Streamlit Community Cloud](https://share.streamlit.io/) e entre com sua conta.
4. Escolha a opção para criar uma aplicação.
5. Selecione o repositório, a branch utilizada (normalmente `main`) e informe `aplicativo.py` como arquivo principal.
6. Inicie a publicação.

O Streamlit Community Cloud instalará as bibliotecas listadas em `requirements.txt` e executará o arquivo principal.

## Como funciona a recomendação com KNN

O projeto utiliza o **KNN (K-Nearest Neighbors)**, um algoritmo de aprendizado de máquina supervisionado. Ele recebe exemplos que já possuem uma classificação e compara esses exemplos com uma nova combinação de oferta e demanda.

Para fazer a comparação, cada combinação é representada por quatro características numéricas, com valores 0 ou 1:

| Característica | Valor 0 | Valor 1 |
|---|---|---|
| Produto | Os nomes dos produtos são diferentes | Os nomes são iguais |
| Quantidade | A oferta não atende à quantidade solicitada | A oferta atende à quantidade solicitada |
| Preço | O preço da oferta supera o limite informado | O preço está dentro do limite ou não foi definido um limite |
| Município | Os municípios são diferentes | Os municípios são iguais |

O KNN utiliza **K = 3**, ou seja, considera os três exemplos mais próximos. A distância euclidiana é utilizada para comparar as características, e os exemplos mais próximos recebem maior influência na classificação.

O resultado é binário: **Compatível** ou **Não compatível**. A aplicação apresenta as combinações classificadas como compatíveis na tela de oportunidades.

### Sobre os dados de treinamento

O arquivo `dados/treinamento.json` contém 16 exemplos sintéticos, criados para fins acadêmicos. Eles representam todas as combinações possíveis das quatro características binárias.

Para montar essa base didática, foi adotada a seguinte regra de classificação: uma combinação é marcada como compatível quando produto, quantidade e preço são compatíveis. O município também é considerado pelo KNN, mas a diferença entre municípios, isoladamente, não torna uma combinação incompatível.

Esses exemplos não foram coletados de negociações reais. Como as classes foram definidas previamente por uma regra didática, a base permite demonstrar o funcionamento do KNN, mas não comprova a precisão do sistema em situações reais. Os resultados devem ser entendidos como recomendações experimentais.

## Armazenamento e limitações

Os dados dos usuários, ofertas, demandas e solicitações são gravados em `dados/dados.json`. O treinamento é lido de `dados/treinamento.json`.

**Importante sobre a hospedagem:** o armazenamento local de uma aplicação no Streamlit Community Cloud não deve ser considerado permanente. Reinicializações, republicações ou substituições do ambiente podem fazer com que alterações feitas durante o uso sejam perdidas. O arquivo JSON incluído no repositório serve como estado inicial da aplicação. Para esta versão acadêmica, recomenda-se utilizar dados de demonstração e manter cópias locais dos arquivos importantes.

Outras limitações desta versão:

- Não possui autenticação por senha.
- A troca de usuário é utilizada para simular diferentes participantes durante a demonstração.
- A comparação dos nomes dos produtos é simples: os textos precisam ser iguais após a conversão para letras minúsculas e a remoção de espaços extras.
- Não possui pagamentos, entregas, logística ou integração com serviços externos.
- As recomendações não substituem a confirmação entre agricultor e comprador.

## Sugestão de roteiro para demonstração

1. Cadastrar um usuário do tipo agricultor e outro do tipo comprador.
2. Registrar uma oferta e uma demanda com o mesmo produto.
3. Mostrar a tela de oportunidades e explicar as quatro características analisadas.
4. Explicar que o KNN compara a combinação com os três exemplos mais próximos da base de treinamento.
5. Enviar uma solicitação de contato.
6. Alternar para o usuário que recebeu a solicitação e aceitá-la.
7. Mostrar que os dados de contato ficam disponíveis após o aceite.

---

**Projeto acadêmico – Conecta Raízes**
