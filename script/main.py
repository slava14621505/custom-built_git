import json
import hashlib
import shutil
from pathlib import Path
from colorama import Fore, Style
from datetime import datetime


class Proj:
    def __init__(self):
        self.author = None
        self.email = None
        self.indx_full_path = None
        self.commit_full_path = None
        self.folder_version_full_path = None
        self.new_file = None
        self.changes_true = False

    def check_user_input(self, user_input):
        if user_input in commands:
            commands[user_input][0]()
        else:
            print(Fore.RED + 'command is not valid' + Style.RESET_ALL)

    def help(self):
        for key, value in commands.items():
            print(Fore.GREEN + key, Fore.CYAN + value[1] + Style.RESET_ALL)

    def init_project(self):
        print(Fore.CYAN + 'enter the author name' + Style.RESET_ALL)
        self.author = str(input())
        print(Fore.CYAN + 'enter your email' + Style.RESET_ALL)
        self.email = str(input())
        new_project = Path('.proj')
        if new_project.exists():
            print(Fore.RED + 'the folder already exists' + Style.RESET_ALL)
        else:
            new_project.mkdir(exist_ok=True)
            full_path = new_project.resolve()
            self.creation_of_service_files(full_path)
            print(Fore.CYAN + 'folder created' + Style.RESET_ALL)

    def creation_of_service_files(self, full_path):
        self.indx_full_path = full_path / 'indx.txt'
        self.commit_full_path = full_path / 'commit.txt'
        self.indx_full_path.touch()
        self.commit_full_path.touch()
        self.folder_version_full_path = full_path / 'version'
        self.folder_version_full_path.mkdir(exist_ok=True)

    def check_hash(self, path):
        with open(self.indx_full_path, 'r', encoding='utf-8') as file:
            try:
                data = json.load(file)
            except:
                return True
        for key, value in data.items():
            if str(key) == str(path):
                if self.hash_calculation(path) == value:
                    return False
        return True

    def bypassing_the_system(self):
        root = Path('.')
        for path in root.rglob('*'):
            if '.proj' in path.parts:
                continue
            if path.is_file():
                if self.check_hash(path):
                    self.new_file = path
                    self.changes_true = True

    def status(self):
        self.bypassing_the_system()
        if self.changes_true:
            print_new_file = Fore.RED + str(self.new_file) + Fore.CYAN
            print(Fore.CYAN + f'there are changes in the file: {print_new_file}. execute command', Fore.GREEN + '"commit"' + Style.RESET_ALL)
        else:
            print(Fore.CYAN + 'no changes' + Style.RESET_ALL)

    def commit(self):
        if self.changes_true:
            sha1 = self.hash_calculation(self.new_file)
            self.update_index(sha1)
            self.update_commit(sha1)
            self.version_saving(sha1)
            print(Fore.CYAN + 'commit saved' + Style.RESET_ALL)
            self.changes_true = False
        else:
            print(Fore.CYAN + 'no changes' + Style.RESET_ALL)

    def hash_calculation(self, file_path):
        sha1 = hashlib.sha1()
        with open(file_path, 'rb') as file:
            while chunk := file.read(8192):
                sha1.update(chunk)
        return sha1.hexdigest()

    def update_index(self, sha1):
        with open(self.indx_full_path, 'r', encoding='utf-8') as file:
            try:
                data = json.load(file)
            except:
                data = {}
        data = {str(self.new_file): sha1}
        with open(self.indx_full_path, 'w', encoding='utf-8') as file:
            json.dump(data, file)

    def update_commit(self, sha1):
        print(Fore.CYAN + 'enter a comment for the commit' + Style.RESET_ALL)
        user_commit = str(input())
        with open(self.commit_full_path, 'a', encoding='utf-8') as file:
            file.write(f'{Fore.CYAN}commit: {Fore.GREEN}{sha1}\n'
                       f'{Fore.CYAN}author name: {Fore.GREEN}{self.author}{Fore.CYAN}, email: {Fore.GREEN}{self.email}\n'
                       f'{Fore.CYAN}date: {Fore.GREEN}{str(datetime.now())}\n'
                       f'{Fore.CYAN}comment: {Fore.YELLOW}{user_commit}\n\n\n' + Style.RESET_ALL)

    def version_saving(self, sha1):
        copy_file = self.folder_version_full_path / sha1
        shutil.copy(self.new_file, copy_file)

    def log(self):
        with open(self.commit_full_path, 'r', encoding='utf-8') as file:
            print(file.read())


obj_proj = Proj()
commands = {
    'help': (obj_proj.help, '-- list of commands'),
    'init project': (obj_proj.init_project, '-- creating a new project'),
    'status': (obj_proj.status, '-- check file status'),
    'commit': (obj_proj.commit, '-- record changes'),
    'log': (obj_proj.log, '-- viewing commit history')
}

print(Fore.CYAN + 'to create a project, enter', Fore.GREEN + '"init project"', Fore.CYAN +'; to view the list of commands, enter', Fore.GREEN + '"help"' + Style.RESET_ALL)

while True:
    user_input = str(input())
    obj_proj.check_user_input(user_input)
