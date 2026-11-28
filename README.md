# ml-api: modelo de ML como API no Kubernetes

Serviço de inferência que leva um modelo de machine learning (classificador Iris, scikit-learn) do notebook ao Kubernetes: API FastAPI em container, autoscaling por CPU e métricas no Prometheus e no Grafana.

Resolve o gargalo clássico de MLOps: o modelo treinado existe, mas ninguém consegue colocá-lo em produção de forma repetível, escalável e observável. O modelo aqui é simples de propósito. O foco é o caminho até a produção.

## Resultado

Teste de carga com `hey` (50 conexões simultâneas por 2 minutos) contra o `/predict`, rodando em um cluster kind local:

- Pico de cerca de **85 req/s**.
- O HPA escalou de **2 para 6 réplicas** em cerca de 1 minuto e voltou para 2 cerca de 5 minutos após o fim da carga (janela de estabilização padrão do HPA).
- **Nenhum erro 5xx** durante o teste.
- Latência p95 de cerca de **0,95 s**, valor aproximado: o instrumentador usa poucos buckets (0,1 s, 0,5 s e 1 s), então o p95 não passa de 1 s no gráfico.

Os números dependem da máquina em que o teste rodou e servem para mostrar o comportamento do autoscaling, não como benchmark.

![Dashboard do Grafana durante o teste de carga](docs/dashboard.png)

## Arquitetura

~~~
cliente --HTTP--> NodePort 30080 --> Service ml-api --> Pods ml-api (2 a 6, HPA a 50% de CPU)
                                                              |
                                                              | /metrics
                                      Prometheus <-- ServiceMonitor
                                          |
                                       Grafana
~~~

- `train.py` treina um Random Forest no Iris e salva o artefato (`model.joblib`) com os nomes das espécies.
- `app.py` carrega o artefato uma vez, na subida, e expõe `GET /health`, `POST /predict` (entrada validada com pydantic) e `GET /metrics`.
- O `Dockerfile` empacota a API e o modelo numa imagem `python:3.12-slim` que roda como usuário sem privilégios.
- `k8s/` tem o Deployment (probes de readiness e liveness, requests e limits), o Service NodePort, o HPA e o ServiceMonitor.
- O GitHub Actions treina o modelo, roda os testes e confere que a imagem constrói a cada push.

## Como rodar

Pré-requisitos: Docker, kind, kubectl, Helm, hey (para o teste de carga) e Python 3.12.

~~~bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt
make up
make monitoring
~~~

A API responde em `http://localhost:8080`. Para testar a predição:

~~~bash
curl -s -X POST localhost:8080/predict \
  -H "Content-Type: application/json" \
  -d '{"sepal_length":5.1,"sepal_width":3.5,"petal_length":1.4,"petal_width":0.2}'
~~~

Testes: `pytest -v`.

**Dashboard.** Abra o Grafana com um port-forward e importe `grafana/ml-api-dashboard.json` (Dashboards, New, Import). O arquivo assume o data source Prometheus padrão do kube-prometheus-stack.

~~~bash
kubectl port-forward -n monitoring svc/monitoring-grafana 3001:80
kubectl get secret -n monitoring monitoring-grafana -o jsonpath="{.data.admin-password}" | base64 -d; echo
~~~

O usuário é `admin` e a senha é a impressa pelo segundo comando.

**Teste de carga:**

~~~bash
hey -z 2m -c 50 -m POST \
  -H "Content-Type: application/json" \
  -d '{"sepal_length":5.1,"sepal_width":3.5,"petal_length":1.4,"petal_width":0.2}' \
  http://localhost:8080/predict
~~~

Para desmontar tudo: `make down`.

## Decisões e trade-offs

- **Modelo dentro da imagem.** Imagem e modelo andam juntos, o que deixa o deploy reproduzível e sem dependência externa em execução. O custo é um novo build a cada modelo novo.
- **Mesma versão do scikit-learn no treino e na API.** Um modelo serializado com `joblib` pode quebrar ou mudar de comportamento com outra versão da biblioteca, então o `requirements.txt` fixa a versão.
- **Modelo carregado uma vez e readiness probe no `/health`.** O pod só recebe tráfego depois de carregar o modelo, e o modelo não é recarregado a cada requisição.
- **HPA a 50% do request de CPU (100m).** Dá margem para absorver o pico enquanto novos pods sobem. Os valores foram escolhidos para o teste caber numa máquina local e não foram calibrados com tráfego real.
- **NodePort com mapeamento de porta no kind, em vez de `kubectl port-forward`.** O port-forward liga a um único pod, então a carga não seria distribuída entre as réplicas e o autoscaling não seria testado de verdade.
- **6 réplicas não bastaram.** Com a carga do teste, a CPU ficou acima do alvo mesmo no teto do HPA, e cada pod roda um único worker do uvicorn. Mais workers por pod, mais réplicas ou mais CPU mudariam o resultado.

O que mudaria em produção: registry de imagens, modelo versionado fora do Git (registry de modelos ou bucket), workers e limites ajustados com teste de carga real, Ingress com TLS, alertas e buckets de latência mais finos.

## Próximos passos

CI/CD de modelo (treinar, validar, versionar e promover) e monitoramento de drift.
