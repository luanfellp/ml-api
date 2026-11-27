.PHONY: train build cluster deploy metrics-server monitoring up down

train:
	python train.py

build: train
	docker build -t ml-api:0.2 .

cluster:
	kind create cluster --name ml --config kind-config.yaml

deploy:
	kind load docker-image ml-api:0.2 --name ml
	kubectl apply -f k8s/deployment.yaml -f k8s/service.yaml -f k8s/hpa.yaml

metrics-server:
	kubectl apply -f https://github.com/kubernetes-sigs/metrics-server/releases/latest/download/components.yaml
	kubectl patch -n kube-system deployment metrics-server --type=json -p '[{"op":"add","path":"/spec/template/spec/containers/0/args/-","value":"--kubelet-insecure-tls"}]'

monitoring:
	helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
	helm repo update
	helm upgrade --install monitoring prometheus-community/kube-prometheus-stack -n monitoring --create-namespace
	kubectl apply -f k8s/servicemonitor.yaml

up: build cluster deploy metrics-server

down:
	kind delete cluster --name ml
