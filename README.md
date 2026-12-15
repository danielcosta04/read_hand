# Hand_Scanner
15-dezembro-2026 - @dalpcosta
Leitor de mãos em tempo real pela webcam, feito em Python com OpenCV e MediaPipe.
Ele desenha o esqueleto da mão na tela e reconhece:

- **Alfabeto manual da Libras** (A a Z e Ç), inclusive as letras com movimento (H, J, K, X, Z e Ç);
- **Gestos simples**: Punho, Paz e Aberta.

Tudo roda no seu computador. Nenhuma imagem da câmera é enviada para a internet.

## Recursos

- Detecta até duas mãos ao mesmo tempo, com a imagem espelhada como numa selfie.
- Modo de treino: você grava cada letra com a sua própria mão, e o app aprende com isso.
- Funciona com a mão direita ou a esquerda usando as mesmas amostras.
- Procura a webcam sozinho e mostra uma janela de aviso se algo der errado.
- Pode ser empacotado como um `.exe` para Windows.

## Requisitos

- Windows 10 ou 11 com webcam
- [Python 3.12](https://www.python.org/downloads/windows/) (marque **Add python.exe to PATH** na instalação)
- Internet na primeira execução, para baixar o modelo de mãos do MediaPipe (`mao.task`)

## Instalação

1. Baixe ou clone o projeto:

   ```
   git clone https://github.com/danielcosta04/Hand_Scanner.git
   cd Hand_Scanner
   ```

2. Instale as dependências em um ambiente virtual (`.venv`):

   ```
   .\1_instalar.bat
   ```

## Como usar

```
.\2_abrir.bat
```

Também dá para abrir o `2_abrir.bat` com dois cliques no Explorador de Arquivos.

### Controles

| Tecla | O que faz |
| --- | --- |
| `TAB` | Troca o modo: **Libras**, **Treino** e **Gestos** |
| `ESC` | Fecha o app (fechar a janela no X também funciona) |
| Letra (`A`–`Z`) | No treino, grava a letra |
| `1` | No treino, grava o **Ç** |
| `Backspace` | No treino, apaga as amostras da última letra gravada |

### Treinando as letras

O app não vem com as letras prontas: cada pessoa treina com a própria mão.

1. Aperte `TAB` até aparecer **Modo TREINO**.
2. Tecle a letra e prepare o sinal durante a contagem de 2 segundos.
3. **Letras paradas:** mantenha o sinal e mova a mão levemente, variando ângulo e distância.
4. **Letras com movimento (H, J, K, X, Z, Ç):** faça o movimento uma vez, em até 1,5 segundo, quando aparecer "GRAVANDO". Repita umas 5 vezes.
5. Aperte `TAB` até o **Modo LIBRAS** e faça os sinais para ver a letra na tela.

As amostras ficam salvas em `gestos.json`, na pasta do app.

Para ver como cada letra é feita, consulte o [alfabeto manual em Libras do Toda Matéria](https://www.todamateria.com.br/alfabeto-em-libras-conheca-todas-as-letras-para-imprimir/) ou o quadro do material da Fiocruz listado em Créditos e fontes.

## Gerando o executável

```
.\3_criar_exe.bat
```

O programa é criado em `dist\DetectorDeMao.exe`. Mantenha `mao.task` e `gestos.json` na mesma pasta do `.exe`.

## Estrutura do projeto

```
Hand_Scanner/
├── mao.py              # código do app
├── requirements.txt    # dependências (mediapipe)
├── 1_instalar.bat      # cria o .venv e instala tudo
├── 2_abrir.bat         # abre o app
├── 3_criar_exe.bat     # gera o .exe
├── mao.task            # modelo de mãos (baixado automaticamente)
└── gestos.json         # suas letras treinadas (criado pelo treino)
```

## Limitações

- O reconhecimento depende do seu treino, da iluminação e do ângulo da câmera.
- Letras parecidas (como A, S e E, ou U, V e R) podem ser confundidas. Se isso acontecer, apague a letra com `Backspace` e grave de novo, destacando a diferença.
- O gesto "Paz" e os demais gestos simples funcionam melhor com a mão em pé.

## Solução de problemas

- **"Nao consegui abrir a webcam":** feche outros programas que usam a câmera (Teams, Zoom, app Câmera) e, em *Configurações > Privacidade e segurança > Câmera*, permita o acesso dos aplicativos de desktop.
- **"No module named cv2":** o Python errado foi usado. Rode pelo `2_abrir.bat` ou selecione o interpretador `.venv` no VS Code (*Ctrl+Shift+P > Python: Select Interpreter*).
- **Erro ao baixar o modelo:** confira a conexão com a internet e abra o app de novo.

## Tecnologias

- [Python](https://www.python.org/)
- [OpenCV](https://opencv.org/)
- [MediaPipe Hand Landmarker](https://ai.google.dev/edge/mediapipe/solutions/vision/hand_landmarker)

## Créditos e fontes

Este projeto **não usa imagens, vídeos ou bancos de dados de terceiros**: as letras são aprendidas a partir da sua própria mão, e o MediaPipe só fornece os pontos da mão.

Referências públicas sobre a Libras e o alfabeto manual:

- BRASIL. [Lei nº 10.436, de 24 de abril de 2002](https://www.planalto.gov.br/ccivil_03/leis/2002/l10436.htm): reconhece a Libras como meio legal de comunicação e expressão.
- BRASIL. [Decreto nº 5.626, de 22 de dezembro de 2005](https://www.planalto.gov.br/ccivil_03/_ato2004-2006/2005/decreto/d5626.htm): regulamenta a Lei nº 10.436.
- QUADROS, R. M.; KARNOPP, L. B. *Língua de sinais brasileira: estudos linguísticos*. Porto Alegre: Artmed, 2004. Trata o alfabeto manual como empréstimo linguístico do português.
- FELIPE (2007): fonte indicada para o quadro do alfabeto manual no material [Acessibilidade e os princípios do SUS (Fiocruz), módulo 6](https://mooc.campusvirtual.fiocruz.br/rea/acessibilidade-sus/downloads/modulo_6/Apostila-acessivel_mod6_parte3.pdf). Confira a referência completa nesse material antes de citá-la.
- Toda Matéria. [Alfabeto em LIBRAS: conheça todas as letras](https://www.todamateria.com.br/alfabeto-em-libras-conheca-todas-as-letras-para-imprimir/): explica que o alfabeto manual tem letras estáticas e letras com movimento.

A lista de letras com movimento usada pelo app (`MOVIMENTO`, no `mao.py`) pode ser editada conforme a sua referência.
