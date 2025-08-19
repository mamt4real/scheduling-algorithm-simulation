# Process Scheduling Algorithms Simulation

## Overview

This project is a simulation of classical **CPU process scheduling algorithms** implemented in Python. It is designed as part of an Operating Systems course for MSc Computer Science students. The goal is to analyze and compare the performance of three scheduling algorithms under a controlled environment using **uniformly distributed process parameters**.

The scheduling algorithms covered are:

- **First Come First Serve (FCFS)**
- **Priority Preemptive Scheduling**
- **Highest Response Ratio Next (HRRN)**

The project provides both a **console-based interface** and a **graphical user interface (GUI)** to run simulations, view results, and compare algorithm performance.

---

## Problem Description

In modern operating systems, process scheduling is a critical function that determines the order in which processes are executed by the CPU. Different scheduling strategies can lead to different performance trade-offs, such as waiting time, turnaround time, and CPU utilization.

For this project:

- **Processes** are auto-generated with parameters (burst time, priority, etc.) using a **uniform distribution** within the range **101–200**.
- **Metrics** such as waiting time, turnaround time, response time, throughput, and CPU utilization are measured.
- A **Gantt chart** visualization is used to represent execution order for each scheduling algorithm.
- Results from all algorithms can be compared side by side.

This setup provides a controlled environment to study how these algorithms perform under similar workloads.

---

## Features

- Simulation of **FCFS, Priority Preemptive, and HRRN** scheduling algorithms.
- **Uniform distribution** applied to burst times and priorities for fairness in testing.
- **Console mode**:
  - Text-based menu for selecting algorithms.
  - Tabular output of per-process and aggregate metrics.
- **GUI mode** (Tkinter + Matplotlib):
  - Input fields to configure number of processes.
  - Dropdown to choose algorithms or run all.
  - Tables and charts to visualize results.
- **Visualization**:
  - Gantt chart for process execution order.
  - Comparison charts for average waiting time, turnaround time, and response time.

---

## Solution Approach

1. **Process Generation**

   - Processes are auto-created with random values (burst time, priority) from a uniform distribution between 101–200.
   - Arrival times can be user-defined or randomly assigned.

2. **Scheduling Algorithms Implemented**

   - **FCFS**: Non-preemptive, processes served in order of arrival.
   - **Priority Preemptive**: Preemptive selection based on highest priority.
   - **HRRN**: Non-preemptive, selects process with the highest response ratio.

3. **Metrics Calculation**

   - **Waiting Time (WT)**
   - **Turnaround Time (TAT)**
   - **Response Time (RT)**
   - **Throughput**
   - **CPU Utilization**

4. **Result Presentation**
   - Console: Printed tables with metrics.
   - GUI: Interactive tables and Matplotlib charts for clear visualization.

---

## Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/mamt4real/scheduling-algorithm-simulation.git
   cd scheduling-simulator
   ```

