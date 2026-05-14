import ftplib
import json
import locale
import tkinter as tk
from tkinter import ttk, messagebox

config_lang = {}


class FTPError(Exception):
    pass

class FTPManager:
    def __init__(self, ip, login, password):
        self.ip = ip
        self.login = login
        self.password = password
        self.ftp = None
        self.connect()

    def connect(self):
        try:
            if self.ftp:
                self.close()
            self.ftp = ftplib.FTP()
            self.ftp.connect(self.ip)
            self.ftp.login(self.login, self.password)
            return True
        except ftplib.all_errors as e:
            raise FTPError(f"Ошибка подключения: {e}")

    def close(self):
        try:
            if self.ftp:
                self.ftp.quit()
                self.ftp.close()
        except:
            pass

    def download_file(self, remote_path, local_path):
        with open(local_path, 'wb') as f:
            self.ftp.retrbinary(f'RETR {remote_path}', f.write)

    def get_json(self, remote_path):
        data = []
        self.ftp.retrbinary(f'RETR {remote_path}', data.append)
        return json.loads(b''.join(data).decode())


def main_menu():
    def load_config():
        config_client = read("config.json")

        try:
            ftp_manager = FTPManager(config_client['ip'], config_client['login'], config_client['password'])
            config_ftp = ftp_manager.get_json("/FTPModpackUpdater/config.json")
            ftp_manager.close()

            label_name_ftp.configure(text=f"Название сборки: {config_ftp.get('name')}")
            label_minecraft_ver_ftp.configure(text=f"Версия Minecraft: {config_ftp.get('game_version')}")
            label_modpack_ver_ftp.configure(text=f"Версия Сборки: {config_ftp.get('modpack_version')}")

            label_name_client.configure(text=f"Название сборки: {config_client.get('name')}")
            label_minecraft_ver_client.configure(text=f"Версия Minecraft: {config_client.get('game_version')}")
            label_modpack_ver_client.configure(text=f"Версия Сборки: {config_client.get('modpack_version')}")
        except FTPError as e:
            label_status.configure(text=f"Статус: Произошла ошибка: {e}", foreground="red")

    window = tk.Tk()
    # indow.iconphoto(True, tk.PhotoImage(file="GUI\\Image\\icon.png"))
    window.minsize(400, 350)
    window.title("FTP Modpack Updater - Главное меню")

    frame1 = ttk.LabelFrame(window, text="Серверные данные")
    frame1.pack(fill="x", padx=5, pady=5)

    label_name_ftp = ttk.Label(frame1, text="Название сборки: ")
    label_name_ftp.pack(fill="x", padx=5, pady=5)

    label_minecraft_ver_ftp = ttk.Label(frame1, text="Версия Minecraft: ")
    label_minecraft_ver_ftp.pack(fill="x", padx=5, pady=5)

    label_modpack_ver_ftp = ttk.Label(frame1, text="Версия Сборки: ")
    label_modpack_ver_ftp.pack(fill="x", padx=5, pady=5)

    frame = ttk.LabelFrame(window, text="Локальные данные")
    frame.pack(fill="x", padx=5, pady=5)

    label_name_client = ttk.Label(frame, text="Название сборки: ")
    label_name_client.pack(fill="x", padx=5, pady=5)

    label_minecraft_ver_client = ttk.Label(frame, text="Версия Minecraft: ")
    label_minecraft_ver_client.pack(fill="x", padx=5, pady=5)

    label_modpack_ver_client = ttk.Label(frame, text="Версия Сборки: ")
    label_modpack_ver_client.pack(fill="x", padx=5, pady=5)

    button = ttk.Button(window, text="Обновить")
    button.pack(fill="x", padx=5, pady=5)

    label_status = ttk.Label(window, text="Статус: Ожидание")
    label_status.pack(fill="x", padx=5, pady=5)

    load_config()

    window.mainloop()



def create_config_menu():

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
            with open('config.json', 'w', encoding='utf-8') as file:
                json.dump(data, file, ensure_ascii=False, indent=4)
            messagebox.showinfo("Информация", "Успешно!")
            window.destroy()

        ip = ftp_entries["ip_entry"].get()
        login = ftp_entries["login_entry"].get()
        password = ftp_entries["password_entry"].get()
        minecraft_dir = client_entries["minecraft_entry"].get()

        if ip != "" and minecraft_dir != "":
            try:
                ftp_manager = FTPManager(ip, login, password)
                ftp_manager.close()
                save()
            except FTPError as e:
                label_status.configure(text=f"Статус: {e}", foreground="red")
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
    read("config.json")
    main_menu()
except FileNotFoundError:
    set_lang(locale.getlocale()[0][:2])
    print(config_lang["SelectedLanguage"])
    print(config_lang["NotFoundClientConfig"])
    create_config_menu()