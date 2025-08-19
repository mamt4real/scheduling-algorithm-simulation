# process_scheduler.py

import random
import copy
import tkinter as tk
from tkinter import ttk, messagebox
from typing import List, Dict, Optional, Tuple
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

# Set a random seed for reproducibility
random.seed(42)

# ==============================================================================
# 1. DATA STRUCTURES & PROCESS GENERATION
# ==============================================================================


class Process:
    """A class to represent a process with its attributes."""

    def __init__(self, pid: int, arrival_time: int, burst_time: int, priority: int):
        self.pid: int = pid
        self.arrival_time: int = arrival_time
        self.burst_time: int = burst_time
        self.priority: int = priority
        self.response_ratio: Optional[float] = None  # For HRRN scheduling

        # For scheduling
        self.remaining_time: int = burst_time
        self.start_time: int = -1
        self.completion_time: int = 0
        self.waiting_time: int = 0
        self.turnaround_time: int = 0
        self.response_time: int = 0

    def __repr__(self) -> str:
        return (
            f"Process(pid={self.pid}, arrival={self.arrival_time}, "
            f"burst={self.burst_time}, priority={self.priority})"
        )


def generate_processes(
    num_processes: int, arrival_times: Optional[List[int]] = None
) -> List[Process]:
    """
    Generates a list of processes with specified or random arrival times.
    Burst times and priorities are uniformly distributed between 101 and 200.
    """
    processes = []
    for i in range(num_processes):
        pid = i + 1
        burst_time = random.randint(101, 200)
        priority = random.randint(101, 200)

        if arrival_times and i < len(arrival_times):
            arrival = arrival_times[i]
        else:
            # Generate random arrival times if not provided
            arrival = random.randint(0, num_processes * 10)

        processes.append(Process(pid, arrival, burst_time, priority))
    return processes


# ==============================================================================
# 2. SCHEDULING ALGORITHMS
# ==============================================================================


def fcfs_scheduling(
    processes: List[Process],
) -> Tuple[List[Process], List[Tuple[str, int, int]]]:
    """
    First Come First Serve (FCFS) scheduling algorithm. Non-preemptive.
    Processes are executed in the order of their arrival.
    """
    # Create a deep copy to avoid modifying the original list
    process_queue = sorted(copy.deepcopy(processes), key=lambda p: p.arrival_time)

    current_time = 0
    gantt_chart = []

    for proc in process_queue:
        # If CPU is idle, fast-forward time to the process's arrival
        if current_time < proc.arrival_time:
            gantt_chart.append(("Idle", current_time, proc.arrival_time - current_time))
            current_time = proc.arrival_time

        proc.start_time = current_time
        proc.response_time = proc.start_time - proc.arrival_time

        gantt_chart.append((f"P{proc.pid}", current_time, proc.burst_time))
        current_time += proc.burst_time

        proc.completion_time = current_time
        proc.turnaround_time = proc.completion_time - proc.arrival_time
        proc.waiting_time = proc.turnaround_time - proc.burst_time

    return process_queue, gantt_chart


def priority_preemptive_scheduling(
    processes: List[Process],
) -> Tuple[List[Process], List[Tuple[str, int, int]]]:
    """
    Priority Preemptive Scheduling. Lower number indicates higher priority.
    The CPU is allocated to the process with the highest priority.
    """
    process_list = copy.deepcopy(processes)
    num_processes = len(process_list)
    completed_processes = []
    gantt_chart = []

    current_time = 0
    last_process_id = -1

    while len(completed_processes) < num_processes:
        # Get all processes that have arrived and are not finished
        ready_queue = [
            p
            for p in process_list
            if p.arrival_time <= current_time and p.remaining_time > 0
        ]

        if not ready_queue:
            # If no process is ready, find the next one to arrive
            next_arrival_time = min(
                p.arrival_time for p in process_list if p.remaining_time > 0
            )
            if current_time < next_arrival_time:
                gantt_chart.append(
                    ("Idle", current_time, next_arrival_time - current_time)
                )
                current_time = next_arrival_time
                continue  # Re-evaluate ready queue at new time

        # Select process with the highest priority (lowest priority number)
        current_process = min(ready_queue, key=lambda p: p.priority)

        # Record start time if it's the first time this process runs
        if current_process.start_time == -1:
            current_process.start_time = current_time
            current_process.response_time = (
                current_process.start_time - current_process.arrival_time
            )

        # Update Gantt chart
        if last_process_id != current_process.pid:
            gantt_chart.append((f"P{current_process.pid}", current_time, 1))
        else:
            # Extend the duration of the last entry
            last_entry = gantt_chart[-1]
            gantt_chart[-1] = (last_entry[0], last_entry[1], last_entry[2] + 1)

        last_process_id = current_process.pid

        # Decrement remaining time and move time forward
        current_process.remaining_time -= 1
        current_time += 1

        # If process is finished
        if current_process.remaining_time == 0:
            current_process.completion_time = current_time
            current_process.turnaround_time = (
                current_process.completion_time - current_process.arrival_time
            )
            current_process.waiting_time = (
                current_process.turnaround_time - current_process.burst_time
            )
            completed_processes.append(current_process)
            last_process_id = -1  # Reset last process to force new Gantt entry

    return sorted(completed_processes, key=lambda p: p.pid), gantt_chart


def hrrn_scheduling(
    processes: List[Process],
) -> Tuple[List[Process], List[Tuple[str, int, int]]]:
    """
    Highest Response Ratio Next (HRRN) scheduling. Non-preemptive.
    Selects the waiting process with the highest response ratio.
    Response Ratio = (Waiting Time + Burst Time) / Burst Time
    """
    process_list = copy.deepcopy(processes)
    num_processes = len(process_list)
    completed_processes = []
    gantt_chart = []

    current_time = 0

    while len(completed_processes) < num_processes:
        # Get ready processes
        ready_queue = [
            p
            for p in process_list
            if p.arrival_time <= current_time and p not in completed_processes
        ]

        if not ready_queue:
            next_arrival_time = min(
                p.arrival_time for p in process_list if p not in completed_processes
            )
            if current_time < next_arrival_time:
                gantt_chart.append(
                    ("Idle", current_time, next_arrival_time - current_time)
                )
                current_time = next_arrival_time
                continue

        # Calculate response ratio for each ready process
        for proc in ready_queue:
            waiting_time = current_time - proc.arrival_time
            proc.response_ratio = (waiting_time + proc.burst_time) / proc.burst_time

        # Select process with the highest response ratio
        next_process = max(ready_queue, key=lambda p: p.response_ratio)

        next_process.start_time = current_time
        next_process.response_time = next_process.start_time - next_process.arrival_time

        gantt_chart.append(
            (f"P{next_process.pid}", current_time, next_process.burst_time)
        )
        current_time += next_process.burst_time

        next_process.completion_time = current_time
        next_process.turnaround_time = (
            next_process.completion_time - next_process.arrival_time
        )
        next_process.waiting_time = (
            next_process.turnaround_time - next_process.burst_time
        )

        completed_processes.append(next_process)

    return sorted(completed_processes, key=lambda p: p.pid), gantt_chart


# ==============================================================================
# 3. METRICS CALCULATION
# ==============================================================================


def calculate_aggregate_metrics(
    completed_processes: List[Process], total_time: int
) -> Dict[str, float]:
    """Calculates average metrics, throughput, and CPU utilization."""
    if not completed_processes:
        return {
            "avg_waiting_time": 0,
            "avg_turnaround_time": 0,
            "avg_response_time": 0,
            "cpu_utilization": 0,
            "throughput": 0,
        }

    num_processes = len(completed_processes)

    total_waiting_time = sum(p.waiting_time for p in completed_processes)
    total_turnaround_time = sum(p.turnaround_time for p in completed_processes)
    total_response_time = sum(p.response_time for p in completed_processes)
    total_burst_time = sum(p.burst_time for p in completed_processes)

    return {
        "avg_waiting_time": total_waiting_time / num_processes,
        "avg_turnaround_time": total_turnaround_time / num_processes,
        "avg_response_time": total_response_time / num_processes,
        "cpu_utilization": (total_burst_time / total_time) * 100
        if total_time > 0
        else 0,
        "throughput": num_processes / total_time if total_time > 0 else 0,
    }


# ==============================================================================
# 4. VISUALIZATION
# ==============================================================================


def plot_gantt_chart(gantt_data: List[Tuple[str, int, int]], title: str) -> Figure:
    """Creates and returns a matplotlib Figure for the Gantt chart."""
    fig, gnt = plt.subplots(figsize=(10, 2))
    fig, gnt = plt.subplots(figsize=(10, 2))

    gnt.set_title(title, fontsize=14)
    gnt.set_xlabel("Time Units")
    gnt.set_ylabel("Processes")

    gnt.set_ylim(0, 10)
    # Set one tick location but provide an empty label, as labels are inside the bars.
    gnt.set_yticks([5])
    gnt.set_yticklabels([""])

    gnt.grid(True, which="both", linestyle="--", linewidth=0.5)

    # Define a color map for processes
    colors = {
        f"P{i}": f"C{i % 10}" for i in range(1, 101)
    }  # Handles up to 100 processes with cycling colors
    colors["Idle"] = "black"

    for task in gantt_data:
        pid, start, duration = task
        # Set bar height and position
        gnt.broken_barh(
            [(start, duration)], (3, 4), facecolors=(colors.get(pid, "gray"))
        )
        # Add process ID text in the middle of the bar
        gnt.text(
            x=start + duration / 2,
            y=5,
            s=pid,
            ha="center",
            va="center",
            color="white",
            fontsize=8,
        )

    plt.tight_layout()
    return fig


def plot_comparison_chart(results: Dict[str, Dict[str, float]]) -> Figure:
    """Creates a comparison bar chart for average metrics."""
    fig, ax = plt.subplots(figsize=(10, 6))
    fig, ax = plt.subplots(figsize=(10, 6))

    algorithms = list(results.keys())
    metrics = ["avg_waiting_time", "avg_turnaround_time", "avg_response_time"]
    metric_labels = ["Avg Waiting Time", "Avg Turnaround Time", "Avg Response Time"]

    x = range(len(algorithms))
    width = 0.25

    for i, metric in enumerate(metrics):
        values = [results[algo][metric] for algo in algorithms]
        ax.bar([pos + i * width for pos in x], values, width, label=metric_labels[i])

    ax.set_ylabel("Time Units")
    ax.set_title("Algorithm Performance Comparison")
    ax.set_xticks([pos + width for pos in x])
    ax.set_xticklabels(algorithms)
    ax.legend()
    ax.grid(True, axis="y", linestyle="--", linewidth=0.5)

    plt.tight_layout()
    return fig


# ==============================================================================
# 5. CONSOLE MODE
# ==============================================================================


def display_console_results(
    algorithm_name: str,
    completed_processes: List[Process],
    aggregate_metrics: Dict[str, float],
):
    """Prints formatted results to the console."""
    print("\n" + "=" * 60)
    print(f"            RESULTS FOR {algorithm_name.upper()}")
    print("=" * 60)

    # Per-process metrics
    headers = [
        "PID",
        "Arrival",
        "Burst",
        "Priority",
        "Completion",
        "Turnaround",
        "Waiting",
        "Response",
    ]
    print("{:<5} {:<8} {:<8} {:<10} {:<12} {:<12} {:<10} {:<10}".format(*headers))
    print("-" * 88)
    for p in completed_processes:
        print(
            f"P{p.pid:<4} {p.arrival_time:<8} {p.burst_time:<8} {p.priority:<10} "
            f"{p.completion_time:<12} {p.turnaround_time:<12} {p.waiting_time:<10} {p.response_time:<10}"
        )

    # Aggregate metrics
    print("\n" + "-" * 30)
    print("Aggregate Metrics:")
    print(f"  Average Waiting Time:    {aggregate_metrics['avg_waiting_time']:.2f}")
    print(f"  Average Turnaround Time: {aggregate_metrics['avg_turnaround_time']:.2f}")
    print(f"  Average Response Time:   {aggregate_metrics['avg_response_time']:.2f}")
    print(f"  CPU Utilization:         {aggregate_metrics['cpu_utilization']:.2f}%")
    print(
        f"  Throughput:              {aggregate_metrics['throughput']:.4f} processes/unit time"
    )
    print("=" * 60)


def run_console_mode():
    """Main function to run the simulator in console mode."""
    print("===== Process Scheduling Simulator (Console Mode) =====")

    try:
        num_processes = int(input("Enter number of processes (default 5): ") or 5)
        if num_processes <= 0:
            raise ValueError
    except ValueError:
        print("Invalid number. Using default of 5.")
        num_processes = 5

    at_choice = (
        input("Generate random arrival times? (y/n, default y): ").lower() or "y"
    )
    arrival_times = []
    if at_choice == "n":
        try:
            at_input = input(f"Enter {num_processes} arrival times (comma-separated): ")
            arrival_times = [int(x.strip()) for x in at_input.split(",")]
            if any(t < 0 for t in arrival_times):
                raise ValueError
        except (ValueError, IndexError):
            print("Invalid input. Generating random arrival times instead.")
            arrival_times = None

    initial_processes = generate_processes(num_processes, arrival_times)

    print("\nGenerated Processes:")
    for p in initial_processes:
        print(
            f"  P{p.pid}: Arrival={p.arrival_time}, Burst={p.burst_time}, Priority={p.priority}"
        )

    algorithms = {
        "1": ("FCFS", fcfs_scheduling),
        "2": ("Priority Preemptive", priority_preemptive_scheduling),
        "3": ("HRRN", hrrn_scheduling),
    }

    all_results = {}

    while True:
        print("\nSelect an algorithm to run:")
        print("  1. First Come First Serve (FCFS)")
        print("  2. Priority Preemptive")
        print("  3. Highest Response Ratio Next (HRRN)")
        print("  4. Run All & Compare")
        print("  5. Exit")
        choice = input("Enter your choice (1-5): ")

        if choice in algorithms:
            name, func = algorithms[choice]
            completed, gantt = func(initial_processes)
            total_time = gantt[-1][1] + gantt[-1][2] if gantt else 0
            metrics = calculate_aggregate_metrics(completed, total_time)
            display_console_results(name, completed, metrics)
            all_results[name] = metrics

            # Show plot in console mode
            plot_gantt_chart(gantt, f"{name} Gantt Chart")
            plt.show()

        elif choice == "4":
            all_results.clear()
            # CORRECTED LINE: Iterate directly over the dictionary values.
            for name, func in algorithms.values():
                completed, gantt = func(initial_processes)
                total_time = gantt[-1][1] + gantt[-1][2] if gantt else 0
                metrics = calculate_aggregate_metrics(completed, total_time)
                all_results[name] = metrics
                display_console_results(name, completed, metrics)

            if len(all_results) > 1:
                print("\n\n" + "=" * 60)
                print("           ALGORITHM PERFORMANCE COMPARISON")
                print("=" * 60)
                plot_comparison_chart(all_results)
                plt.show()

        elif choice == "5":
            print("Exiting simulator.")
            break
        else:
            print("Invalid choice. Please try again.")


# ==============================================================================
# 6. GUI MODE
# ==============================================================================


# ==============================================================================
# 6. GUI MODE (REVISED)
# ==============================================================================


class SchedulerGUI(tk.Tk):
    """Main class for the Tkinter GUI."""

    def __init__(self):
        super().__init__()
        self.title("Process Scheduling Simulator")
        self.geometry("1200x850")

        self.initial_processes = []
        self.all_results = {}
        self.comp_canvas = None  # Canvas for the single comparison chart

        self._create_widgets()

    def _create_widgets(self):
        # --- Main Layout Frames ---
        control_frame = ttk.Frame(self, padding="10")
        control_frame.pack(side=tk.TOP, fill=tk.X)

        output_frame = ttk.Frame(self, padding="10")
        output_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        plot_frame = ttk.Frame(self, padding="10")
        plot_frame.pack(side=tk.BOTTOM, fill=tk.BOTH, expand=True)

        # --- Control Widgets (unchanged) ---
        ttk.Label(control_frame, text="Algorithm:").grid(
            row=0, column=0, padx=5, pady=5, sticky="w"
        )
        self.algo_var = tk.StringVar()
        self.algo_combo = ttk.Combobox(
            control_frame,
            textvariable=self.algo_var,
            values=["FCFS", "Priority Preemptive", "HRRN", "Run All & Compare"],
            state="readonly",
        )
        self.algo_combo.grid(row=0, column=1, padx=5, pady=5)
        self.algo_combo.set("FCFS")

        ttk.Label(control_frame, text="# of Processes:").grid(
            row=0, column=2, padx=5, pady=5, sticky="w"
        )
        self.num_proc_var = tk.StringVar(value="5")
        self.num_proc_entry = ttk.Entry(
            control_frame, textvariable=self.num_proc_var, width=10
        )
        self.num_proc_entry.grid(row=0, column=3, padx=5, pady=5)

        ttk.Label(control_frame, text="Arrival Times (optional, comma-sep):").grid(
            row=1, column=0, padx=5, pady=5, sticky="w"
        )
        self.arrival_var = tk.StringVar()
        self.arrival_entry = ttk.Entry(
            control_frame, textvariable=self.arrival_var, width=40
        )
        self.arrival_entry.grid(
            row=1, column=1, columnspan=3, padx=5, pady=5, sticky="ew"
        )

        self.run_button = ttk.Button(
            control_frame, text="Run Simulation", command=self._run_simulation
        )
        self.run_button.grid(row=0, column=4, padx=10, pady=5)

        self.reset_button = ttk.Button(control_frame, text="Reset", command=self._reset)
        self.reset_button.grid(row=0, column=5, padx=5, pady=5)

        # --- Output Table (Treeview) (unchanged) ---
        self.tree = ttk.Treeview(
            output_frame,
            columns=(
                "PID",
                "Arrival",
                "Burst",
                "Priority",
                "Start",
                "Completion",
                "Turnaround",
                "Waiting",
                "Response",
            ),
            show="headings",
        )
        headings = [
            "PID",
            "Arrival",
            "Burst",
            "Priority",
            "Start",
            "Completion",
            "TAT",
            "WT",
            "RT",
        ]
        for col, head in zip(self.tree["columns"], headings):
            self.tree.heading(col, text=head)
            self.tree.column(col, width=80, anchor=tk.CENTER)
        self.tree.pack(fill=tk.BOTH, expand=True)

        # --- Plot Frames (UPDATED) ---
        # Use a Notebook (tabs) for multiple Gantt charts
        self.gantt_notebook = ttk.Notebook(plot_frame)
        self.gantt_notebook.pack(
            side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5
        )

        # Frame for the single comparison chart
        self.comp_frame = ttk.LabelFrame(plot_frame, text="Performance Comparison")
        self.comp_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5, pady=5)

    def _run_simulation(self):
        try:
            num_processes = int(self.num_proc_var.get())
            if num_processes <= 0:
                raise ValueError("Number of processes must be positive.")

            arrival_times = []
            if self.arrival_var.get().strip():
                arrival_times = [
                    int(x.strip()) for x in self.arrival_var.get().split(",")
                ]
                if len(arrival_times) != num_processes:
                    raise ValueError(
                        f"Please provide exactly {num_processes} arrival times."
                    )
                if any(t < 0 for t in arrival_times):
                    raise ValueError("Arrival times cannot be negative.")
        except ValueError as e:
            messagebox.showerror("Input Error", str(e))
            return

        self.initial_processes = generate_processes(
            num_processes, arrival_times if arrival_times else None
        )

        # Clear previous results before running new simulation
        self._clear_outputs()

        algo_choice = self.algo_var.get()
        algorithms_map = {
            "FCFS": fcfs_scheduling,
            "Priority Preemptive": priority_preemptive_scheduling,
            "HRRN": hrrn_scheduling,
        }

        if algo_choice == "Run All & Compare":
            for name, func in algorithms_map.items():
                self._run_single_algorithm(name, func)

            if len(self.all_results) > 1:
                fig_comp = plot_comparison_chart(self.all_results)
                self._display_comparison_chart(fig_comp)
        else:
            self._run_single_algorithm(algo_choice, algorithms_map[algo_choice])

    def _run_single_algorithm(self, name: str, func):
        """Helper to run one algorithm and display its results."""
        completed, gantt = func(self.initial_processes)
        total_time = gantt[-1][1] + gantt[-1][2] if gantt else 0
        metrics = calculate_aggregate_metrics(completed, total_time)

        self.all_results[name] = metrics
        self._display_table(name, completed, metrics)

        fig_gantt = plot_gantt_chart(gantt, f"{name} Gantt Chart")
        self._display_gantt_chart(fig_gantt, name)

    def _display_table(
        self, algo_name: str, processes: List[Process], metrics: Dict[str, float]
    ):
        """Populates the Treeview with process and aggregate data."""
        self.tree.insert(
            "", "end", values=(f"--- {algo_name.upper()} ---",) * 9, tags=("header",)
        )

        for p in sorted(processes, key=lambda pr: pr.pid):
            self.tree.insert(
                "",
                "end",
                values=(
                    f"P{p.pid}",
                    p.arrival_time,
                    p.burst_time,
                    p.priority,
                    p.start_time,
                    p.completion_time,
                    p.turnaround_time,
                    p.waiting_time,
                    p.response_time,
                ),
            )

        self.tree.insert("", "end", values=())  # Separator
        self.tree.insert(
            "",
            "end",
            values=("Avg WT", f"{metrics['avg_waiting_time']:.2f}"),
            tags=("metric",),
        )
        self.tree.insert(
            "",
            "end",
            values=("Avg TAT", f"{metrics['avg_turnaround_time']:.2f}"),
            tags=("metric",),
        )
        self.tree.insert(
            "",
            "end",
            values=("Avg RT", f"{metrics['avg_response_time']:.2f}"),
            tags=("metric",),
        )
        self.tree.insert(
            "",
            "end",
            values=("CPU Util.", f"{metrics['cpu_utilization']:.2f}%"),
            tags=("metric",),
        )
        self.tree.insert(
            "",
            "end",
            values=("Throughput", f"{metrics['throughput']:.4f}"),
            tags=("metric",),
        )
        self.tree.insert("", "end", values=())  # Final separator

        self.tree.tag_configure(
            "header", background="lightblue", font=("Helvetica", 10, "bold")
        )
        self.tree.tag_configure("metric", background="lightyellow")

    def _display_gantt_chart(self, fig: Figure, name: str):
        """Creates a new tab in the notebook and embeds a Gantt chart."""
        tab_frame = ttk.Frame(self.gantt_notebook)
        self.gantt_notebook.add(tab_frame, text=name)

        canvas = FigureCanvasTkAgg(fig, master=tab_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        plt.close(fig)

    def _display_comparison_chart(self, fig: Figure):
        """Embeds the comparison chart, clearing the old one first."""
        if self.comp_canvas:
            self.comp_canvas.get_tk_widget().destroy()

        self.comp_canvas = FigureCanvasTkAgg(fig, master=self.comp_frame)
        self.comp_canvas.draw()
        self.comp_canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        plt.close(fig)

    def _clear_outputs(self):
        """Clears all results, tables, and plots."""
        # Clear table
        for item in self.tree.get_children():
            self.tree.delete(item)

        # Clear all tabs from the Gantt chart notebook
        while self.gantt_notebook.tabs():
            self.gantt_notebook.forget(0)

        # Clear comparison chart canvas
        if self.comp_canvas:
            self.comp_canvas.get_tk_widget().destroy()
            self.comp_canvas = None

        self.all_results.clear()

    def _reset(self):
        """Resets the entire application to its initial state."""
        self.num_proc_var.set("5")
        self.arrival_var.set("")
        self.algo_combo.set("FCFS")
        self._clear_outputs()


# class SchedulerGUI(tk.Tk):
#     """Main class for the Tkinter GUI."""

#     def __init__(self):
#         super().__init__()
#         self.title("Process Scheduling Simulator")
#         self.geometry("1200x800")

#         self.initial_processes = []
#         self.all_results = {}
#         self.gantt_canvas = None
#         self.comp_canvas = None

#         self._create_widgets()

#     def _create_widgets(self):
#         # --- Main Layout Frames ---
#         control_frame = ttk.Frame(self, padding="10")
#         control_frame.pack(side=tk.TOP, fill=tk.X)

#         output_frame = ttk.Frame(self, padding="10")
#         output_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

#         plot_frame = ttk.Frame(self, padding="10")
#         plot_frame.pack(side=tk.BOTTOM, fill=tk.BOTH, expand=True)

#         # --- Control Widgets ---
#         ttk.Label(control_frame, text="Algorithm:").grid(
#             row=0, column=0, padx=5, pady=5, sticky="w"
#         )
#         self.algo_var = tk.StringVar()
#         self.algo_combo = ttk.Combobox(
#             control_frame,
#             textvariable=self.algo_var,
#             values=["FCFS", "Priority Preemptive", "HRRN", "Run All & Compare"],
#             state="readonly",
#         )
#         self.algo_combo.grid(row=0, column=1, padx=5, pady=5)
#         self.algo_combo.set("FCFS")

#         ttk.Label(control_frame, text="# of Processes:").grid(
#             row=0, column=2, padx=5, pady=5, sticky="w"
#         )
#         self.num_proc_var = tk.StringVar(value="5")
#         self.num_proc_entry = ttk.Entry(
#             control_frame, textvariable=self.num_proc_var, width=10
#         )
#         self.num_proc_entry.grid(row=0, column=3, padx=5, pady=5)

#         ttk.Label(control_frame, text="Arrival Times (optional, comma-sep):").grid(
#             row=1, column=0, padx=5, pady=5, sticky="w"
#         )
#         self.arrival_var = tk.StringVar()
#         self.arrival_entry = ttk.Entry(
#             control_frame, textvariable=self.arrival_var, width=40
#         )
#         self.arrival_entry.grid(
#             row=1, column=1, columnspan=3, padx=5, pady=5, sticky="ew"
#         )

#         self.run_button = ttk.Button(
#             control_frame, text="Run Simulation", command=self._run_simulation
#         )
#         self.run_button.grid(row=0, column=4, padx=10, pady=5)

#         self.reset_button = ttk.Button(control_frame, text="Reset", command=self._reset)
#         self.reset_button.grid(row=0, column=5, padx=5, pady=5)

#         # --- Output Table (Treeview) ---
#         self.tree = ttk.Treeview(
#             output_frame,
#             columns=(
#                 "PID",
#                 "Arrival",
#                 "Burst",
#                 "Priority",
#                 "Start",
#                 "Completion",
#                 "Turnaround",
#                 "Waiting",
#                 "Response",
#             ),
#             show="headings",
#         )
#         headings = [
#             "PID",
#             "Arrival",
#             "Burst",
#             "Priority",
#             "Start",
#             "Completion",
#             "TAT",
#             "WT",
#             "RT",
#         ]
#         for col, head in zip(self.tree["columns"], headings):
#             self.tree.heading(col, text=head)
#             self.tree.column(col, width=80, anchor=tk.CENTER)
#         self.tree.pack(fill=tk.BOTH, expand=True)

#         # --- Plot Frames ---
#         self.gantt_frame = ttk.LabelFrame(plot_frame, text="Gantt Chart")
#         self.gantt_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)

#         self.comp_frame = ttk.LabelFrame(plot_frame, text="Comparison")
#         self.comp_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5)

#     def _run_simulation(self):
#         self._clear_outputs()

#         try:
#             num_processes = int(self.num_proc_var.get())
#             if num_processes <= 0:
#                 raise ValueError("Number of processes must be positive.")

#             arrival_times = []
#             if self.arrival_var.get().strip():
#                 arrival_times = [
#                     int(x.strip()) for x in self.arrival_var.get().split(",")
#                 ]
#                 if len(arrival_times) != num_processes:
#                     raise ValueError(
#                         f"Please provide exactly {num_processes} arrival times."
#                     )
#                 if any(t < 0 for t in arrival_times):
#                     raise ValueError("Arrival times cannot be negative.")
#         except ValueError as e:
#             messagebox.showerror("Input Error", str(e))
#             return

#         self.initial_processes = generate_processes(
#             num_processes, arrival_times if arrival_times else None
#         )

#         algo_choice = self.algo_var.get()
#         algorithms_map = {
#             "FCFS": fcfs_scheduling,
#             "Priority Preemptive": priority_preemptive_scheduling,
#             "HRRN": hrrn_scheduling,
#         }

#         if algo_choice == "Run All & Compare":
#             for name, func in algorithms_map.items():
#                 self._run_single_algorithm(name, func)

#             if len(self.all_results) > 1:
#                 fig_comp = plot_comparison_chart(self.all_results)
#                 self._embed_plot(fig_comp, self.comp_frame, "comp")
#         else:
#             self._run_single_algorithm(algo_choice, algorithms_map[algo_choice])

#     def _run_single_algorithm(self, name: str, func):
#         """Helper to run one algorithm and display its results."""
#         completed, gantt = func(self.initial_processes)
#         total_time = gantt[-1][1] + gantt[-1][2] if gantt else 0
#         metrics = calculate_aggregate_metrics(completed, total_time)

#         self.all_results[name] = metrics
#         self._display_table(name, completed, metrics)

#         fig_gantt = plot_gantt_chart(gantt, f"{name} Gantt Chart")
#         self._embed_plot(fig_gantt, self.gantt_frame, "gantt")

#     def _display_table(
#         self, algo_name: str, processes: List[Process], metrics: Dict[str, float]
#     ):
#         """Populates the Treeview with process and aggregate data."""
#         self.tree.insert(
#             "", "end", values=(f"--- {algo_name.upper()} ---",) * 9, tags=("header",)
#         )

#         for p in sorted(processes, key=lambda pr: pr.pid):
#             self.tree.insert(
#                 "",
#                 "end",
#                 values=(
#                     f"P{p.pid}",
#                     p.arrival_time,
#                     p.burst_time,
#                     p.priority,
#                     p.start_time,
#                     p.completion_time,
#                     p.turnaround_time,
#                     p.waiting_time,
#                     p.response_time,
#                 ),
#             )

#         self.tree.insert("", "end", values=())  # Separator
#         self.tree.insert(
#             "",
#             "end",
#             values=("Avg WT", f"{metrics['avg_waiting_time']:.2f}"),
#             tags=("metric",),
#         )
#         self.tree.insert(
#             "",
#             "end",
#             values=("Avg TAT", f"{metrics['avg_turnaround_time']:.2f}"),
#             tags=("metric",),
#         )
#         self.tree.insert(
#             "",
#             "end",
#             values=("Avg RT", f"{metrics['avg_response_time']:.2f}"),
#             tags=("metric",),
#         )
#         self.tree.insert(
#             "",
#             "end",
#             values=("CPU Util.", f"{metrics['cpu_utilization']:.2f}%"),
#             tags=("metric",),
#         )
#         self.tree.insert(
#             "",
#             "end",
#             values=("Throughput", f"{metrics['throughput']:.4f}"),
#             tags=("metric",),
#         )
#         self.tree.insert("", "end", values=())  # Final separator

#         self.tree.tag_configure(
#             "header", background="lightblue", font=("Helvetica", 10, "bold")
#         )
#         self.tree.tag_configure("metric", background="lightyellow")

#     def _embed_plot(self, fig: Figure, frame: ttk.Frame, plot_type: str):
#         """Embeds a matplotlib figure into a tkinter frame."""
#         canvas_attr = f"{plot_type}_canvas"

#         # Clear previous plot if it exists
#         if hasattr(self, canvas_attr) and getattr(self, canvas_attr):
#             getattr(self, canvas_attr).get_tk_widget().destroy()

#         canvas = FigureCanvasTkAgg(fig, master=frame)
#         canvas.draw()
#         canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
#         setattr(self, canvas_attr, canvas)
#         # Prevent matplotlib from holding a reference, allowing garbage collection
#         plt.close(fig)

#     def _clear_outputs(self):
#         """Clears the results table and plots."""
#         # Clear table
#         for item in self.tree.get_children():
#             self.tree.delete(item)

#         # Clear plots
#         if self.gantt_canvas:
#             self.gantt_canvas.get_tk_widget().destroy()
#             self.gantt_canvas = None
#         if self.comp_canvas:
#             self.comp_canvas.get_tk_widget().destroy()
#             self.comp_canvas = None

#         self.all_results.clear()

#     def _reset(self):
#         """Resets the entire application to its initial state."""
#         self.num_proc_var.set("5")
#         self.arrival_var.set("")
#         self.algo_combo.set("FCFS")
#         self._clear_outputs()


# ==============================================================================
# 7. MAIN EXECUTION
# ==============================================================================

if __name__ == "__main__":
    mode = input("Choose mode: 'gui' or 'console' (default: gui): ").lower().strip()

    if mode == "console":
        run_console_mode()
    else:
        app = SchedulerGUI()
        app.mainloop()
