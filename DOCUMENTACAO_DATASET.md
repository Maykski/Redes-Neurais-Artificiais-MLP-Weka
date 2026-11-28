# Dataset de símbolos de UI — versão 14×14

Documentação do dataset usado no trabalho de MLP com Weka (Disciplina de Inteligência Artificial, Prof. Denilson Rodrigues da Silva).

## 1. O que mudou em relação à versão anterior

| Item | Versão anterior | Versão atual |
|---|---|---|
| Dimensão da matriz | 12×12 | 14×14 |
| Atributos numéricos | 144 | 196 |
| Classes | 12 | 12 |
| Registros | 240 | 504 |
| Registros por classe | 20 | 42 |
| Posições de deslocamento por símbolo | 3 (além da original) | 5 (além da original) |
| Cópias com ruído por posição | 4 (2 apagar + 2 acender) | 6 (3 apagar + 3 acender) |
| Pixels alterados por cópia com ruído | 1 | 3 |

## 2. Escolha da dimensão 14×14 e como o desenho foi colocado na grade

O enunciado sugere desenhos de 10×10, com a possibilidade de usar dimensões maiores. Escolhemos 14×14 para ter mais resolução que a versão 12×12 (196 atributos em vez de 144), mas com um cuidado no posicionamento dos desenhos.

Ampliar o modelo 10×10 diretamente para 14×14 faz o desenho ocupar a grade inteira. Nessa situação, quase não há espaço para os deslocamentos previstos no enunciado: o símbolo "play", por exemplo, tinha apenas 3 deslocamentos válidos (de um total de 8 possíveis). Isso restringiria a variabilidade espacial da base e não atenderia ao requisito de deslocamentos.

Por isso, o desenho é ampliado para 12×12 por vizinho mais próximo (mesma proporção usada na versão anterior) e centralizado na grade 14×14, com uma borda de fundo de 1 pixel em cada lado. Com essa borda, todos os 12 símbolos aceitam os 8 deslocamentos de uma célula (horizontal, vertical e diagonal).

Limitação desta escolha: a parte útil do desenho continua com resolução 12×12; a borda de 14×14 serve para acomodar os deslocamentos. Uma alternativa, que aproveitaria de fato toda a resolução 14×14, seria desenhar cada símbolo diretamente nessa grade, respeitando uma margem de segurança. Não fizemos isso para manter os 12 símbolos fiéis ao modelo de referência do enunciado.

## 3. Como as instâncias são geradas

Para cada um dos 12 símbolos, o gerador (`gerar_matriz.py`) faz:

1. **Posição original**: o desenho centralizado, sem alteração.
2. **Deslocamentos**: 5 posições escolhidas aleatoriamente entre os 8 deslocamentos de uma célula. Em cada uma, o desenho inteiro é movido, sem cortar nenhum pixel.
3. **Ruído**: em cada posição (original ou deslocada), são geradas:
   - 1 cópia limpa;
   - 3 cópias com ruído de **apagamento**: 3 pixels do símbolo (1) são trocados por fundo (-1);
   - 3 cópias com ruído de **acendimento**: 3 pixels do fundo (-1) são trocados por símbolo (1).

Contas: 6 posições × (1 limpa + 3 com apagamento + 3 com acendimento) = **42 instâncias por símbolo**, e 42 × 12 = **504 registros**.

Os registros são embaralhados na seção `@data`. Com a semente fixa (`--semente 42`), a base é reproduzível exatamente.

## 4. Formato do arquivo

- `@relation ui_symbols_14x14`
- 196 atributos `pixel1` a `pixel196` (numéricos), na ordem da leitura da matriz: linha 1 da esquerda para a direita, depois linha 2, e assim por diante.
- Atributo classe `class` (última coluna) com os 12 nomes: play, pause, stop, record, seta_cima, seta_baixo, mais, menos, fechar, confirmar, menu, alto_falante.
- Valores somente 1 (símbolo) e -1 (fundo).

## 5. Verificação da base

- 504 registros, 42 por classe (conferido por contagem).
- 196 atributos de pixel e a classe no final.
- Nenhum valor diferente de 1 ou -1.
- Galeria visual gerada com `visualizar_matriz.py` (`matriz_visual.html`), que permite conferir cada registro de cada classe.

## 6. Arquivos entregues

| Arquivo | Conteúdo |
|---|---|
| `matriz.arff` | Base principal: 504 registros, 14×14, semente 42. Use no Weka. |
| `matriz_teste.arff` | Segunda amostra gerada com semente 7 (504 registros). Ver a limitação abaixo. |
| `modelos_limpos.arff` | 12 registros, um desenho limpo por classe, sem deslocamento e sem ruído. Útil para ilustrar os símbolos nos slides. |
| `matriz_visual.html` | Galeria visual offline da base principal. |
| `gerar_matriz.py` | Gerador da base. |
| `visualizar_matriz.py` | Gerador da galeria HTML. |

**Limitação importante:** todas as variações derivam dos 12 desenhos de referência. Por isso, `matriz_teste.arff` não é um conjunto de dados independente, e usá-lo como teste daria uma avaliação otimista. Para avaliar a generalização, use a validação do próprio Weka (Percentage split e Cross-validation) sobre `matriz.arff`. Essa limitação deve ser discutida na apresentação.

## 7. Experimentos no Weka

Os experimentos devem ser executados no Weka pelo grupo. Use a aba **Classify**, com o classificador `functions > MultilayerPerceptron`.

Parâmetros a variar e documentar:

- **hiddenLayers**: número e tamanho das camadas ocultas. Exemplos: `a` (automático: (196 + 12) / 2 = 104 neurônios), `10`, `30`, `50,20`, `100,50`.
- **learningRate** (padrão 0.3): testar pelo menos 3 valores, por exemplo 0.01, 0.1 e 0.5.
- **momentum** (padrão 0.2): testar pelo menos 3 valores, por exemplo 0.0, 0.2 e 0.9.
- **trainingTime** (épocas, padrão 500): testar pelo menos 2 valores, por exemplo 100 e 1000.

Métodos de validação obrigatórios:

- **Use training set**: treino e avaliação sobre a própria base.
- **Cross-validation**, 10 folds.
- **Percentage split**, 66% treino e 34% teste.

### Modelo de tabela para os resultados

| Config | Camadas ocultas | LR | Momentum | Épocas | Validação | Acerto (%) | Erro (%) | Tempo | Observações |
|---|---|---|---|---|---|---|---|---|---|
| 1 | | | | | Training set | | | | |
| 2 | | | | | Cross-validation 10 | | | | |
| 3 | | | | | Percentage split 66% | | | | |

Entregar também os logs (ou o modelo salvo) da melhor e da pior configuração, e a matriz de confusão do melhor modelo.

### Perguntas para a análise crítica

- Quais classes a rede mais confundiu? Por quê? (Pense nos símbolos com formas parecidas: por exemplo, "seta_cima" e "seta_baixo", "mais" e "fechar", "play" e "alto_falante".)
- Houve overfitting? Compare o acerto no Training set com o acerto em Cross-validation e Percentage split.
- Houve underfitting em alguma configuração (poucas camadas, poucas épocas, learning rate baixo)?
- Como a diferença entre os três métodos de validação influencia a confiança nos resultados?
- Quais foram os desafios encontrados (por exemplo, o ajuste da dimensão e dos deslocamentos)?
