<div align="center"><img src="assets/logo.svg" alt="ARA 1 Pulse" width="500"><h1>ARA 1 · Pulse</h1><p><strong>Sua máquina, em foco.</strong><br>Um painel local para acompanhar o desempenho do computador em tempo real.</p><img src="https://img.shields.io/badge/Python-3.10%2B-9278e9?style=for-the-badge&logo=python"><img src="https://img.shields.io/badge/local-127.0.0.1-75d7b2?style=for-the-badge"><img src="https://img.shields.io/badge/refresh-2s-f0a875?style=for-the-badge"></div>

## Visão geral

![Prévia ilustrada do dashboard ARA 1 Pulse](assets/dashboard-preview.svg)

O **ARA 1** reúne CPU, memória, armazenamento, tráfego de rede e processos que mais consomem RAM em uma interface local. O gráfico acompanha as últimas 30 amostras da CPU, coletadas a cada dois segundos.

### Outros detalhes da interface

![Prévia ilustrada dos cartões de métricas](assets/cards-preview.svg)

## O painel em movimento

![GIF ilustrativo dos cartões de CPU, memória e disco em atualização](assets/metrics.gif)

![GIF ilustrativo do histórico de CPU e processos](assets/telemetry.gif)

## O que é medido

| Métrica | Como aparece |
| --- | --- |
| CPU | Uso total, uso por núcleo na API e quantidade de processadores lógicos |
| Memória | Percentual, memória usada e capacidade total |
| Disco | Ocupação da unidade principal |
| Rede | Taxas de download e upload calculadas a partir dos contadores de bytes |
| Processos | Oito processos com maior consumo de memória residente |
| Sistema | Nome da máquina, sistema operacional e tempo ligado |

## Instalação

Requer Python 3.10+ e a biblioteca `psutil`.

```bash
git clone https://github.com/allyxzs/ara1.git
cd ara1
python -m venv .venv
```

Ative o ambiente virtual no seu sistema e instale a dependência:

```bash
pip install -r requirements.txt
python monitor.py
```

O programa abre `http://127.0.0.1:8765` no navegador padrão. Para apenas iniciar o servidor, use `python monitor.py --no-open`. Para outra porta, use `python monitor.py --port 9000`.

## Como funciona

1. `monitor.py` inicia um servidor HTTP acessível apenas na interface local `127.0.0.1`.
2. A rota `/api/metrics` lê os contadores com `psutil` e retorna JSON.
3. `web/app.js` atualiza os valores a cada dois segundos e desenha a linha da CPU com SVG.
4. O histórico curto do gráfico fica só na aba aberta; favoritos e contas não são necessários.

O tráfego de rede mostra taxas estimadas pela diferença entre leituras consecutivas. A primeira leitura pode mostrar zero. Processos são ordenados por RAM, pois o consumo instantâneo de CPU por processo exigiria uma amostragem separada.

## Estrutura

```text
monitor.py        API e servidor local
requirements.txt  psutil
web/              dashboard HTML, CSS e JavaScript
assets/           logo, prévias e GIFs
```

## Privacidade e limites

O servidor escuta somente em `127.0.0.1`; as métricas não são enviadas a um serviço remoto. O painel mostra informações de processos acessíveis à conta que executa o programa. O valor de disco corresponde à unidade principal; máquinas com múltiplos discos ainda não têm visão por volume.

<div align="center"><sub>ARA 1 · Pulse · performance, sem ruído.</sub></div>
