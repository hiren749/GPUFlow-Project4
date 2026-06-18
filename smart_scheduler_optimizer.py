from prometheus_client import start_http_server, Gauge, Counter
import time
import random
from collections import deque

# -----------------------------
# Metrics
# -----------------------------
naive_queue_depth = Gauge("naive_queue_depth", "Jobs waiting in naive scheduler queue")
smart_queue_depth = Gauge("smart_queue_depth", "Jobs waiting in smart scheduler queue")

naive_gpu_utilization_percent = Gauge("naive_gpu_utilization_percent", "Naive scheduler GPU utilization percent")
smart_gpu_utilization_percent = Gauge("smart_gpu_utilization_percent", "Smart scheduler GPU utilization percent")

naive_average_wait_time_seconds = Gauge("naive_average_wait_time_seconds", "Naive scheduler average wait time")
smart_average_wait_time_seconds = Gauge("smart_average_wait_time_seconds", "Smart scheduler average wait time")

naive_idle_gpu_slots = Gauge("naive_idle_gpu_slots", "Naive scheduler idle GPU slots")
smart_idle_gpu_slots = Gauge("smart_idle_gpu_slots", "Smart scheduler idle GPU slots")

estimated_time_saved_seconds = Gauge("estimated_time_saved_seconds", "Estimated wait time saved by smart scheduler")
estimated_cost_savings_dollars = Gauge("estimated_cost_savings_dollars", "Estimated GPU cost savings from smarter scheduling")

jobs_submitted_total = Counter("jobs_submitted_total", "Total jobs submitted")
naive_jobs_completed_total = Counter("naive_jobs_completed_total", "Naive scheduler jobs completed")
smart_jobs_completed_total = Counter("smart_jobs_completed_total", "Smart scheduler jobs completed")

# -----------------------------
# Simulation settings
# -----------------------------
TOTAL_GPUS = 4
JOB_ARRIVAL_CHANCE = 0.80
GPU_COST_PER_HOUR = 3.06

# -----------------------------
# State
# -----------------------------
naive_gpus = [{"busy": False, "time_left": 0, "job_id": None} for _ in range(TOTAL_GPUS)]
smart_gpus = [{"busy": False, "time_left": 0, "job_id": None} for _ in range(TOTAL_GPUS)]

naive_queue = deque()
smart_queue = deque()

job_id_counter = 1
naive_wait_times = []
smart_wait_times = []

start_http_server(8200)

print("GPUFlow Project 4 Smart Scheduler Optimizer running on port 8200...")

while True:
    # -----------------------------
    # Create same job for both schedulers
    # -----------------------------
    if random.random() < JOB_ARRIVAL_CHANCE:
        job_duration = random.randint(10, 60)

        naive_job = {
            "job_id": job_id_counter,
            "duration": job_duration,
            "submitted_at": time.time()
        }

        smart_job = {
            "job_id": job_id_counter,
            "duration": job_duration,
            "submitted_at": time.time()
        }

        naive_queue.append(naive_job)
        smart_queue.append(smart_job)

        jobs_submitted_total.inc()

        print(f"New Job {job_id_counter} submitted | Duration: {job_duration}s")
        job_id_counter += 1

    # -----------------------------
    # Naive scheduler: FIFO
    # -----------------------------
    for gpu in naive_gpus:
        if not gpu["busy"] and naive_queue:
            job = naive_queue.popleft()
            wait_time = time.time() - job["submitted_at"]
            naive_wait_times.append(wait_time)

            gpu["busy"] = True
            gpu["time_left"] = job["duration"]
            gpu["job_id"] = job["job_id"]

    # -----------------------------
    # Smart scheduler: shortest job first
    # -----------------------------
    if smart_queue:
        sorted_jobs = sorted(list(smart_queue), key=lambda x: x["duration"])
        smart_queue = deque(sorted_jobs)

    for gpu in smart_gpus:
        if not gpu["busy"] and smart_queue:
            job = smart_queue.popleft()
            wait_time = time.time() - job["submitted_at"]
            smart_wait_times.append(wait_time)

            gpu["busy"] = True
            gpu["time_left"] = job["duration"]
            gpu["job_id"] = job["job_id"]

    # -----------------------------
    # Run naive GPUs
    # -----------------------------
    for gpu in naive_gpus:
        if gpu["busy"]:
            gpu["time_left"] -= 5

            if gpu["time_left"] <= 0:
                gpu["busy"] = False
                gpu["time_left"] = 0
                gpu["job_id"] = None
                naive_jobs_completed_total.inc()

    # -----------------------------
    # Run smart GPUs
    # -----------------------------
    for gpu in smart_gpus:
        if gpu["busy"]:
            gpu["time_left"] -= 5

            if gpu["time_left"] <= 0:
                gpu["busy"] = False
                gpu["time_left"] = 0
                gpu["job_id"] = None
                smart_jobs_completed_total.inc()

    # -----------------------------
    # Calculate metrics
    # -----------------------------
    naive_busy = sum(1 for gpu in naive_gpus if gpu["busy"])
    smart_busy = sum(1 for gpu in smart_gpus if gpu["busy"])

    naive_idle = TOTAL_GPUS - naive_busy
    smart_idle = TOTAL_GPUS - smart_busy

    naive_util = (naive_busy / TOTAL_GPUS) * 100
    smart_util = (smart_busy / TOTAL_GPUS) * 100

    naive_avg_wait = sum(naive_wait_times) / len(naive_wait_times) if naive_wait_times else 0
    smart_avg_wait = sum(smart_wait_times) / len(smart_wait_times) if smart_wait_times else 0

    time_saved = max(0, naive_avg_wait - smart_avg_wait)
    cost_savings = (time_saved / 3600) * GPU_COST_PER_HOUR * TOTAL_GPUS

    # -----------------------------
    # Update Prometheus metrics
    # -----------------------------
    naive_queue_depth.set(len(naive_queue))
    smart_queue_depth.set(len(smart_queue))

    naive_gpu_utilization_percent.set(round(naive_util, 2))
    smart_gpu_utilization_percent.set(round(smart_util, 2))

    naive_average_wait_time_seconds.set(round(naive_avg_wait, 2))
    smart_average_wait_time_seconds.set(round(smart_avg_wait, 2))

    naive_idle_gpu_slots.set(naive_idle)
    smart_idle_gpu_slots.set(smart_idle)

    estimated_time_saved_seconds.set(round(time_saved, 2))
    estimated_cost_savings_dollars.set(round(cost_savings, 4))

    print(
        f"Naive Queue: {len(naive_queue)} | "
        f"Smart Queue: {len(smart_queue)} | "
        f"Naive Wait: {round(naive_avg_wait, 2)}s | "
        f"Smart Wait: {round(smart_avg_wait, 2)}s | "
        f"Saved: {round(time_saved, 2)}s"
    )

    time.sleep(5)
