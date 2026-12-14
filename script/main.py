from pathlib import Path


def help():
    for key, value in commands.items():
        print(key, value[1])


def init_project():
    print('enter the folder name')
    name_folder = str(input())
    Path(name_folder).mkdir(exist_ok=True)
    print('folder created')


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
