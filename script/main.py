import json
import hashlib
import shutil
from pathlib import Path
from colorama import Fore, Style
from datetime import datetime


class Proj:
    def __init__(self):
        self.new_project = Path('.proj')
        self.full_path = self.new_project.resolve()
        self.indx_full_path = self.full_path / 'indx.txt'
        self.commit_full_path = self.full_path / 'commit.txt'
        self.history_full_path = self.full_path / 'history.txt'
        self.branches_full_path = self.full_path / 'branches.txt'
        self.head_file_path = self.full_path / 'HEAD.txt'
        self.folder_version_full_path = self.full_path / 'version'
        self.name_branch = 'main'
        self.author = None
        self.email = None
        self.new_file = []
        self.head = None
        if self.new_project.exists():
            if self.head_file_path.exists():
                saved_branch = self.head_file_path.read_text(encoding='utf-8').strip()
                if saved_branch:
                    self.name_branch = saved_branch
            if self.branches_full_path.exists():
                try:
                    branches = json.loads(self.branches_full_path.read_text(encoding='utf-8'))
                    self.head = branches.get(self.name_branch)
                except json.JSONDecodeError:
                    pass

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
        if self.new_project.exists():
            print(Fore.RED + 'the folder already exists' + Style.RESET_ALL)
        else:
            self.new_project.mkdir(exist_ok=True)
            self.creation_of_service_files()
            print(Fore.CYAN + 'folder created' + Style.RESET_ALL)

    def creation_of_service_files(self):
        self.indx_full_path.touch()
        self.commit_full_path.touch()
        self.history_full_path.touch()
        self.branches_full_path.touch()
        self.head_file_path.write_text(self.name_branch, encoding='utf-8')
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
        self.new_file = []
        root = Path('.')
        for path in root.rglob('*'):
            if '.proj' in path.parts:
                continue
            if path.is_file():
                if self.check_hash(path):
                    self.new_file.append(path)

    def status(self):
        self.bypassing_the_system()
        if self.new_file:
            print(Fore.CYAN + f'there are changes in the file:')
            for i in self.new_file:
                print_i = str(i)
                print(Fore.RED + f'{print_i}' + Fore.CYAN)
            print('execute command', Fore.GREEN + '"commit"' + Style.RESET_ALL)
        else:
            print(Fore.CYAN + 'no changes' + Style.RESET_ALL)

    def commit(self):
        if self.new_file:
            for i in self.new_file:
                sha1 = self.hash_calculation(i)
                self.update_index(sha1, i)
                self.version_saving(sha1, i)
            print(Fore.CYAN + 'enter a comment for the commit' + Style.RESET_ALL)
            user_commit = str(input())
            sha1 = self.branch_hash_calculation(user_commit)
            self.update_commit(sha1, user_commit)
            self.update_history(sha1)
            self.update_branch(sha1)
            print(Fore.CYAN + 'commit saved' + Style.RESET_ALL)
            self.new_file = []
        else:
            print(Fore.CYAN + 'no changes' + Style.RESET_ALL)

    def hash_calculation(self, file_path):
        sha1 = hashlib.sha1()
        with open(file_path, 'rb') as file:
            while chunk := file.read(8192):
                sha1.update(chunk)
        return sha1.hexdigest()

    def branch_hash_calculation(self, user_commit):
        with open(self.indx_full_path, 'r', encoding='utf-8') as file:
            try:
                index_data = json.load(file)
            except json.JSONDecodeError:
                index_data = {}
        index_str = json.dumps(index_data, sort_keys=True)
        raw_commit_data = f"{index_str}{datetime.now()}{user_commit}"
        sha1 = hashlib.sha1(raw_commit_data.encode('utf-8')).hexdigest()
        return sha1

    def update_index(self, sha1, new_file):
        with open(self.indx_full_path, 'r', encoding='utf-8') as file:
            try:
                data = json.load(file)
            except:
                data = {}
        data[str(new_file)] = sha1
        with open(self.indx_full_path, 'w', encoding='utf-8') as file:
            json.dump(data, file)

    def update_commit(self, sha1, user_commit):
        with open(self.commit_full_path, 'r', encoding='utf-8') as file:
            try:
                data = json.load(file)
            except:
                data = {}
        data[sha1] = {'commit': sha1, 'author name': self.author, 'email': self.email, 'date': str(datetime.now()), 'comment': user_commit}
        with open(self.commit_full_path, 'w', encoding='utf-8') as file:
            json.dump(data, file)

    def update_history(self, sha1):
        with open(self.history_full_path, 'r', encoding='utf-8') as file:
            try:
                data = json.load(file)
            except:
                data = {}
        with open(self.indx_full_path, 'r', encoding='utf-8') as file:
            try:
                snapshot_data = json.load(file)
            except json.JSONDecodeError:
                snapshot_data = {}
        data[sha1] = {'parent': self.head, 'snapshot': snapshot_data}
        with open(self.history_full_path, 'w', encoding='utf-8') as file:
            json.dump(data, file)
        self.head = sha1

    def update_branch(self, sha1=None, old_name=None):
        with open(self.branches_full_path, 'r', encoding='utf-8') as file:
            try:
                data = json.load(file)
            except json.JSONDecodeError:
                data = {}
        if sha1 is None:
            data[self.name_branch] = data.get(old_name)
        else:
            data[self.name_branch] = sha1
        with open(self.branches_full_path, 'w', encoding='utf-8') as file:
            json.dump(data, file)

    def version_saving(self, sha1, new_file):
        copy_file = self.folder_version_full_path / sha1
        shutil.copy(new_file, copy_file)

    def log(self):
        with open(self.commit_full_path, 'r', encoding='utf-8') as file:
            data_commit = json.load(file)
        with open(self.branches_full_path, 'r', encoding='utf-8') as file:
            data_branch = json.load(file)
        with open(self.history_full_path, 'r', encoding='utf-8') as file:
            data_history = json.load(file)
        point = data_branch[self.name_branch]
        while True:
            for key, value in data_history.items():
                if key == point:
                    print_commit = data_commit[key]
                    print(f'{Fore.CYAN}branch: {Fore.GREEN}{self.name_branch}')
                    print(f'{Fore.CYAN}commit: {Fore.GREEN}{print_commit["commit"]}\n'
                          f'{Fore.CYAN}author name: {Fore.GREEN}{print_commit["author name"]}{Fore.CYAN}, email: {Fore.GREEN}{print_commit["email"]}\n'
                          f'{Fore.CYAN}date: {Fore.GREEN}{print_commit["date"]}\n'
                          f'{Fore.CYAN}comment: {Fore.YELLOW}{print_commit["comment"]}\n\n\n' + Style.RESET_ALL)
                    point = value['parent']
            if point is None:
                break

    def restore_snapshot(self, target_sha1):
        if not target_sha1:
            return
        with open(self.history_full_path, 'r', encoding='utf-8') as file:
            history_data = json.load(file)
        with open(self.indx_full_path, 'r', encoding='utf-8') as file:
            try:
                current_snapshot = json.load(file)
            except json.JSONDecodeError:
                current_snapshot = {}
        target_snapshot = history_data[target_sha1]['snapshot']
        for file_path in current_snapshot:
            if file_path not in target_snapshot:
                Path(file_path).unlink(missing_ok=True)
        for file_path, file_sha1 in target_snapshot.items():
            version_file = self.folder_version_full_path / file_sha1
            target_path = Path(file_path)
            target_path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(version_file, target_path)
        with open(self.indx_full_path, 'w', encoding='utf-8') as file:
            json.dump(target_snapshot, file)
        self.head = target_sha1

    def deleting_files(self):
        with open(self.history_full_path, 'r', encoding='utf-8') as file:
            data = json.load(file)
        sha1_set = set()
        for i in data:
            for x in data[i]['snapshot'].values():
                sha1_set.add(x)
        files = [p for p in self.folder_version_full_path.iterdir()]
        file_names = [p.name for p in files]
        for i in file_names:
            if i not in sha1_set:
                file_path = Path(self.folder_version_full_path / i)
                file_path.unlink(missing_ok=True)

    def branch(self):
        with open(self.branches_full_path, 'r', encoding='utf-8') as file:
            try:
                data = json.load(file)
            except json.JSONDecodeError:
                data = {}
        print(Fore.CYAN + 'enter the name of the new branch' + Style.RESET_ALL)
        while True:
            new_name = str(input())
            if not new_name:
                print(Fore.RED + 'branch name cannot be empty!' + Style.RESET_ALL)
            if new_name  in data:
                print(Fore.RED + f'branch "{new_name}" already exists!' + Style.RESET_ALL)
            else:
                break
        old_name = self.name_branch
        self.name_branch = new_name
        self.update_branch(old_name=old_name)
        self.head_file_path.write_text(self.name_branch, encoding='utf-8')
        print(Fore.CYAN + 'branch created. current branch: ' + Fore.GREEN + f'{self.name_branch}' + Style.RESET_ALL)

    def switching(self):
        with open(self.branches_full_path, 'r', encoding='utf-8') as file:
            try:
                data = json.load(file)
            except json.JSONDecodeError:
                data = {}

        available = [b for b in data if b != self.name_branch]
        if not available:
            print(Fore.RED + 'no other branches to switch to' + Style.RESET_ALL)
            return

        print(Fore.CYAN + 'specify which branch to switch to:' + Style.RESET_ALL)
        for b in available:
            print(Fore.GREEN + b + Style.RESET_ALL)

        while True:
            switching_name = str(input())
            if switching_name not in available:
                print(Fore.RED + 'the branch is specified incorrectly!' + Style.RESET_ALL)
            else:
                self.name_branch = switching_name
                self.head_file_path.write_text(self.name_branch, encoding='utf-8')
                self.restore_snapshot(data[switching_name])
                self.new_file = []
                print(Fore.CYAN + 'current branch: ' + Fore.GREEN + f'{self.name_branch}' + Style.RESET_ALL)
                break

    def going_back(self):
        with open(self.history_full_path, 'r', encoding='utf-8') as file:
            try:
                data = json.load(file)
            except json.JSONDecodeError:
                data = {}
        if not self.head or self.head not in data or data[self.head]['parent'] is None:
            print(Fore.RED + 'nothing to revert to!' + Style.RESET_ALL)
            return
        old_head = self.head
        pointer_going_back = data[old_head]['parent']
        self.restore_snapshot(pointer_going_back)
        self.update_branch(self.head)
        reachable_commits = self.get_reachable_commits(data)
        if old_head not in reachable_commits:
            del data[old_head]
            with open(self.commit_full_path, 'r', encoding='utf-8') as file:
                commits_data = json.load(file)
            commits_data.pop(old_head, None)
            with open(self.commit_full_path, 'w', encoding='utf-8') as file:
                json.dump(commits_data, file)
            with open(self.history_full_path, 'w', encoding='utf-8') as file:
                json.dump(data, file)
        self.deleting_files()
        self.new_file = []
        print(Fore.CYAN + 'the project has been reverted to a previous commit' + Style.RESET_ALL)

    def get_reachable_commits(self, history_data):
        with open(self.branches_full_path, 'r', encoding='utf-8') as file:
            data = json.load(file)

        reachable = set()
        for commit_sha in data.values():
            curr = commit_sha
            while curr and curr in history_data and curr not in reachable:
                reachable.add(curr)
                curr = history_data[curr].get('parent')
        return reachable



obj_proj = Proj()
commands = {
    'help': (obj_proj.help, '-- list of commands'),
    'init project': (obj_proj.init_project, '-- creating a new project'),
    'status': (obj_proj.status, '-- check project status'),
    'commit': (obj_proj.commit, '-- record changes'),
    'log': (obj_proj.log, '-- viewing commit history'),
    'going back': (obj_proj.going_back, '-- restores the previous version of the project; the current version will be deleted'),
    'branch': (obj_proj.branch, '-- creating a new branch'),
    'switching': (obj_proj.switching, '-- switching between branches')
}

print(Fore.CYAN + 'to create a project, enter', Fore.GREEN + '"init project"', Fore.CYAN +'; to view the list of commands, enter', Fore.GREEN + '"help"' + Style.RESET_ALL)

while True:
    user_input = str(input())
    obj_proj.check_user_input(user_input)
