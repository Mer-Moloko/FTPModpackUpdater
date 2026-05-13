import ftplib
import json
import locale
import tkinter as tk
from ftplib import FTP
from tkinter import ttk

config_client = {}
config_server = {}
config_lang = {}

def main_menu():
    ip = config_client['ip']
    login = config_client['login']
    password = config_client['password']


    try:
        ftp = FTP()
        ftp.connect(ip)
        ftp.login(login, password)
        data = []
        ftp.retrbinary('RETR /FTPModpackUpdater/config.json', data.append)
        cfg = json.loads(b''.join(data).decode())

        ftp.quit()
        ftp.close()
    except ftplib.all_errors as e:
        return str(e).split()[0]



    config_ftp = cfg
    name_ftp = config_ftp["name"]
    game_version_ftp = config_ftp["game_version"]
    modpack_version_ftp = config_ftp["modpack_version"]

    name_client = config_client["name"]
    game_version_client = config_client["game_version"]
    modpack_version_client = config_client["modpack_version"]

    window = tk.Tk()
    window.iconphoto(True, tk.PhotoImage(file="GUI\\Image\\icon.png"))
    window.minsize(400, 350)
    window.title("FTP Modpack Updater - Главное меню")

    def create_label(labels, frames):
        for label, text in labels:
            label = ttk.Label(frames, text=text)
            label.pack(fill="x", padx=5, pady=5)

    frame1 = ttk.LabelFrame(window, text="Серверные данные")
    frame1.pack(fill="x", padx=5, pady=5)
    create_label([
        ("label_name", f"Название сборки: {name_ftp}"),
        ("label_minecraft_ver", f"Версия Minecraft: {game_version_ftp}"),
        ("label_modpack_ver", f"Версия Сборки: {modpack_version_ftp}"),
    ], frame1)


    frame = ttk.LabelFrame(window, text="Локальные данные")
    frame.pack(fill="x", padx=5, pady=5)
    create_label([
        ("label_name", f"Название сборки: {name_client}"),
        ("label_minecraft_ver", f"Версия Minecraft: {game_version_client}"),
        ("label_modpack_ver", f"Версия Сборки: {modpack_version_client}"),
    ], frame)



    button = ttk.Button(text="Обновить")
    button.pack(fill="x", padx=5, pady=5)

    label_status = ttk.Label(window,text="Статус: Ожидание")
    label_status.pack(fill="x", padx=5, pady=5)



    window.mainloop()

def create_config_menu():
    def test_ftp_connection(ip, login, password):
        label_status.configure(text="Статус: попытка подключения к FTP")
        try:
            ftp = FTP()
            ftp.connect(ip)
            ftp.login(login, password)
            ftp.close()
            return ftp.getwelcome().split()[0]
        except ftplib.all_errors as e:
            return str(e).split()[0]


    def create_entries(fields, frames):
        entries = {}
        for label_text, key in fields:
            panel = ttk.Frame(frame)
            label = ttk.Label(panel, text=label_text, width=15)
            entry = ttk.Entry(panel)
            entries[key] = entry

            label.pack(side="left", padx=(0, 5))
            entry.pack(side="right", fill="x", expand=True, padx=5, pady=5)
            panel.pack(fill="x", pady=2)
        return entries

    window = tk.Tk()
    window.iconphoto(True, tk.PhotoImage(file="GUI\\Image\\icon.png"))
    window.title("FTP Modpack Updater - Создание конфигурации")
    window.minsize(400, 300)

    frame = ttk.LabelFrame(window, text="Настройки FTP")
    frame.pack(fill="x", padx=10, pady=10)

    ftp_entries = create_entries([
        ("Айпи:", "ip_entry"),
        ("Логин:", "login_entry"),
        ("Пароль:", "password_entry")
    ], frame)

    frame1 = ttk.LabelFrame(window, text="Настройки клиента")
    frame1.pack(fill="x", padx=10, pady=10)

    client_entries = create_entries([
        ("Папка Minecraft:", "minecraft_entry"),
    ], frame1)

    def save_config():
        def save():
            data = {
                "ip": ip,
                "login": login,
                "password": password,
                "minecraft_dir": minecraft_dir
            }

            with open('Langs/config.json', 'w', encoding='utf-8') as file:
                json.dump(data, file, ensure_ascii=False, indent=4)

        ip = ftp_entries["ip_entry"].get()
        login = ftp_entries["login_entry"].get()
        password = ftp_entries["password_entry"].get()
        minecraft_dir = client_entries["minecraft_entry"].get()

        if ip != "" and minecraft_dir != "":
            status = test_ftp_connection(ip, login, password)
            print(status)

            if status == "220":
                label_status.configure(text="Статус: Успешно", foreground="green")
                save()
            elif status == "530":
                label_status.configure(text="Статус: Неверное имя пользователя или пароль.", foreground="red")
            else:
                label_status.configure(text=f"Статус: Ошибка подключения", foreground="red")

        else:
            label_status.configure(text="Статус: Заполните поля", foreground="red")

    button = ttk.Button(window, text="Сохранить", command=save_config)
    button.pack(fill="x", padx=10, pady=10)

    label_status = ttk.Label(text="Статус: Ожидание")
    label_status.pack(fill="x", padx=10, pady=10)

    window.mainloop()

def read(name):
    file = open(name, encoding="utf-8")
    data = json.load(file)
    file.close()
    return data

def set_lang(lang):
    global config_lang
    try:
        config_lang = read("Langs\\"+lang+".lng")
    except FileNotFoundError:
        print("No lang found, the program cannot be started")
        exit(1)
try:
    config_client = read("config.json")
    main_menu()
except FileNotFoundError:
    set_lang(locale.getlocale()[0][:2])
    print(config_lang["SelectedLanguage"])
    print(config_lang["NotFoundClientConfig"])
    create_config_menu()