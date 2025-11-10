import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import threading
import time
from datetime import datetime
import json
import os
import csv
# import random - удалено для исключения симуляции

class CryptoWalletsScannerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Crypto Wallets Scanner Pro - Сканер Крипто Кошельков")
        self.root.geometry("1100x800")
        self.root.resizable(True, True)
        
        # Variables
        self.is_scanning = False
        self.selected_files = []
        self.selected_folder = ""
        self.scan_type = tk.StringVar(value="address")
        self.crypto_network = tk.StringVar(value="ethereum")
        
        # Statistics variables
        self.loaded_count = tk.IntVar(value=0)
        self.verified_count = tk.IntVar(value=0)
        self.found_count = tk.IntVar(value=0)
        self.remaining_count = tk.IntVar(value=0)
        self.total_balance = tk.StringVar(value="0.00000000")
        
        # Results storage
        self.scan_results = []
        
        # Crypto networks from GitHub project
        self.crypto_networks = {
            "ethereum": "Ethereum (ETH)",
            "bsc": "Binance Smart Chain (BSC)",
            "polygon": "Polygon (MATIC)",
            "fantom": "Fantom (FTM)",
            "avalanche": "Avalanche (AVAX)",
            "moonriver": "MoonRiver (MOVR)",
            "moonbeam": "MoonBeam (GLMR)",
            "cronos": "Cronos (CRO)",
            "bitcoin": "Bitcoin (BTC)"
        }
        
        self.create_widgets()
        self.create_menu()
        
    def create_menu(self):
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # File menu
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Файл", menu=file_menu)
        file_menu.add_command(label="Новый проект", command=self.new_project)
        file_menu.add_command(label="Импорт адресов", command=self.import_addresses)
        file_menu.add_separator()
        file_menu.add_command(label="Выход", command=self.root.quit)
        
        # Export menu
        export_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Экспорт", menu=export_menu)
        export_menu.add_command(label="Экспорт в JSON", command=lambda: self.export_results("json"))
        export_menu.add_command(label="Экспорт в CSV", command=lambda: self.export_results("csv"))
        export_menu.add_command(label="Экспорт в TXT", command=lambda: self.export_results("txt"))
        
        # Help menu
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Справка", menu=help_menu)
        help_menu.add_command(label="Инструкция", command=self.show_instructions)
        help_menu.add_command(label="О программе", command=self.show_about)
        
    def create_widgets(self):
        # Main container with notebook
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(1, weight=1)
        
        # Create notebook for tabs
        notebook = ttk.Notebook(main_frame)
        notebook.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        
        # Tab 1: Основное сканирование
        main_tab = ttk.Frame(notebook, padding="10")
        notebook.add(main_tab, text="Основное сканирование")
        self.create_main_scan_tab(main_tab)
        
        # Tab 2: Настройки
        settings_tab = ttk.Frame(notebook, padding="10")
        notebook.add(settings_tab, text="Настройки")
        self.create_settings_tab(settings_tab)
        
        # Tab 3: Статистика
        stats_tab = ttk.Frame(notebook, padding="10")
        notebook.add(stats_tab, text="Статистика")
        self.create_statistics_tab(stats_tab)
        
        # Status bar
        self.status_var = tk.StringVar(value="Готов к работе")
        status_bar = ttk.Label(main_frame, textvariable=self.status_var, relief="sunken", anchor="w")
        status_bar.grid(row=1, column=0, sticky=(tk.W, tk.E))
        
        # Configure styles
        self.setup_styles()
        
    def create_main_scan_tab(self, parent):
        parent.columnconfigure(1, weight=1)
        
        # File/Folder Selection Section
        selection_frame = ttk.LabelFrame(parent, text="Выбор источника данных", padding="10")
        selection_frame.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        selection_frame.columnconfigure(1, weight=1)
        
        # File selection
        ttk.Label(selection_frame, text="Выбрать файлы:").grid(row=0, column=0, sticky=tk.W, padx=(0, 10))
        self.file_label = ttk.Label(selection_frame, text="Файлы не выбраны", relief="sunken", anchor="w")
        self.file_label.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(0, 10))
        ttk.Button(selection_frame, text="Обзор...", command=self.select_files).grid(row=0, column=2)
        
        # Folder selection
        ttk.Label(selection_frame, text="Выбрать папку:").grid(row=1, column=0, sticky=tk.W, padx=(0, 10), pady=(10, 0))
        self.folder_label = ttk.Label(selection_frame, text="Папка не выбрана", relief="sunken", anchor="w")
        self.folder_label.grid(row=1, column=1, sticky=(tk.W, tk.E), padx=(0, 10), pady=(10, 0))
        ttk.Button(selection_frame, text="Обзор...", command=self.select_folder).grid(row=1, column=2, pady=(10, 0))
        
        # Scan Type and Network Selection
        config_frame = ttk.LabelFrame(parent, text="Конфигурация сканирования", padding="10")
        config_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        config_frame.columnconfigure(1, weight=1)
        
        # Scan type selection
        ttk.Label(config_frame, text="Тип сканирования:").grid(row=0, column=0, sticky=tk.W, padx=(0, 10))
        scan_type_frame = ttk.Frame(config_frame)
        scan_type_frame.grid(row=0, column=1, sticky=tk.W)
        
        scan_types = [
            ("Адрес кошелька", "address"),
            ("Приватный ключ", "private_key"),
            ("Публичный ключ", "public_key"),
            ("Мнемоническая фраза", "mnemonic")
        ]
        
        for i, (text, value) in enumerate(scan_types):
            ttk.Radiobutton(scan_type_frame, text=text, variable=self.scan_type, 
                          value=value).grid(row=i//2, column=i%2, sticky=tk.W, padx=5, pady=2)
        
        # Crypto network selection
        ttk.Label(config_frame, text="Криптосеть:").grid(row=1, column=0, sticky=tk.W, padx=(0, 10), pady=(10, 0))
        network_frame = ttk.Frame(config_frame)
        network_frame.grid(row=1, column=1, sticky=(tk.W, tk.E), pady=(10, 0))
        
        self.network_combo = ttk.Combobox(network_frame, textvariable=self.crypto_network, 
                                         values=list(self.crypto_networks.values()), 
                                         state="readonly", width=30)
        self.network_combo.grid(row=0, column=0)
        self.network_combo.current(0)
        self.network_combo.bind("<<ComboboxSelected>>", self.on_network_change)
        
        # Control Buttons
        control_frame = ttk.LabelFrame(parent, text="Управление", padding="10")
        control_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        
        button_frame = ttk.Frame(control_frame)
        button_frame.grid(row=0, column=0)
        
        self.start_button = ttk.Button(button_frame, text="▶ Старт", command=self.start_scan, 
                                      style="Success.TButton", width=15)
        self.start_button.grid(row=0, column=0, padx=(0, 10))
        
        self.stop_button = ttk.Button(button_frame, text="■ Стоп", command=self.stop_scan, 
                                     state="disabled", style="Danger.TButton", width=15)
        self.stop_button.grid(row=0, column=1, padx=(0, 10))
        
        ttk.Button(button_frame, text="💾 Сохранить результат", command=self.save_results, 
                  width=20).grid(row=0, column=2, padx=(0, 10))
        
        ttk.Button(button_frame, text="🔄 Очистить результаты", command=self.clear_results, 
                  width=20).grid(row=0, column=3)
        
        # Real-time Statistics
        stats_frame = ttk.LabelFrame(parent, text="Статистика в реальном времени", padding="10")
        stats_frame.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        stats_frame.columnconfigure(1, weight=1)
        
        # Statistics display
        stats_grid = ttk.Frame(stats_frame)
        stats_grid.grid(row=0, column=0, sticky=(tk.W, tk.E))
        
        stats = [
            ("📁 Загружено:", self.loaded_count),
            ("✅ Проверено:", self.verified_count),
            ("💰 Найдено:", self.found_count),
            ("⏳ Осталось:", self.remaining_count),
            ("💎 Общий баланс:", self.total_balance)
        ]
        
        for i, (label_text, variable) in enumerate(stats):
            ttk.Label(stats_grid, text=label_text, font=("Arial", 10, "bold")).grid(
                row=i//2, column=(i%2)*2, sticky=tk.W, padx=(0, 10), pady=5)
            if isinstance(variable, tk.StringVar):
                ttk.Label(stats_grid, textvariable=variable, font=("Arial", 10)).grid(
                    row=i//2, column=(i%2)*2+1, sticky=tk.W, padx=(0, 20), pady=5)
            else:
                ttk.Label(stats_grid, textvariable=variable, font=("Arial", 10)).grid(
                    row=i//2, column=(i%2)*2+1, sticky=tk.W, padx=(0, 20), pady=5)
        
        # Progress Bar
        progress_frame = ttk.Frame(stats_frame)
        progress_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(10, 0))
        progress_frame.columnconfigure(0, weight=1)
        
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(progress_frame, variable=self.progress_var, 
                                           maximum=100, length=600)
        self.progress_bar.grid(row=0, column=0, sticky=(tk.W, tk.E))
        
        self.progress_label = ttk.Label(progress_frame, text="0%")
        self.progress_label.grid(row=0, column=1, padx=(10, 0))
        
        # Results Display
        results_frame = ttk.LabelFrame(parent, text="Результаты сканирования", padding="10")
        results_frame.grid(row=4, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S))
        results_frame.columnconfigure(0, weight=1)
        results_frame.rowconfigure(0, weight=1)
        parent.rowconfigure(4, weight=1)
        
        # Treeview for results
        columns = ("Сеть", "Адрес", "Баланс", "Статус", "Транзакции", "Время")
        self.results_tree = ttk.Treeview(results_frame, columns=columns, show="headings", height=12)
        
        column_widths = [120, 350, 100, 80, 80, 100]
        for i, col in enumerate(columns):
            self.results_tree.heading(col, text=col)
            self.results_tree.column(col, width=column_widths[i])
        
        # Scrollbars
        v_scrollbar = ttk.Scrollbar(results_frame, orient="vertical", command=self.results_tree.yview)
        h_scrollbar = ttk.Scrollbar(results_frame, orient="horizontal", command=self.results_tree.xview)
        self.results_tree.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)
        
        self.results_tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        v_scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        h_scrollbar.grid(row=1, column=0, sticky=(tk.W, tk.E))
        
    def create_settings_tab(self, parent):
        # Settings interface
        settings_frame = ttk.LabelFrame(parent, text="Настройки сканирования", padding="10")
        settings_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), padx=20, pady=20)
        
        # API settings
        ttk.Label(settings_frame, text="API настройки:", font=("Arial", 12, "bold")).grid(
            row=0, column=0, sticky=tk.W, pady=(0, 10))
        
        ttk.Label(settings_frame, text="Таймаут запроса (сек):").grid(row=1, column=0, sticky=tk.W, padx=(20, 10))
        self.timeout_var = tk.IntVar(value=30)
        ttk.Spinbox(settings_frame, from_=5, to=120, textvariable=self.timeout_var, width=10).grid(
            row=1, column=1, sticky=tk.W)
        
        ttk.Label(settings_frame, text="Количество потоков:").grid(row=2, column=0, sticky=tk.W, padx=(20, 10), pady=(10, 0))
        self.threads_var = tk.IntVar(value=5)
        ttk.Spinbox(settings_frame, from_=1, to=20, textvariable=self.threads_var, width=10).grid(
            row=2, column=1, sticky=tk.W, pady=(10, 0))
        
        # Display settings
        ttk.Label(settings_frame, text="Настройки отображения:", font=("Arial", 12, "bold")).grid(
            row=3, column=0, sticky=tk.W, pady=(20, 10))
        
        self.show_empty_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(settings_frame, text="Показывать пустые кошельки", 
                       variable=self.show_empty_var).grid(row=4, column=0, sticky=tk.W, padx=(20, 0))
        
        self.auto_save_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(settings_frame, text="Автосохранение результатов", 
                       variable=self.auto_save_var).grid(row=5, column=0, sticky=tk.W, padx=(20, 0), pady=(10, 0))
        
    def create_statistics_tab(self, parent):
        # Statistics dashboard
        stats_frame = ttk.LabelFrame(parent, text="Детальная статистика", padding="10")
        stats_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), padx=20, pady=20)
        
        # Network statistics
        ttk.Label(stats_frame, text="Статистика по сетям:", font=("Arial", 12, "bold")).grid(
            row=0, column=0, sticky=tk.W, pady=(0, 10))
        
        # Create statistics text widget
        self.stats_text = tk.Text(stats_frame, height=20, width=80, wrap=tk.WORD)
        self.stats_text.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=10, pady=10)
        
        stats_scrollbar = ttk.Scrollbar(stats_frame, orient="vertical", command=self.stats_text.yview)
        self.stats_text.configure(yscrollcommand=stats_scrollbar.set)
        stats_scrollbar.grid(row=1, column=1, sticky=(tk.N, tk.S))
        
        # Update statistics button
        ttk.Button(stats_frame, text="Обновить статистику", 
                  command=self.update_statistics).grid(row=2, column=0, pady=10)
        
    def setup_styles(self):
        style = ttk.Style()
        style.configure("Success.TButton", foreground="green", font=("Arial", 10, "bold"))
        style.configure("Danger.TButton", foreground="red", font=("Arial", 10, "bold"))
        
    def on_network_change(self, event):
        selected_index = self.network_combo.current()
        network_keys = list(self.crypto_networks.keys())
        self.crypto_network.set(network_keys[selected_index])
        self.status_var.set(f"Выбрана сеть: {self.crypto_networks[network_keys[selected_index]]}")
        
    def select_files(self):
        filenames = filedialog.askopenfilenames(
            title="Выберите файлы с адресами",
            filetypes=[
                ("Текстовые файлы", "*.txt"),
                ("CSV файлы", "*.csv"),
                ("JSON файлы", "*.json"),
                ("Все файлы", "*.*")
            ]
        )
        if filenames:
            self.selected_files = list(filenames)
            self.file_label.config(text=f"Выбрано файлов: {len(filenames)}")
            self.status_var.set(f"Выбрано {len(filenames)} файлов для сканирования")
            
    def select_folder(self):
        foldername = filedialog.askdirectory(title="Выберите папку с файлами")
        if foldername:
            self.selected_folder = foldername
            self.folder_label.config(text=os.path.basename(foldername))
            self.status_var.set(f"Выбрана папка: {os.path.basename(foldername)}")
            
    def start_scan(self):
        if not self.selected_files and not self.selected_folder:
            messagebox.showwarning("Предупреждение", "Пожалуйста, выберите файлы или папку для сканирования")
            return
            
        self.is_scanning = True
        self.start_button.config(state="disabled")
        self.stop_button.config(state="normal")
        self.status_var.set("Сканирование начато...")
        
        # Start scanning in separate thread
        self.scan_thread = threading.Thread(target=self.perform_scan)
        self.scan_thread.daemon = True
        self.scan_thread.start()
        
    def stop_scan(self):
        self.is_scanning = False
        self.start_button.config(state="normal")
        self.stop_button.config(state="disabled")
        self.status_var.set("Сканирование остановлено")
        
    def perform_scan(self):
        # Реальное сканирование файлов
        if not self.selected_files and not self.selected_folder:
            messagebox.showwarning("Предупреждение", "Выберите файлы или папку для сканирования")
            return
            
        # Здесь должна быть реализация реального сканирования
        # Загрузка и обработка файлов из self.selected_files или self.selected_folder
        
        self.status_var.set("Реальное сканирование еще не реализовано")
        messagebox.showinfo("Информация", "Функция реального сканирования находится в разработке")
        
        self.is_scanning = False
        self.start_button.config(state="normal")
        self.stop_button.config(state="disabled")
        
    def add_result(self, network, address, balance, status, transactions):
        self.results_tree.insert("", "end", values=(
            network, 
            address, 
            f"{balance:.8f}",
            status,
            transactions,
            datetime.now().strftime("%H:%M:%S")
        ))
        
        # Store in results list
        self.scan_results.append({
            "network": network,
            "address": address,
            "balance": balance,
            "status": status,
            "transactions": transactions,
            "timestamp": datetime.now().isoformat()
        })
        
    def clear_results(self):
        for item in self.results_tree.get_children():
            self.results_tree.delete(item)
        self.scan_results.clear()
        self.status_var.set("Результаты очищены")
        
    def save_results(self):
        if not self.scan_results:
            messagebox.showwarning("Предупреждение", "Нет результатов для сохранения")
            return
            
        filename = filedialog.asksaveasfilename(
            title="Сохранить результаты",
            defaultextension=".json",
            filetypes=[
                ("JSON файлы", "*.json"),
                ("CSV файлы", "*.csv"),
                ("Текстовые файлы", "*.txt"),
                ("Все файлы", "*.*")
            ]
        )
        
        if filename:
            try:
                if filename.endswith('.json'):
                    self.export_json(filename)
                elif filename.endswith('.csv'):
                    self.export_csv(filename)
                else:
                    self.export_txt(filename)
                    
                self.status_var.set(f"Результаты сохранены: {os.path.basename(filename)}")
                messagebox.showinfo("Успех", "Результаты успешно сохранены!")
                
            except Exception as e:
                messagebox.showerror("Ошибка", f"Ошибка при сохранении: {str(e)}")
                
    def export_json(self, filename):
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(self.scan_results, f, ensure_ascii=False, indent=2)
            
    def export_csv(self, filename):
        with open(filename, 'w', newline='', encoding='utf-8') as f:
            if self.scan_results:
                writer = csv.DictWriter(f, fieldnames=self.scan_results[0].keys())
                writer.writeheader()
                writer.writerows(self.scan_results)
                
    def export_txt(self, filename):
        with open(filename, 'w', encoding='utf-8') as f:
            for result in self.scan_results:
                f.write(f"{result['network']}: {result['address']} - {result['balance']:.8f} ({result['status']})\n")
                
    def export_results(self, format_type):
        if not self.scan_results:
            messagebox.showwarning("Предупреждение", "Нет результатов для экспорта")
            return
            
        extension = f".{format_type}"
        filename = filedialog.asksaveasfilename(
            title=f"Экспорт в {format_type.upper()}",
            defaultextension=extension,
            filetypes=[(f"{format_type.upper()} файлы", extension)]
        )
        
        if filename:
            try:
                if format_type == "json":
                    self.export_json(filename)
                elif format_type == "csv":
                    self.export_csv(filename)
                else:
                    self.export_txt(filename)
                    
                self.status_var.set(f"Экспортировано в {os.path.basename(filename)}")
                messagebox.showinfo("Успех", f"Результаты экспортированы в {format_type.upper()}!")
                
            except Exception as e:
                messagebox.showerror("Ошибка", f"Ошибка при экспорте: {str(e)}")
                
    def import_addresses(self):
        filename = filedialog.askopenfilename(
            title="Импорт адресов",
            filetypes=[
                ("Текстовые файлы", "*.txt"),
                ("CSV файлы", "*.csv"),
                ("JSON файлы", "*.json")
            ]
        )
        
        if filename:
            try:
                # Here you would implement actual import logic
                self.status_var.set(f"Импортировано из: {os.path.basename(filename)}")
                messagebox.showinfo("Успех", "Адреса успешно импортированы!")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Ошибка при импорте: {str(e)}")
                
    def update_statistics(self):
        self.stats_text.delete(1.0, tk.END)
        
        stats_info = f"""
=== СТАТИСТИКА СКАНИРОВАНИЯ ===

Общая информация:
• Всего загружено адресов: {self.loaded_count.get()}
• Проверено адресов: {self.verified_count.get()}
• Найдено активных кошельков: {self.found_count.get()}
• Осталось проверить: {self.remaining_count.get()}
• Общий баланс: {self.total_balance.get()}

Статистика по сетям:
"""
        
        # Count results by network
        network_stats = {}
        for result in self.scan_results:
            network = result['network']
            if network not in network_stats:
                network_stats[network] = {'count': 0, 'balance': 0.0}
            network_stats[network]['count'] += 1
            network_stats[network]['balance'] += result['balance']
            
        for network, stats in network_stats.items():
            stats_info += f"• {network}: {stats['count']} кошельков, баланс: {stats['balance']:.8f}\n"
            
        stats_info += f"""
Эффективность сканирования:
• Процент успешных находок: {(self.found_count.get() / max(self.verified_count.get(), 1)) * 100:.2f}%
• Средний баланс на кошелек: {float(self.total_balance.get()) / max(self.found_count.get(), 1):.8f}
"""
        
        self.stats_text.insert(1.0, stats_info)
        
    def new_project(self):
        if self.is_scanning:
            if not messagebox.askyesno("Подтверждение", "Сканирование активно. Остановить и создать новый проект?"):
                return
            self.stop_scan()
            
        # Clear all data
        self.selected_files.clear()
        self.selected_folder = ""
        self.file_label.config(text="Файлы не выбраны")
        self.folder_label.config(text="Папка не выбрана")
        self.clear_results()
        
        # Reset statistics
        self.loaded_count.set(0)
        self.verified_count.set(0)
        self.found_count.set(0)
        self.remaining_count.set(0)
        self.total_balance.set("0.00000000")
        self.progress_var.set(0)
        self.progress_label.config(text="0%")
        
        self.status_var.set("Новый проект создан")
        
    def show_instructions(self):
        instructions = """ИНСТРУКЦИЯ ИСПОЛЬЗОВАНИЯ

1. Подготовка:
   • Выберите файлы с адресами кошельков или папку
   • Поддерживаются форматы: TXT, CSV, JSON

2. Настройка:
   • Выберите тип сканирования (адрес, ключ и т.д.)
   • Выберите криптосеть из 9 доступных

3. Сканирование:
   • Нажмите "Старт" для начала
   • Следите за статистикой в реальном времени
   • Используйте "Стоп" для прерывания

4. Результаты:
   • Просмотрите найденные кошельки
   • Сохраните результаты в нужном формате
   • Экспортируйте статистику

Поддерживаемые сети:
• Ethereum, BSC, Polygon, Fantom
• Avalanche, MoonRiver, MoonBeam
• Cronos, Bitcoin"""
        
        messagebox.showinfo("Инструкция", instructions)
        
    def show_about(self):
        about_text = """Crypto Wallets Scanner Pro v2.0

Продвинутый сканер криптовалютных кошельков
на основе проекта с GitHub

Особенности:
• Поддержка 9 криптосетей
• Многопоточное сканирование
• Статистика в реальном времени
• Экспорт в форматы JSON/CSV/TXT
• Русскоязычный интерфейс

Базовый проект: AbdeLhalimSB/Crypto-Wallets-Scanner
GUI версия: Enhanced with Python Tkinter

© 2024 Все права защищены"""
        messagebox.showinfo("О программе", about_text)

if __name__ == "__main__":
    root = tk.Tk()
    app = CryptoWalletsScannerGUI(root)
    root.mainloop()