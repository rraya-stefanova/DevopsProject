# Redeploy the Tournament API

Run from the project root in Bash or WSL. Stop on errors. Keep the existing database and PVC.

## 1. 01   Confirm the cluster and credentials

Check that the node is Ready and all three Secrets exist. The namespace must already exist.

```bash
kubectl config use-context docker-desktop
kubectl config set-context --current --namespace=tournament-api-v1
kubectl get nodes
kubectl get secret db-admin db-api db-aggregator
```

## 2. 02   Apply the corrected manifest

Review image tags first. Applying v1.2.3 can revert a newer live version. A diff exit code of 1 means changes. The new memory limit restarts the single ClickHouse Pod, so expect a short interruption.

```bash
kubectl apply --dry-run=server -f tournament-k8s.yaml
kubectl diff -f tournament-k8s.yaml
kubectl apply -f tournament-k8s.yaml
```

## 3. 03   Check the database, setup and API

The workloads start concurrently. A completed setup Job stays complete. For a schema change, give the setup Job a new name and updated image, then use that name below.

```bash
kubectl rollout status statefulset/clickhouse --timeout=300s
kubectl wait --for=condition=complete job/tournament-setup-v123 --timeout=210s
kubectl rollout status deployment/tournament-api --timeout=180s
kubectl get pods,svc,pvc,cronjobs
```

## 4. 04   For Python changes, build and deploy a fresh API image

Skip this for YAML-only edits. The node must see the image. Save the tag in the Deployment YAML for future applies. If you changed shared SQL, update the CronJob image too. Leave completed Jobs alone.

```bash
TAG=dev-$(date -u +%Y%m%d%H%M%S)
docker build -t tournament-api:$TAG .
kubectl set image deployment/tournament-api api=tournament-api:$TAG
kubectl rollout status deployment/tournament-api --timeout=180s
```

## 5. 05   Verify through the Service

Keep the first command running. In another terminal run the two curl commands. Expect HTTP 200 on both. Open http://localhost:5000/docs to inspect the available routes.

```bash
kubectl port-forward service/tournament-api 5000:80
```

In a second terminal

```bash
curl -fsS http://localhost:5000/api/health
curl -fsS http://localhost:5000/api/ready
```

## Useful kubectl commands

Use the context and namespace from step 1. Choose the commands for the task at hand.

### Inspect current workloads

Watch for 1/1 Ready on the API and database, and Completed on the setup Pod. Ctrl+C ends the watch.

```bash
kubectl get pods,svc,jobs,cronjobs,pvc
kubectl get pods -w
kubectl get events --sort-by=.metadata.creationTimestamp
```

### Restart the API with its current image

Use after updating environment variables. A restart does not rebuild changed Python files.

```bash
kubectl rollout restart deployment/tournament-api
kubectl rollout status deployment/tournament-api --timeout=180s
```

### Diagnose a crash or failed readiness check

Use --previous after a container restart. For a specific Pod, replace POD_NAME with its actual name.

```bash
kubectl logs deployment/tournament-api --tail=60
kubectl logs deployment/tournament-api --previous
kubectl describe pod POD_NAME
kubectl logs job/tournament-setup-v123
kubectl logs clickhouse-0 --tail=60
```

### Run aggregation now

Scheduled daily at 12:00 UTC. Check for an active run first. A manual Job can overlap a scheduled run and writes to daily_statistics. Check for completion before reading the results.

```bash
kubectl get jobs
```

If no aggregation is running

```bash
JOB=aggregate-$(date +%s)
kubectl create job "$JOB" --from=cronjob/tournament-aggregate
kubectl wait --for=condition=complete "job/$JOB" --timeout=210s
kubectl logs "job/$JOB"
```

### Inspect ClickHouse from DBeaver

Keep this terminal open. Connect to localhost on port 18123 with database tournament. Repeat the command after the Pod is replaced.

```bash
kubectl port-forward pod/clickhouse-0 18123:8123
```

### Recover the previous API version

Inspect the history first. Undo affects the API Pod template only. Database changes persist. Align your YAML with the working version before applying it again.

```bash
kubectl rollout history deployment/tournament-api
```

To roll back after reviewing the history

```bash
kubectl rollout undo deployment/tournament-api
kubectl rollout status deployment/tournament-api --timeout=180s
```
