import collections

# Dataset of 5 processes (Arrival Time, Burst Time)
PROCESSES = [
    {'id': 'P1', 'arrival': 0, 'burst': 3},
    {'id': 'P2', 'arrival': 1, 'burst': 6},
    {'id': 'P3', 'arrival': 2, 'burst': 4},
    {'id': 'P4', 'arrival': 4, 'burst': 5},
    {'id': 'P5', 'arrival': 6, 'burst': 2},
]

# -------------------------------------------------------------
# Ordering & Tie-Breaking Rules:
# 1. Arrival Time Tie: Order by appearance order in input list (Process ID order).
# 2. SJF Burst Time Tie: Order by earliest arrival time, then Process ID order.
# 3. Round Robin Preemption: Processes arriving during a quantum are enqueued 
#    BEFORE re-enqueueing the just-preempted process.
# -------------------------------------------------------------

def run_fcfs(processes):
    sorted_procs = sorted(processes, key=lambda x: (x['arrival'], x['id']))
    time = 0
    results = []
    for p in sorted_procs:
        if time < p['arrival']:
            time = p['arrival']
        start = time
        finish = start + p['burst']
        tat = finish - p['arrival']
        wt = start - p['arrival']
        time = finish
        results.append({
            'id': p['id'], 'arrival': p['arrival'], 'burst': p['burst'],
            'waiting': wt, 'turnaround': tat
        })
    return results

def run_sjf(processes):
    procs = [dict(p) for p in processes]
    time = 0
    completed = []
    results = []
    
    while len(completed) < len(procs):
        ready = [p for p in procs if p['arrival'] <= time and p['id'] not in completed]
        if not ready:
            time = min(p['arrival'] for p in procs if p['id'] not in completed)
            continue
            
        # Tie-break: burst time -> arrival time -> process ID
        ready.sort(key=lambda x: (x['burst'], x['arrival'], x['id']))
        p = ready[0]
        
        start = time
        finish = start + p['burst']
        tat = finish - p['arrival']
        wt = start - p['arrival']
        time = finish
        completed.append(p['id'])
        results.append({
            'id': p['id'], 'arrival': p['arrival'], 'burst': p['burst'],
            'waiting': wt, 'turnaround': tat
        })
    return results

def run_round_robin(processes, quantum=3):
    procs_dict = {p['id']: dict(p) for p in processes}
    for p in procs_dict.values():
        p['remaining'] = p['burst']
        p['finish'] = 0
        
    sorted_procs = sorted(processes, key=lambda x: (x['arrival'], x['id']))
    time = 0
    ready_queue = collections.deque()
    arrived_set = set()
    completed_count = 0
    n = len(processes)
    
    def check_arrivals(current_time):
        for p in sorted_procs:
            if p['arrival'] <= current_time and p['id'] not in arrived_set:
                ready_queue.append(p['id'])
                arrived_set.add(p['id'])

    check_arrivals(0)
    if not ready_queue and sorted_procs:
        time = sorted_procs[0]['arrival']
        check_arrivals(time)

    while completed_count < n:
        if not ready_queue:
            unprocessed = [p for p in sorted_procs if p['id'] not in arrived_set]
            if unprocessed:
                time = min(p['arrival'] for p in unprocessed)
                check_arrivals(time)
            continue
            
        curr_id = ready_queue.popleft()
        p = procs_dict[curr_id]
        
        exec_time = min(quantum, p['remaining'])
        time += exec_time
        p['remaining'] -= exec_time
        
        # Enqueue new arrivals BEFORE re-enqueueing the preempted process
        check_arrivals(time)
                
        if p['remaining'] > 0:
            ready_queue.append(curr_id)
        else:
            p['finish'] = time
            completed_count += 1

    results = []
    for p in processes:
        p_res = procs_dict[p['id']]
        tat = p_res['finish'] - p_res['arrival']
        wt = tat - p_res['burst']
        results.append({
            'id': p_res['id'], 'arrival': p_res['arrival'], 'burst': p_res['burst'],
            'waiting': wt, 'turnaround': tat
        })
    return results

def print_summary(algo_name, results):
    print(f"=== {algo_name} ===")
    print(f"{'Process':<10}{'Arrival':<10}{'Burst':<10}{'Waiting Time':<15}{'Turnaround Time':<15}")
    tot_wt, tot_tat = 0, 0
    for r in results:
        print(f"{r['id']:<10}{r['arrival']:<10}{r['burst']:<10}{r['waiting']:<15}{r['turnaround']:<15}")
        tot_wt += r['waiting']
        tot_tat += r['turnaround']
    avg_wt = tot_wt / len(results)
    avg_tat = tot_tat / len(results)
    print(f"Average Waiting Time    : {avg_wt:.2f}")
    print(f"Average Turnaround Time : {avg_tat:.2f}\n")

if __name__ == "__main__":
    print("================ TASK 1: SCHEDULING SIMULATOR ================\n")
    print_summary("First Come First Serve (FCFS)", run_fcfs(PROCESSES))
    print_summary("Shortest Job First (SJF Non-Preemptive)", run_sjf(PROCESSES))
    
    q_val = 3
    print_summary(f"Round Robin (RR, Quantum={q_val})", run_round_robin(PROCESSES, quantum=q_val))
