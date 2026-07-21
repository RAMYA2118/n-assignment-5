# scheduler_sim.py

class Process:
    def __init__(self, pid, arrival_time, burst_time):
        self.pid = pid
        self.arrival_time = arrival_time
        self.burst_time = burst_time
        self.remaining_time = burst_time
        self.completion_time = 0
        self.turnaround_time = 0
        self.waiting_time = 0

def fcfs(processes_input):
    processes = [Process(p.pid, p.arrival_time, p.burst_time) for p in processes_input]
    # Tie-breaking: arrival_time -> definition order (pid)
    processes.sort(key=lambda x: (x.arrival_time, x.pid))
    
    current_time = 0
    for p in processes:
        if current_time < p.arrival_time:
            current_time = p.arrival_time
        current_time += p.burst_time
        p.completion_time = current_time
        p.turnaround_time = p.completion_time - p.arrival_time
        p.waiting_time = p.turnaround_time - p.burst_time

    return processes

def sjf_non_preemptive(processes_input):
    processes = [Process(p.pid, p.arrival_time, p.burst_time) for p in processes_input]
    completed = []
    current_time = 0
    ready_pool = processes.copy()

    while ready_pool:
        available = [p for p in ready_pool if p.arrival_time <= current_time]
        if not available:
            current_time = min(p.arrival_time for p in ready_pool)
            available = [p for p in ready_pool if p.arrival_time <= current_time]

        # Tie-breaking: burst_time -> arrival_time -> definition order (pid)
        available.sort(key=lambda x: (x.burst_time, x.arrival_time, x.pid))
        p = available[0]

        current_time += p.burst_time
        p.completion_time = current_time
        p.turnaround_time = p.completion_time - p.arrival_time
        p.waiting_time = p.turnaround_time - p.burst_time

        completed.append(p)
        ready_pool.remove(p)

    return completed

def round_robin(processes_input, time_quantum=2):
    processes = [Process(p.pid, p.arrival_time, p.burst_time) for p in processes_input]
    processes.sort(key=lambda x: (x.arrival_time, x.pid))

    current_time = 0
    ready_queue = []
    unvisited = processes.copy()
    completed = []

    arrived = [p for p in unvisited if p.arrival_time <= current_time]
    for p in arrived:
        ready_queue.append(p)
        unvisited.remove(p)

    while ready_queue or unvisited:
        if not ready_queue:
            current_time = min(p.arrival_time for p in unvisited)
            arrived = [p for p in unvisited if p.arrival_time <= current_time]
            for p in arrived:
                ready_queue.append(p)
                unvisited.remove(p)

        p = ready_queue.pop(0)
        exec_time = min(p.remaining_time, time_quantum)
        current_time += exec_time
        p.remaining_time -= exec_time

        # Check newly arrived processes before re-queuing preempted process
        arrived = [x for x in unvisited if x.arrival_time <= current_time]
        for x in arrived:
            ready_queue.append(x)
            unvisited.remove(x)

        if p.remaining_time > 0:
            ready_queue.append(p) # Back of ready queue
        else:
            p.completion_time = current_time
            p.turnaround_time = p.completion_time - p.arrival_time
            p.waiting_time = p.turnaround_time - p.burst_time
            completed.append(p)

    return completed

def print_results(algo_name, processes):
    processes.sort(key=lambda x: x.pid)
    print(f"=== {algo_name} ===")
    print("PID\tArrival\tBurst\tWaiting\tTurnaround")
    total_wt = 0
    total_tat = 0
    for p in processes:
        print(f"P{p.pid}\t{p.arrival_time}\t{p.burst_time}\t{p.waiting_time}\t{p.turnaround_time}")
        total_wt += p.waiting_time
        total_tat += p.turnaround_time
    print(f"Average Waiting Time: {total_wt / len(processes):.2f}")
    print(f"Average Turnaround Time: {total_tat / len(processes):.2f}\n")

if __name__ == "__main__":
    # 5-process dataset
    dataset = [
        Process(pid=1, arrival_time=0, burst_time=6),
        Process(pid=2, arrival_time=1, burst_time=3),
        Process(pid=3, arrival_time=2, burst_time=8),
        Process(pid=4, arrival_time=3, burst_time=2),
        Process(pid=5, arrival_time=4, burst_time=4)
    ]

    print_results("First Come First Serve (FCFS)", fcfs(dataset))
    print_results("Shortest Job First (SJF - Non-Preemptive)", sjf_non_preemptive(dataset))
    print_results("Round Robin (RR, Quantum=2)", round_robin(dataset, time_quantum=2))

    Task 2: Priority Scheduling with Aging TraceConvention: Higher numeric value = Higher scheduling priority.Continuing-Arrivals Assumption (Starvation Scenario): Low-priority process P5 (Priority 1) arrives at $t=0$. High-priority processes (Priority 10) continuously arrive at regular intervals ($t=0, 3, 6, 9, \dots$). Without aging, P5 is indefinitely starved because newly arriving higher-priority tasks continuously preempt the CPU.Aging Strategy: Increments waiting process priority by +1 for every 3 time units spent waiting in the ready queue.Aging Trace TableTime StepEvent / StateP1 PrioP2 PrioP3 PrioP4 PrioP5 Prio (Low)Scheduledt = 0P5 arrives; P1 (High prio) arrives10---1 (Starving)P1t = 3P2 arrives; P5 wait time = 3 (+1 aging)-10--2P2t = 6P3 arrives; P5 wait time = 6 (+1 aging)--10-3P3t = 9P4 arrives; P5 wait time = 9 (+1 aging)---104P4...Priority continuously increases until P5 executes----$\ge 11$P5

    # sync_demo.py
import threading

counter = 0

# 1. UNSYNCHRONIZED VERSION (Guaranteed collision on every step via Barrier)
def unsynced_worker(barrier):
    global counter
    for _ in range(100000):
        local_val = counter
        barrier.wait()  # Forces deterministic race condition
        counter = local_val + 1

def run_unsynced():
    global counter
    counter = 0
    barrier = threading.Barrier(2)
    t1 = threading.Thread(target=unsynced_worker, args=(barrier,))
    t2 = threading.Thread(target=unsynced_worker, args=(barrier,))
    t1.start()
    t2.start()
    t1.join()
    t2.join()
    print(f"[Unsynchronized] Final Counter: {counter} (Expected: 200000 -> INCORRECT)")

# 2. SYNCHRONIZED VERSION (Mutex Semaphore, Barrier Removed)
mutex = threading.Semaphore(1)

def synced_worker():
    global counter
    for _ in range(100000):
        mutex.acquire()
        counter += 1
        mutex.release()

def run_synced():
    global counter
    counter = 0
    t1 = threading.Thread(target=synced_worker)
    t2 = threading.Thread(target=synced_worker)
    t1.start()
    t2.start()
    t1.join()
    t2.join()
    print(f"[Synchronized]   Final Counter: {counter} (Expected: 200000 -> CORRECT)")

if __name__ == "__main__":
    run_unsynced()
    run_synced()

    # sync_demo.py
import threading

counter = 0

# 1. UNSYNCHRONIZED VERSION (Guaranteed collision on every step via Barrier)
def unsynced_worker(barrier):
    global counter
    for _ in range(100000):
        local_val = counter
        barrier.wait()  # Forces deterministic race condition
        counter = local_val + 1

def run_unsynced():
    global counter
    counter = 0
    barrier = threading.Barrier(2)
    t1 = threading.Thread(target=unsynced_worker, args=(barrier,))
    t2 = threading.Thread(target=unsynced_worker, args=(barrier,))
    t1.start()
    t2.start()
    t1.join()
    t2.join()
    print(f"[Unsynchronized] Final Counter: {counter} (Expected: 200000 -> INCORRECT)")

# 2. SYNCHRONIZED VERSION (Mutex Semaphore, Barrier Removed)
mutex = threading.Semaphore(1)

def synced_worker():
    global counter
    for _ in range(100000):
        mutex.acquire()
        counter += 1
        mutex.release()

def run_synced():
    global counter
    counter = 0
    t1 = threading.Thread(target=synced_worker)
    t2 = threading.Thread(target=synced_worker)
    t1.start()
    t2.start()
    t1.join()
    t2.join()
    print(f"[Synchronized]   Final Counter: {counter} (Expected: 200000 -> CORRECT)")

if __name__ == "__main__":
    run_unsynced()
    run_synced()
    

4. Deadlock Prevention & Edge RemovalSingle Edge Removed: Remove directed request edge P3 -> R1 (requested).Prevention Strategy: Impose Total Resource Ordering (Eliminates Circular Wait).How it Prevents Deadlock: Resources are assigned a strict global hierarchy: $R1 < R2 < R3$. Processes are required to acquire resources strictly in increasing order. P3 cannot request R1 while holding R3; it must release R3 or acquire R1 prior to R3, breaking the circular wait.Limitation: Restricts runtime execution concurrency and requires processes to know resource needs in advance, leading to inefficient resource utilization.
