"""
DS331 Simulation GUI
Save as simulation_gui.py. Keep bank_model.py, bank_simulation.py,
car_model.py and car_analysis.py in the same folder.
Install: pip install matplotlib
"""
import tkinter as tk
from tkinter import ttk, messagebox
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from bank_simulation import run_simulation
from car_analysis import run_analysis, compare_review_periods

BG = "#f3f6fb"
PRIMARY = "#234a78"


def set_text(widget, value):
    widget.configure(state="normal")
    widget.delete("1.0", "end")
    widget.insert("1.0", value)
    widget.configure(state="disabled")


def clear_frame(frame):
    for child in frame.winfo_children():
        child.destroy()


def make_tree(parent, columns, headings, height=10):
    frame = ttk.Frame(parent)
    frame.pack(fill="both", expand=True, padx=8, pady=8)
    tree = ttk.Treeview(frame, columns=columns, show="headings", height=height)
    for col, heading in zip(columns, headings):
        tree.heading(col, text=heading)
        tree.column(col, width=115, minwidth=75, anchor="center")
    ys = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
    xs = ttk.Scrollbar(frame, orient="horizontal", command=tree.xview)
    tree.configure(yscrollcommand=ys.set, xscrollcommand=xs.set)
    tree.grid(row=0, column=0, sticky="nsew")
    ys.grid(row=0, column=1, sticky="ns")
    xs.grid(row=1, column=0, sticky="ew")
    frame.rowconfigure(0, weight=1)
    frame.columnconfigure(0, weight=1)
    return tree


def make_text(parent, title, height=10):
    box = ttk.LabelFrame(parent, text=title, padding=7)
    box.pack(fill="both", expand=True, padx=8, pady=8)
    txt = tk.Text(box, wrap="word", height=height, font=("Arial", 10))
    scroll = ttk.Scrollbar(box, orient="vertical", command=txt.yview)
    txt.configure(yscrollcommand=scroll.set)
    txt.pack(side="left", fill="both", expand=True)
    scroll.pack(side="right", fill="y")
    txt.configure(state="disabled")
    return txt


def add_figure(parent, fig):
    canvas = FigureCanvasTkAgg(fig, master=parent)
    canvas.draw()
    canvas.get_tk_widget().pack(fill="both", expand=True, padx=8, pady=8)


class SimulationGUI:
    def __init__(self, root):
        self.root = root
        root.title("DS331 - Simulation Project")
        root.geometry("1280x850")
        root.minsize(1000, 680)
        root.configure(bg=BG)

        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("Treeview", rowheight=25, font=("Arial", 9))
        style.configure("Treeview.Heading", font=("Arial", 9, "bold"))
        style.configure("TLabelframe.Label", font=("Arial", 10, "bold"),
                        foreground=PRIMARY)

        header = tk.Frame(root, bg=PRIMARY, height=62)
        header.pack(fill="x")
        tk.Label(header, text="DS331 Simulation Project", bg=PRIMARY,
                 fg="white", font=("Arial", 19, "bold")).pack(
                     side="left", padx=20, pady=14)
        tk.Label(header, text="Bank Queue  |  Car Dealer", bg=PRIMARY,
                 fg="white", font=("Arial", 11)).pack(side="right", padx=20)

        tabs = ttk.Notebook(root)
        tabs.pack(fill="both", expand=True, padx=10, pady=10)
        self.bank_tab = ttk.Frame(tabs)
        self.car_tab = ttk.Frame(tabs)
        tabs.add(self.bank_tab, text="Bank Simulation")
        tabs.add(self.car_tab, text="Car Dealer")
        self.build_bank()
        self.build_car()

    # BANK
    def build_bank(self):
        controls = ttk.LabelFrame(self.bank_tab, text="Simulation Inputs",
                                  padding=10)
        controls.pack(fill="x", padx=8, pady=8)
        ttk.Label(controls, text="Number of customers:").grid(
            row=0, column=0, padx=5, pady=5)
        self.bank_count = tk.StringVar(value="10")
        ttk.Entry(controls, textvariable=self.bank_count, width=10).grid(
            row=0, column=1, padx=5)
        ttk.Label(controls, text="Extra employee:").grid(
            row=0, column=2, padx=(18, 5))
        self.extra = tk.StringVar(value="None")
        ttk.Combobox(
            controls, textvariable=self.extra, state="readonly", width=22,
            values=("None", "Drive-in Teller", "Inside Teller",
                    "Customer Service")
        ).grid(row=0, column=3, padx=5)
        ttk.Button(controls, text="Run Bank Simulation",
                   command=self.run_bank).grid(row=0, column=4, padx=15)

        # Separate results and charts so the graphs do not get pushed
        # below the customer table.
        self.bank_tabs = ttk.Notebook(self.bank_tab)
        self.bank_tabs.pack(fill="both", expand=True, padx=8, pady=8)

        self.bank_results_tab = ttk.Frame(self.bank_tabs)
        self.bank_charts_tab = ttk.Frame(self.bank_tabs)
        self.bank_tabs.add(self.bank_results_tab, text="Results")
        self.bank_tabs.add(self.bank_charts_tab, text="Charts")

        self.bank_stats = make_text(
            self.bank_results_tab, "Bank Statistics", 7)
        self.bank_tree = make_tree(
            self.bank_results_tab,
            ("id", "arn", "ia", "arrival", "srn", "type", "strn",
             "service", "server", "start", "end", "wait", "queue"),
            ("Customer", "Arrival RN", "Interarrival", "Arrival Time",
             "Service RN", "Service Type", "Service Time RN",
             "Service Time", "Server", "Start", "End", "Waiting",
             "Queue Length"), 8)

        self.bank_charts = ttk.LabelFrame(
            self.bank_charts_tab, text="Bank Charts", padding=5)
        self.bank_charts.pack(fill="both", expand=True, padx=8, pady=8)

    def run_bank(self):
        try:
            n = int(self.bank_count.get())
            if n <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Invalid Input",
                                 "Enter a positive whole number of customers.")
            return

        extra_map = {
            "None": None, "Drive-in Teller": "drive-in",
            "Inside Teller": "inside", "Customer Service": "customer service"
        }
        try:
            results, servers = run_simulation(n, extra_map[self.extra.get()])
            if not results:
                messagebox.showwarning("No Results", "No customers were generated.")
                return
        except Exception as exc:
            messagebox.showerror("Bank Simulation Error", str(exc))
            return

        self.bank_tree.delete(*self.bank_tree.get_children())
        for c in results:
            self.bank_tree.insert("", "end", values=(
                c.get("id"), "-" if c.get("arrival_rn") is None
                else f"{c.get('arrival_rn'):.6f}",
                c.get("interarrival"), c.get("arrival_time"),
                f"{c.get('service_rn', 0):.6f}", c.get("service_type"),
                f"{c.get('service_time_rn', 0):.6f}",
                c.get("service_time"), c.get("server"), c.get("start_time"),
                c.get("end_time"), c.get("waiting_time"),
                c.get("queue_length", 0)
            ))
        self.bank_statistics(results, servers)
        self.bank_graphs(results, servers, n)

        # Show the charts after the simulation finishes.
        self.bank_tabs.select(self.bank_charts_tab)
        messagebox.showinfo("Completed", "Bank simulation completed.")

    def bank_statistics(self, results, servers):
        total = len(results)
        avg_wait = sum(c["waiting_time"] for c in results) / total
        waited = sum(c["waiting_time"] > 0 for c in results)
        lines = [
            f"Total customers: {total}",
            f"Overall average waiting time: {avg_wait:.2f} minutes",
            f"Probability of waiting: {100 * waited / total:.2f}%",
            "", "AVERAGE SERVICE TIME"
        ]
        for typ in ("Deposit/Withdraw", "Account Service"):
            group = [c for c in results if c["service_type"] == typ]
            avg = sum(c["service_time"] for c in group) / len(group) if group else 0
            lines.append(f"{typ}: {avg:.2f} minutes ({len(group)} customers)")

        lines.extend(["", "QUEUE STATISTICS"])
        for queue in ("Drive-in Teller", "Inside Teller", "Customer Service"):
            group = [c for c in results if c["server_type"] == queue]
            if not group:
                lines.append(f"{queue}: no customers")
                continue
            qwait = sum(c["waiting_time"] for c in group) / len(group)
            qprob = 100 * sum(c["waiting_time"] > 0 for c in group) / len(group)
            qmax = max(c.get("queue_length", 0) for c in group)
            lines.append(f"{queue}: customers={len(group)}, average wait={qwait:.2f}, "
                         f"probability of waiting={qprob:.2f}%, max queue={qmax}")

        sim_time = max(c["end_time"] for c in results)
        lines.extend(["", "EMPLOYEE BUSY / IDLE TIME"])
        for s in servers:
            idle = max(0, sim_time - s.busy_time)
            busy_pct = 100 * s.busy_time / sim_time if sim_time else 0
            lines.append(f"{s.name}: served={s.total_customers}, busy={s.busy_time}, "
                         f"idle={idle}, busy portion={busy_pct:.2f}%")

        teller = [c for c in results if c["service_type"] == "Deposit/Withdraw"]
        account = [c for c in results if c["service_type"] == "Account Service"]
        inter = results[1:]
        exp_inter = sum(c["interarrival"] for c in inter) / len(inter) if inter else 0
        exp_teller = sum(c["service_time"] for c in teller) / len(teller) if teller else 0
        exp_account = sum(c["service_time"] for c in account) / len(account) if account else 0
        lines.extend(["", "THEORETICAL VS EXPERIMENTAL AVERAGES",
                      f"Interarrival: theoretical=1.80, experimental={exp_inter:.2f}",
                      f"Teller service: theoretical=3.30, experimental={exp_teller:.2f}",
                      f"Account service: theoretical=6.20, experimental={exp_account:.2f}"])
        set_text(self.bank_stats, "\n".join(lines))

    def bank_graphs(self, results, servers, n):
        clear_frame(self.bank_charts)
        fig = Figure(figsize=(11, 7), dpi=90)
        ax1, ax2, ax3, ax4 = [fig.add_subplot(2, 2, i) for i in range(1, 5)]

        queues = ["Drive-in Teller", "Inside Teller", "Customer Service"]
        qavg = []
        for q in queues:
            group = [c for c in results if c["server_type"] == q]
            qavg.append(sum(c["waiting_time"] for c in group) / len(group)
                        if group else 0)
        ax1.bar(queues, qavg)
        ax1.set_title("Average Waiting Time by Queue")
        ax1.set_ylabel("Minutes")
        ax1.tick_params(axis="x", rotation=15)

        groups = [
            results[1:],
            [c for c in results if c["service_type"] == "Deposit/Withdraw"],
            [c for c in results if c["service_type"] == "Account Service"]
        ]
        experimental = [
            sum(c["interarrival"] for c in groups[0]) / len(groups[0]) if groups[0] else 0,
            sum(c["service_time"] for c in groups[1]) / len(groups[1]) if groups[1] else 0,
            sum(c["service_time"] for c in groups[2]) / len(groups[2]) if groups[2] else 0
        ]
        labels = ["Interarrival", "Teller service", "Account service"]
        x = range(3)
        width = 0.36
        ax2.bar([i - width/2 for i in x], [1.8, 3.3, 6.2], width,
                label="Theoretical")
        ax2.bar([i + width/2 for i in x], experimental, width,
                label="Experimental")
        ax2.set_xticks(list(x), labels)
        ax2.set_title("Theoretical vs Experimental")
        ax2.legend(fontsize=8)

        names = [s.name for s in servers]
        busy = [s.busy_time for s in servers]
        sim_time = max(c["end_time"] for c in results)
        idle = [max(0, sim_time - s.busy_time) for s in servers]
        x = range(len(names))
        ax3.bar([i - width/2 for i in x], busy, width, label="Busy")
        ax3.bar([i + width/2 for i in x], idle, width, label="Idle")
        ax3.set_xticks(list(x), names, rotation=15)
        ax3.set_title("Employee Busy vs Idle Time")
        ax3.legend(fontsize=8)

        names = ["Original", "Extra Drive-in", "Extra Inside", "Extra Customer Service"]
        options = [None, "drive-in", "inside", "customer service"]
        averages = []
        for option in options:
            exp_results, _ = run_simulation(n, option)
            averages.append(sum(c["waiting_time"] for c in exp_results) /
                            len(exp_results) if exp_results else 0)
        ax4.bar(range(4), averages)
        ax4.set_xticks(range(4), names, rotation=18, ha="right")
        ax4.set_title("Extra Employee Experiment")
        ax4.set_ylabel("Average wait (minutes)")
        fig.tight_layout()
        add_figure(self.bank_charts, fig)

    # CAR DEALER
    def build_car(self):
        controls = ttk.LabelFrame(self.car_tab, text="Simulation Inputs",
                                  padding=10)
        controls.pack(fill="x", padx=8, pady=8)
        ttk.Label(controls, text="Review period (N):").grid(
            row=0, column=0, padx=5)
        self.review_n = tk.StringVar(value="3")
        ttk.Combobox(controls, textvariable=self.review_n, state="readonly",
                     values=tuple(str(i) for i in range(1, 7)),
                     width=8).grid(row=0, column=1, padx=5)
        ttk.Button(controls, text="Run Car Dealer Analysis",
                   command=self.run_car).grid(row=0, column=2, padx=15)

        self.car_stats = make_text(self.car_tab, "Car Dealer Results", 11)
        self.car_charts = ttk.LabelFrame(self.car_tab, text="Car Dealer Charts",
                                         padding=5)
        self.car_charts.pack(fill="both", expand=True, padx=8, pady=8)
        self.car_tree = make_tree(
            self.car_tab, ("n", "profit"),
            ("Review Period (N)", "Average Daily Net Profit (LE)"), 6)

    def run_car(self):
        try:
            n = int(self.review_n.get())
            results = run_analysis(n)
            comparison, best_n = compare_review_periods()
        except Exception as exc:
            messagebox.showerror("Car Dealer Error", str(exc))
            return

        lines = [
            f"Selected review period (N): {n}", "",
            "INVENTORY RESULTS",
            f"Average ending showroom: {results['showroom']:.2f} cars",
            f"Average ending inventory: {results['inventory']:.2f} cars",
            f"Shortage days: {results['shortage_days']}",
            f"Total cars sold: {results['total_sold']}",
            f"Total lost demand: {results['total_lost']}", "",
            "PROFIT RESULTS",
            f"Sales profit: {results['sales_profit']:,.2f} LE",
            f"Holding cost: {results['holding_cost']:,.2f} LE",
            f"Number of orders (including initial order): {results['total_orders']}",
            f"Order cost: {results['order_cost']:,.2f} LE",
            f"Net profit: {results['net_profit']:,.2f} LE",
            f"Average daily net profit: {results['average_profit']:,.2f} LE", "",
            "DEMAND COMPARISON",
            f"Theoretical average demand: {results['theoretical_demand']:.2f}",
            f"Experimental average demand: {results['experimental_demand']:.2f}", "",
            "LEAD TIME COMPARISON",
            f"Theoretical average lead time: {results['theoretical_lead']:.2f} days",
            (f"Experimental average lead time: {results['experimental_lead']:.2f} days"
             if results["experimental_lead"] else
             "Experimental average lead time: No random lead-time observations"),
            "", f"Best tested review period: N = {best_n}",
            f"Best average daily net profit: {comparison[best_n]:,.2f} LE"
        ]
        set_text(self.car_stats, "\n".join(lines))

        self.car_tree.delete(*self.car_tree.get_children())
        for period, profit in comparison.items():
            self.car_tree.insert("", "end", values=(period, f"{profit:,.2f}"))

        self.car_graphs(results, comparison, best_n)
        messagebox.showinfo("Completed", "Car dealer analysis completed.")

    def car_graphs(self, results, comparison, best_n):
        clear_frame(self.car_charts)
        fig = Figure(figsize=(11, 5.2), dpi=95)
        ax1, ax2, ax3 = [fig.add_subplot(1, 3, i) for i in range(1, 4)]
        ax1.bar(["Theoretical", "Experimental"], [
            results["theoretical_demand"], results["experimental_demand"]])
        ax1.set_title("Average Daily Demand", pad=22, fontsize=10)
        ax1.set_ylabel("Cars")
        ax2.bar(["Theoretical", "Experimental"], [
            results["theoretical_lead"], results["experimental_lead"]])
        ax2.set_title("Average Lead Time")
        ax2.set_ylabel("Days")
        periods = list(comparison.keys())
        profits = list(comparison.values())
        ax3.plot(periods, profits, marker="o")
        ax3.set_xticks(range(1, 7))
        ax3.set_title("Review Period vs Daily Net Profit", pad=22, fontsize=10)
        ax3.set_xlabel("Review period (N)")
        ax3.set_ylabel("Profit (LE)")
        ax3.grid(True, alpha=0.3)
        ax3.axvline(best_n, linestyle="--", alpha=0.6)
        fig.subplots_adjust(
    left=0.07, right=0.98, bottom=0.18,
    top=0.78, wspace=0.42
)
        add_figure(self.car_charts, fig)


def main():
    root = tk.Tk()
    SimulationGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
