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
