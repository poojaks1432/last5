import threading

# Shared counter variable
shared_counter = 0

# -------------------------------------------------------------
# 1. UNSYNCHRONIZED VERSION (Guaranteed Deterministic Race Condition)
# -------------------------------------------------------------
def unsynchronized_worker(barrier, iterations):
    global shared_counter
    for _ in range(iterations):
        # Read shared counter into local register
        local_val = shared_counter
        # Wait at barrier to align both threads between read and write
        barrier.wait()
        # Write back stale increment (forces 1 lost increment per step)
        shared_counter = local_val + 1

def run_unsynchronized():
    global shared_counter
    shared_counter = 0
    iterations = 100
    barrier = threading.Barrier(2)
    
    t1 = threading.Thread(target=unsynchronized_worker, args=(barrier, iterations))
    t2 = threading.Thread(target=unsynchronized_worker, args=(barrier, iterations))
    
    t1.start()
    t2.start()
    t1.join()
    t2.join()
    
    expected = iterations * 2
    print(f"[Unsynchronized] Expected Count: {expected}, Actual Count: {shared_counter}")
    print(f"Status: DETERMINISTIC RACE CONDITION (Lost {expected - shared_counter} increments)\n")

# -------------------------------------------------------------
# 2. SYNCHRONIZED VERSION (Binary Semaphore - Barrier Removed)
# -------------------------------------------------------------
def synchronized_worker(semaphore, iterations):
    global shared_counter
    for _ in range(iterations):
        # Acquire binary semaphore (wait/P operation)
        semaphore.acquire()
        
        # Critical Section: Atomic Read-Modify-Write
        local_val = shared_counter
        shared_counter = local_val + 1
        
        # Release binary semaphore (signal/V operation)
        semaphore.release()

def run_synchronized():
    global shared_counter
    shared_counter = 0
    iterations = 100000
    binary_semaphore = threading.Semaphore(1)
    
    t1 = threading.Thread(target=synchronized_worker, args=(binary_semaphore, iterations))
    t2 = threading.Thread(target=synchronized_worker, args=(binary_semaphore, iterations))
    
    t1.start()
    t2.start()
    t1.join()
    t2.join()
    
    expected = iterations * 2
    print(f"[Synchronized]   Expected Count: {expected}, Actual Count: {shared_counter}")
    print(f"Status: SUCCESS (Mutual Exclusion Guaranteed)\n")

if __name__ == "__main__":
    print("================ TASK 3: SYNCHRONIZATION DEMO ================\n")
    run_unsynchronized()
    run_synchronized()
