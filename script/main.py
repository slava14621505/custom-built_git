from pathlib import Path


def help():
    for key, value in commands.items():
        print(key, value[1])


def init_project():
    new_project = Path('.proj')
    if new_project.exists():
        print('the folder already exists')
    else:
        new_project.mkdir(exist_ok=True)
        full_path = new_project.resolve()
        creation_of_service_files(full_path)
        print('folder created')


def creation_of_service_files(full_path):
    indx_full_path = full_path / 'indx.txt'
    hash_full_path = full_path / 'hash.txt'
    indx_full_path.touch()
    hash_full_path.touch()


commands = {
    'help': (help, '-- list of commands'),
    'init project': (init_project, '-- creating a new project')
}

print('to create a project, enter "init project"; to view the list of commands, enter "help"')

while True:
    user_input = str(input())
    if user_input in commands:
        commands[user_input][0]()
    else:
        print('command is not valid')
