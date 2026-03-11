# Pruebas de carga GovFuel

Este directorio prepara pruebas para escenarios de alto volumen:

- 200,000 vehículos (dataset simulado)
- 5,000 estaciones
- miles de autorizaciones por minuto

## k6

```bash
k6 run loadtests/k6_authorization.js -e BASE_URL=http://localhost:8000 -e TOKEN=<jwt>
```

## Locust

```bash
locust -f loadtests/locustfile.py --host http://localhost:8000
```

## Métricas objetivo

- latencia de autorización
- latencia de transacción
- uso de PostgreSQL
- uso de Redis
- throughput y lag de Kafka
