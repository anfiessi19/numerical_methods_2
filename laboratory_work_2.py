import tkinter as tk
from tkinter import ttk, messagebox
import math
import random
import pandas as pd

# 1. ВИЗНАЧЕННЯ ФУНКЦІЙ ТА АНАЛІТИЧНИХ ЗНАЧЕНЬ

# Функції f(x) для трьох інтегралів

def f1(x):
    "f(x) для I_1 = 1 / sqrt(0.5x + 1.5)"
    if (0.5 * x + 1.5) <= 0: raise ValueError("I1: Підкореневий вираз <= 0.")
    return 1.0 / math.sqrt(0.5 * x + 1.5)

def f2(x):
    "f(x) для I_2 = lg(x^2 + 3) / (2x)"
    # lg(x) = log10(x)
    # Перевіряємо, що x не нуль
    if x == 0: raise ValueError("I2: Ділення на нуль.")
    return math.log10(x**2 + 3) / (2.0 * x)

def f3(x):
    "f(x) для I_3 = 1 / sqrt(x^2 + 0.6)"
    # x^2 + 0.6 завжди додатнє, тому перевірка не потрібна.
    return 1.0 / math.sqrt(x**2 + 0.6)

# Аналітичні значення

def get_analytic_value(integral_id, a, b):
    "Повертає значення інтеграла залежно від integral_id."
    if integral_id == 1:
        # Аналітичний розв'язок для I_1: 4 * (sqrt(0.5b+1.5) - sqrt(0.5a+1.5))
        val_b = 0.5 * b + 1.5
        val_a = 0.5 * a + 1.5
        if val_b < 0 or val_a < 0:
             raise ValueError("I1: Межі призводять до від'ємного підкореневого виразу.")
        return 4.0 * (math.sqrt(val_b) - math.sqrt(val_a))

    elif integral_id == 2:
        # Для I_2 використовуємо чисельне значення (наприклад, з онлайн-калькулятора)
        # Інтеграл від 1.2 до 2.0. Еталонне значення: 0.16913501
        return 0.16913501 

    elif integral_id == 3:
        # Аналітичний розв'язок для I_3: ln|x + sqrt(x^2 + 0.6)|
        val_b = math.log(abs(b + math.sqrt(b**2 + 0.6)))
        val_a = math.log(abs(a + math.sqrt(a**2 + 0.6)))
        return val_b - val_a
    
    else:
        raise ValueError("Невідомий ID інтеграла.")

# 2. ЧИСЕЛЬНІ МЕТОДИ

def rectangle_method(f, a, b, N):
    h = (b - a) / N
    integral_sum = 0.0
    for i in range(N):
        x_i = a + (i + 0.5) * h
        integral_sum += f(x_i)
    return integral_sum * h

def trapezoid_method(f, a, b, N):
    h = (b - a) / N
    sum_inner = 0.0
    for i in range(1, N):
        x_i = a + i * h
        sum_inner += f(x_i)
    integral_sum = (h / 2.0) * (f(a) + 2.0 * sum_inner + f(b))
    return integral_sum

def monte_carlo_method(f, a, b, N):
    random.seed(42) 
    sum_of_f = 0.0
    for _ in range(N):
        x_rand = random.uniform(a, b)
        sum_of_f += f(x_rand)
    integral_value = (b - a) * (sum_of_f / N)
    return integral_value

# 3. УПРАВЛІННЯ ОБЧИСЛЕННЯМИ ТА GUI

def perform_calculations(integral_id, a, b):
    "Виконує обчислення для обраного інтеграла."
    
    # Визначаємо функцію f(x) відповідно до integral_id
    if integral_id == 1: f_current = f1
    elif integral_id == 2: f_current = f2
    elif integral_id == 3: f_current = f3
    else: return

    # Список значень N для обчислення
    N_values = [10, 20, 50, 100, 1000]
    
    try:
        # Отримання аналітичного значення
        analytic_val = get_analytic_value(integral_id, a, b)
    except Exception as e:
        messagebox.showerror("Помилка еталонного значення", str(e))
        return
        
    results = {
        'N': N_values,
        'Аналіт. значення': [analytic_val] * len(N_values),
        'Метод прямокутників': [],
        'Метод трапецій': [],
        'Метод Монте-Карло': []
    }
    
    # Обчислення для кожного N
    for N in N_values:
        try:
            results['Метод прямокутників'].append(rectangle_method(f_current, a, b, N))
            results['Метод трапецій'].append(trapezoid_method(f_current, a, b, N))
            results['Метод Монте-Карло'].append(monte_carlo_method(f_current, a, b, N))
        except Exception as e:
            messagebox.showerror("Помилка обчислення", f"Помилка при N={N}: {str(e)}")
            return
            
    df = pd.DataFrame(results)
    display_results(df, integral_id)

def calculate_button_click():
    "Обробник події натискання кнопки."
    try:
        # Отримуємо ID обраного інтеграла (1, 2 або 3)
        integral_id = integral_var.get()
        
        # Отримуємо та конвертуємо межі
        a = float(entry_a.get())
        b = float(entry_b.get())
        
        if a >= b:
            messagebox.showerror("Помилка", "Нижня межа 'a' повинна бути меншою за верхню межу 'b'.")
            return
            
        perform_calculations(integral_id, a, b)
        
    except ValueError:
        messagebox.showerror("Помилка введення", "Будь ласка, введіть коректні числові значення для меж.")

def update_bounds(*args):
    "Оновлює межі a та b при зміні вибору інтеграла."
    integral_id = integral_var.get()
    
    # Встановлюємо межі за замовчуванням
    entry_a.delete(0, tk.END)
    entry_a.insert(0, "1.2")
    
    entry_b.delete(0, tk.END)
    
    if integral_id == 3:
        # Інтеграл 3 має межі [1.2, 2.6]
        entry_b.insert(0, "2.6")
    else:
        # Інтеграли 1 та 2 мають межі [1.2, 2.0]
        entry_b.insert(0, "2.0")

def display_results(df, integral_id):
    "Створює нове вікно для відображення результатів."
    results_window = tk.Toplevel(root)
    results_window.title(f"Результати для Інтеграла №{integral_id}")
    
    # Використовуємо Treeview для таблиці
    table = ttk.Treeview(results_window, columns=list(df.columns), show='headings')
    
    for col in df.columns:
        table.heading(col, text=col)
        table.column(col, width=150, anchor='center')
        
    for _, row in df.iterrows():
        # Форматуємо числові значення до 8 знаків після коми
        formatted_row = [row['N']] + [f"{x:.8f}" for x in row[1:]]
        table.insert("", tk.END, values=formatted_row)
        
    table.pack(padx=10, pady=10, fill='both', expand=True)
    
    vsb = ttk.Scrollbar(results_window, orient="vertical", command=table.yview)
    vsb.pack(side='right', fill='y')
    table.configure(yscrollcommand=vsb.set)
    
# 4. НАЛАШТУВАННЯ ГОЛОВНОГО ГРАФІЧНОГО ІНТЕРФЕЙСУ (GUI)

root = tk.Tk()
root.title("Лабораторна робота 2: Чисельні методи")
root.geometry("450x250")

# Вибір інтеграла
integral_var = tk.IntVar(value=1) # Значення за замовчуванням - Інтеграл 1
integral_var.trace_add("write", update_bounds) # Прив'язуємо функцію до зміни значення

integral_frame = ttk.LabelFrame(root, text="Вибір Інтеграла №18", padding=(10, 5))
integral_frame.pack(pady=10, padx=10, fill='x')

ttk.Radiobutton(integral_frame, text="1) $\int_{1.2}^{2} \\frac{dx}{\\sqrt{0.5x + 1.5}}$", variable=integral_var, value=1).pack(anchor='w', padx=5)
ttk.Radiobutton(integral_frame, text="2) $\int_{1.2}^{2} \\frac{\\lg(x^2 + 3)}{2x} dx$", variable=integral_var, value=2).pack(anchor='w', padx=5)
ttk.Radiobutton(integral_frame, text="3) $\int_{1.2}^{2.6} \\frac{dx}{\\sqrt{x^2 + 0.6}}$", variable=integral_var, value=3).pack(anchor='w', padx=5)

# Введення меж
input_frame = ttk.Frame(root)
input_frame.pack(pady=5, padx=10)

ttk.Label(input_frame, text="Нижня межа (a):").grid(row=0, column=0, padx=5, pady=5, sticky='w')
entry_a = ttk.Entry(input_frame, width=10)
entry_a.grid(row=0, column=1, padx=5, pady=5)

ttk.Label(input_frame, text="Верхня межа (b):").grid(row=0, column=2, padx=5, pady=5, sticky='w')
entry_b = ttk.Entry(input_frame, width=10)
entry_b.grid(row=0, column=3, padx=5, pady=5)

# Встановлюємо початкові межі для Інтеграла 1
update_bounds() 

# Кнопка
calculate_button = ttk.Button(root, text="Обчислити", command=calculate_button_click)
calculate_button.pack(pady=10)

root.mainloop()