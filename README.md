# ml-api: modelo de ML como API no Kubernetes

(2 frases: o que é o projeto e o problema que resolve. O notebook que
não chega à produção.)

## Resultado

(Os números reais do seu teste, em 3 ou 4 linhas.)

![dashboard](docs/dashboard.png)

## Arquitetura

(Um diagrama simples, ou 4 linhas: modelo, API, imagem Docker,
Kubernetes com HPA, Prometheus e Grafana.)

## Como rodar

Pré-requisitos: Docker, kind, kubectl, Helm e Python 3.12.

    python3 -m venv .venv && source .venv/bin/activate
    pip install -r requirements.txt -r requirements-dev.txt
    make up
    make monitoring

A API responde em `http://localhost:8080`. Para testar a predição:

    curl -s -X POST localhost:8080/predict \
      -H "Content-Type: application/json" \
      -d '{"sepal_length":5.1,"sepal_width":3.5,"petal_length":1.4,"petal_width":0.2}'

Para desmontar tudo: `make down`.



## Decisões e trade-offs

(Por que o modelo vai dentro da imagem, por que 50% de CPU no HPA,
o que ficaria diferente em produção.)

## Próximos passos

(CI/CD de modelo e monitoramento de drift.)
