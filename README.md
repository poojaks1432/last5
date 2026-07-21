# Operating Systems & Concurrency Assignment

## Task 1: Scheduling Simulator Documentation

### Tie-Breaking and Ordering Rules
* **Priority Convention:** Higher numeric value indicates higher scheduling priority.
* **Equal Arrival Times:** Ties in arrival times are broken based on the order of appearance in the input dataset (Process ID definition order).
* **SJF Tie-Breaking:** If two ready processes share identical burst times, ties are resolved using arrival time first, followed by Process ID definition order.
* **Round Robin Preemption:** When a process completes its time quantum and is preempted, any new processes arriving exactly at or during that quantum completion time are enqueued into the ready queue **before** the preempted process is re-enqueued at the back.

---

## Task 2: Priority Scheduling with Aging

### Priority Convention
* **Convention:** Higher numeric priority value = Higher scheduling priority.

### Starvation Scenario (Without Aging)
* **Target Process:** $P_1$ (Initial Priority = 1, Arrival Time = 0, Burst Time = 5).
* **Continuing Arrivals Assumption:** Higher-priority processes ($P_2, P_3, P_4, \dots$) with Priority = 5 and Burst Time = 2 continually arrive every 2 time units ($t = 0, 2, 4, 6, 8, \dots$).
* **Outcome Without Aging:** Because the CPU scheduler always picks the process with the highest numeric priority (Priority 5), $P_1$ (Priority 1) remains indefinitely queued in the ready state and suffers **indefinite starvation**.

### Aging Solution
* **Aging Rule:** Increment a waiting process's priority by $+1$ for every **2 time units** spent waiting in the ready queue.

#### Priority Values Over Time Trace Table

| Time ($t$) | Active Process Running | Ready Queue Processes & Current Priorities | Action / Events Occurring |
| :--- | :--- | :--- | :--- |
| **0** | $P_2$ (Prio 5, Burst 2) | $P_1$ (Prio 1) | $P_1$ and $P_2$ arrive. $P_2$ runs. |
| **2** | $P_3$ (Prio 5, Burst 2) | $P_1$ (Prio **2**) | $P_2$ finishes. $P_3$ arrives. $P_1$ aged $+1$ (waited 2 units). |
| **4** | $P_4$ (Prio 5, Burst 2) | $P_1$ (Prio **3**) | $P_3$ finishes. $P_4$ arrives. $P_1$ aged $+1$ (waited 4 units total). |
| **6** | $P_5$ (Prio 5, Burst 2) | $P_1$ (Prio **4**) | $P_4$ finishes. $P_5$ arrives. $P_1$ aged $+1$ (waited 6 units total). |
| **8** | **$P_1$ (Prio 5, Burst 5)** | $P_6$ (Prio 5) | $P_5$ finishes. $P_1$ aged $+1$ to **5**. Tie broken by arrival order ($t=0$ vs $t=8$). **$P_1$ scheduled! Starvation resolved.** |

---

## Task 4: Deadlock Analysis (CampusConnect Backend)

### Scenario Setup
* **3 Processes:**
  * $P_1$: Grade Processing Service
  * $P_2$: Student Enrollment Service
  * $P_3$: Course Catalog Service
* **3 Resources:**
  * $R_1$: Database Connection Pool Lock
  * $R_2$: Redis Cache Lock
  * $R_3$: File System Storage Lock

### Satisfaction of the Four Deadlock Conditions
1. **Mutual Exclusion:** Each resource ($R_1, R_2, R_3$) is non-shareable and can be held by only one service process at any given time.
2. **Hold and Wait:** $P_1$ holds $R_1$ while waiting for $R_2$; $P_2$ holds $R_2$ while waiting for $R_3$; $P_3$ holds $R_3$ while waiting for $R_1$.
3. **No Preemption:** Held resources cannot be forcibly revoked from a service; each service must voluntarily release its lock after completing its transaction.
4. **Circular Wait:** A closed dependency loop exists where $P_1$ waits for $R_2$ (held by $P_2$), $P_2$ waits for $R_3$ (held by $P_3$), and $P_3$ waits for $R_1$ (held by $P_1$).

### Resource Allocation Graph (Directed Edge Text)
```text
R1 -> P1 (allocated)
R2 -> P2 (allocated)
R3 -> P3 (allocated)
P1 -> R2 (requested)
P2 -> R3 (requested)
P3 -> R1 (requested)
