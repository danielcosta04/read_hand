"""Detector de mao: alfabeto em Libras e gestos (Punho, Paz, Aberta).
TAB troca o modo | ESC sai | no TREINO: tecle a letra (1 = C cedilha) e
BACKSPACE apaga as amostras da ultima letra gravada."""
import json
import os
import subprocess
import sys
import time
import urllib.request
from collections import Counter, deque

try:
    import cv2
    import mediapipe as mp
    import numpy as np
    from mediapipe.tasks.python import BaseOptions, vision
except ImportError:
    # Python errado (ex.: botao de rodar do VS Code): reabre com o do .venv
    AQUI = os.path.dirname(os.path.abspath(__file__))
    VENV = os.path.join(AQUI, ".venv", "Scripts", "python.exe")
    if (os.path.exists(VENV) and
            os.path.normcase(sys.executable) != os.path.normcase(VENV)):
        sys.exit(subprocess.call([VENV, os.path.abspath(__file__)]))
    sys.exit("Bibliotecas nao encontradas. Rode 1_instalar.bat na pasta " + AQUI)

URL_MODELO = ("https://storage.googleapis.com/mediapipe-models/hand_landmarker/"
              "hand_landmarker/float16/latest/hand_landmarker.task")
PASTA = os.path.dirname(sys.executable if getattr(sys, "frozen", False)
                        else os.path.abspath(__file__))
MODELO = os.path.join(PASTA, "mao.task")
DADOS = os.path.join(PASTA, "gestos.json")

PONTAS = (8, 12, 16, 20)
MOVIMENTO = "HJKXZÇ"        # letras com movimento; edite se precisar
DURACAO = 1.5               # segundos de um sinal com movimento
LIMITE_PARADO = 0.18        # menor = mais exigente
LIMITE_MOVIMENTO = 0.50
VERDE, BRANCO, PRETO = (150, 220, 80), (255, 255, 255), (0, 0, 0)
JANELA = "Mao - TAB troca o modo, ESC sai"
MODOS = ["LIBRAS", "TREINO", "GESTOS"]


def forma(p, esquerda):
    """Formato da mao, independente de posicao e distancia da camera."""
    f = p - p[0]
    f /= np.linalg.norm(f, axis=1).max() or 1
    if esquerda:
        f[:, 0] *= -1       # espelha: as duas maos usam as mesmas amostras
    return f.ravel()


def sequencia(quadros):
    """Transforma [(tempo, forma, pontos)] em 16 passos: forma + trajeto."""
    idx = np.linspace(0, len(quadros) - 1, 16).round().astype(int)
    tam = np.median([np.linalg.norm(q[2][9] - q[2][0]) for q in quadros]) or 1
    inicio = quadros[0][2][0]
    return np.array([np.concatenate(
        [quadros[i][1], ((quadros[i][2][[0, 8, 12, 20], :2] - inicio[:2]) / tam).ravel()])
        for i in idx])


def movimento(s):
    t = s[:, 63:].reshape(len(s), 4, 2)
    return np.linalg.norm(t - t[0], axis=2).max()


def dtw(a, b):
    """Compara duas sequencias tolerando velocidades diferentes."""
    d = a[:, None, :] - b[None, :, :]
    custo = (np.linalg.norm(d[..., :63].reshape(16, 16, 21, 3), axis=3).mean(2)
             + np.linalg.norm(d[..., 63:].reshape(16, 16, 4, 2), axis=3).mean(2))
    m = np.full((17, 17), np.inf)
    m[0, 0] = 0
    for i in range(16):
        for j in range(16):
            m[i + 1, j + 1] = custo[i, j] + min(m[i, j], m[i, j + 1], m[i + 1, j])
    return m[16, 16] / 16


def letra_parada(f, dados):
    melhor, nota = "", LIMITE_PARADO
    for letra, amostras in dados.items():
        if letra in MOVIMENTO:
            continue
        d = np.linalg.norm((np.array(amostras) - f).reshape(-1, 21, 3), axis=2).mean(1)
        media = np.sort(d)[:3].mean()
        if media < nota:
            melhor, nota = letra, media
    return melhor


def letra_com_movimento(s, dados):
    melhor, nota = "", LIMITE_MOVIMENTO
    for letra in MOVIMENTO:
        for amostra in dados.get(letra, []):
            d = dtw(s, np.array(amostra))
            if d < nota:
                melhor, nota = letra, d
    return melhor


def nome_do_gesto(p):
    cima = [p[i][1] < p[i - 2][1] for i in PONTAS]
    if not any(cima):
        return "Punho"
    if cima == [True, True, False, False]:
        return "Paz"
    return "Aberta" if all(cima) else ""


def escrever(img, texto, y, escala=0.7):
    cv2.putText(img, texto, (10, y), cv2.FONT_HERSHEY_SIMPLEX, escala, PRETO, 4)
    cv2.putText(img, texto, (10, y), cv2.FONT_HERSHEY_SIMPLEX, escala, BRANCO, 1)


def desenhar(img, p):
    pts = [(int(x), int(y)) for x, y, _ in p]
    for c in vision.HandLandmarksConnections.HAND_CONNECTIONS:
        cv2.line(img, pts[c.start], pts[c.end], VERDE, 3)
    for pt in pts:
        cv2.circle(img, pt, 5, BRANCO, -1)


def carregar():
    if not os.path.exists(DADOS):
        return {}
    with open(DADOS, encoding="utf-8") as a:
        return json.load(a)


def salvar(dados):
    with open(DADOS + ".tmp", "w", encoding="utf-8") as a:
        json.dump(dados, a)
    os.replace(DADOS + ".tmp", DADOS)


def abrir_camera():
    for driver in (cv2.CAP_ANY, cv2.CAP_DSHOW, cv2.CAP_MSMF):
        for numero in range(4):
            camera = cv2.VideoCapture(numero, driver)
            if camera.isOpened() and camera.read()[0]:
                return camera
            camera.release()
    raise RuntimeError("Nao consegui abrir a webcam. Feche outros apps que "
                       "usam a camera e confira a permissao do Windows.")


def main():
    if not os.path.exists(MODELO):
        print("Baixando o modelo (so na primeira vez)...")
        urllib.request.urlretrieve(URL_MODELO, MODELO + ".tmp")
        os.replace(MODELO + ".tmp", MODELO)
    with open(MODELO, "rb") as a:
        opcoes = vision.HandLandmarkerOptions(
            base_options=BaseOptions(model_asset_buffer=a.read()), num_hands=2)
    camera = abrir_camera()
    dados, modo = carregar(), 0
    recentes, votos = deque(), deque(maxlen=8)
    gravando, ultima, fixa, ate = None, "", "", 0

    with vision.HandLandmarker.create_from_options(opcoes) as modelo:
        while True:
            ok, img = camera.read()
            if not ok:
                break
            img = cv2.flip(img, 1)
            alt, larg = img.shape[:2]
            foto = mp.Image(image_format=mp.ImageFormat.SRGB,
                            data=cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
            r = modelo.detect(foto)
            maos = [np.array([(q.x * larg, q.y * alt, q.z * larg) for q in m])
                    for m in r.hand_landmarks]
            for p in maos:
                desenhar(img, p)
            agora = time.time()
            atual = None
            if maos:
                f = forma(maos[0], r.handedness[0][0].category_name == "Left")
                atual = (agora, f, maos[0])
                recentes.append(atual)
            else:
                recentes.clear()
                votos.clear()
            while recentes and agora - recentes[0][0] > DURACAO:
                recentes.popleft()

            if modo == 2:
                for p in maos:
                    x, y = int(p[12][0]), max(int(p[12][1]) - 20, 30)
                    cv2.putText(img, nome_do_gesto(p), (x - 40, y),
                                cv2.FONT_HERSHEY_SIMPLEX, 1, VERDE, 2)
            elif modo == 0:
                texto = ""
                if atual and len(recentes) > 7:
                    s = sequencia(list(recentes))
                    curto = [q for q in recentes if agora - q[0] < 0.5]
                    parado = len(curto) > 1 and movimento(sequencia(curto)) < 0.25
                    cheio = agora - recentes[0][0] > DURACAO * 0.85
                    if cheio and movimento(s) > 0.5 and agora > ate:
                        achou = letra_com_movimento(s, dados)
                        if achou:
                            fixa, ate = achou, agora + 1.5
                            recentes.clear()
                    votos.append(letra_parada(atual[1], dados) if parado else "")
                    comum, n = Counter(votos).most_common(1)[0]
                    texto = comum if n >= 5 else ""
                if agora < ate:
                    texto = fixa
                if texto:
                    escrever(img, "C cedilha" if texto == "Ç" else texto, 110, 2)
                if not dados:
                    escrever(img, "Sem letras ainda: aperte TAB para treinar", 60)
            elif gravando:
                letra, inicio, quadros = gravando
                nome = "C cedilha" if letra == "Ç" else letra
                if agora < inicio:
                    escrever(img, f"Prepare {nome}: {inicio - agora:.0f}", 70)
                else:
                    escrever(img, f"GRAVANDO {nome}", 70)
                    if atual:
                        quadros.append(atual)
                    movel = letra in MOVIMENTO
                    if (agora - inicio >= DURACAO) if movel else (len(quadros) >= 30):
                        if len(quadros) > 7:
                            novas = ([sequencia(quadros).tolist()] if movel
                                     else [q[1].tolist() for q in quadros])
                            limite = 10 if movel else 90
                            dados[letra] = (dados.get(letra, []) + novas)[-limite:]
                            salvar(dados)
                            ultima = letra
                        gravando = None
            else:
                escrever(img, "Tecle a letra para gravar (1 = C cedilha)", 70)
                prontas = "".join(sorted(dados)).replace("Ç", " +cedilha")
                escrever(img, "Gravadas: " + prontas, 100)

            escrever(img, "Modo " + MODOS[modo], 30)
            cv2.imshow(JANELA, img)
            tecla = cv2.waitKey(1) & 0xFF
            if tecla == 27 or cv2.getWindowProperty(JANELA, cv2.WND_PROP_VISIBLE) < 1:
                break
            if tecla == 9:
                modo, gravando, ate = (modo + 1) % 3, None, 0
                votos.clear()
            elif modo == 1 and not gravando:
                c = "Ç" if tecla in (ord("1"), 231, 199) else chr(tecla).upper()
                if tecla == 8 and ultima:
                    dados.pop(ultima, None)
                    salvar(dados)
                elif "A" <= c <= "Z" or c == "Ç":
                    gravando = (c, time.time() + 2, [])

    camera.release()
    cv2.destroyAllWindows()


def avisar(texto):
    from tkinter import Tk, messagebox
    raiz = Tk()
    raiz.withdraw()
    messagebox.showerror("Detector de mao", texto)
    raiz.destroy()


if __name__ == "__main__":
    try:
        main()
    except Exception as erro:
        print(erro)
        avisar(str(erro))
