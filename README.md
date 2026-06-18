# GPUFlow Project 4 - Smart GPU Scheduler Optimizer

This project compares a naive GPU scheduler against a smart scheduler optimizer.

## Goal

Show how GPUFlow can improve GPU scheduling decisions by reducing job wait time and estimating cost savings.

## Stack

- Python
- Prometheus
- Grafana
- Docker
- AWS EC2 Ubuntu

## Scheduler Comparison

### Naive Scheduler

Uses simple first-come-first-serve job assignment.

### Smart Scheduler

Uses shortest-job-first logic to reduce average wait time.

## Metrics

- naive_queue_depth
- smart_queue_depth
- naive_gpu_utilization_percent
- smart_gpu_utilization_percent
- naive_average_wait_time_seconds
- smart_average_wait_time_seconds
- naive_idle_gpu_slots
- smart_idle_gpu_slots
- estimated_time_saved_seconds
- estimated_cost_savings_dollars
- jobs_submitted_total
- naive_jobs_completed_total
- smart_jobs_completed_total

## Business Value

GPUFlow demonstrates how smarter GPU scheduling can:

- Reduce job wait time
- Improve GPU utilization visibility
- Reduce idle GPU capacity
- Estimate infrastructure cost savings
- Help AI infrastructure teams make better scheduling decisions

## Project Progression

- Project 1: GPU monitoring foundation
- Project 2: GPU waste detector
- Project 3: GPU job queue simulator
- Project 4: Smart scheduler optimizer
